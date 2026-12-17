import secrets
from datetime import timedelta

from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.accounts.models import PasswordResetToken, User, UserSession
from apps.accounts.serializers import (
    ChangePasswordSerializer,
    EduRouteTokenObtainPairSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    UserCreateSerializer,
    UserDetailSerializer,
    UserSessionSerializer,
    UserSummarySerializer,
)
from apps.audit.services import AuditService
from apps.authorization.permissions import HasPermission


class LoginView(TokenObtainPairView):
    serializer_class = EduRouteTokenObtainPairSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request, *args, **kwargs):
        email = request.data.get("email", "")
        ip = request.META.get("REMOTE_ADDR")
        ua = request.META.get("HTTP_USER_AGENT", "")[:512]
        response = super().post(request, *args, **kwargs)
        if response.status_code == status.HTTP_200_OK:
            user = User.objects.filter(email=email.lower().strip()).first()
            if user:
                user.last_login_ip = ip
                user.save(update_fields=["last_login_ip"])
                AuditService.log_login(user=user, email=email, success=True, ip=ip, user_agent=ua)
                try:
                    refresh = RefreshToken(response.data["refresh"])
                    UserSession.objects.create(
                        user=user,
                        token_jti=str(refresh["jti"]),
                        ip_address=ip,
                        user_agent=ua,
                    )
                except TokenError:
                    pass
        else:
            AuditService.log_login(user=None, email=email, success=False, ip=ip, user_agent=ua)
        return response


class RefreshView(TokenRefreshView):
    permission_classes = [AllowAny]


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                UserSession.objects.filter(user=request.user, token_jti=str(token["jti"])).update(
                    is_revoked=True
                )
                token.blacklist()
            except TokenError:
                pass
        AuditService.log(
            actor=request.user,
            action="auth.logout",
            resource_type="user",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserDetailSerializer(request.user).data)

    def patch(self, request):
        allowed = {"first_name", "last_name", "phone", "avatar_url"}
        data = {k: v for k, v in request.data.items() if k in allowed}
        serializer = UserDetailSerializer(request.user, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.must_change_password = False
        request.user.save(update_fields=["password", "must_change_password", "updated_at"])
        AuditService.log(
            actor=request.user,
            action="auth.password_changed",
            resource_type="user",
            resource_id=str(request.user.id),
            request=request,
        )
        return Response({"detail": "Password updated successfully."})


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower().strip()
        user = User.objects.filter(email=email, is_active=True).first()
        if user:
            token = secrets.token_urlsafe(32)
            PasswordResetToken.objects.create(
                user=user,
                token=token,
                expires_at=timezone.now() + timedelta(hours=2),
            )
            AuditService.log(
                actor=user,
                action="auth.password_reset_requested",
                resource_type="user",
                resource_id=str(user.id),
                request=request,
            )
        return Response(
            {"detail": "If an account with that email exists, a reset instruction has been sent."}
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reset = (
            PasswordResetToken.objects.select_related("user")
            .filter(token=serializer.validated_data["token"])
            .first()
        )
        if not reset or not reset.is_valid:
            return Response(
                {"detail": "Invalid or expired password reset token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        reset.user.set_password(serializer.validated_data["new_password"])
        reset.user.save(update_fields=["password", "updated_at"])
        reset.used_at = timezone.now()
        reset.save(update_fields=["used_at"])
        return Response({"detail": "Password has been reset successfully."})


class UserViewSet(viewsets.ModelViewSet):
    search_fields = ["email", "first_name", "last_name", "phone"]
    filterset_fields = ["school", "is_active"]
    ordering_fields = ["first_name", "email", "created_at"]

    def get_queryset(self):
        user = self.request.user
        qs = User.objects.select_related("school").prefetch_related("user_roles__role")
        if user.is_superuser or user.has_role("super_admin"):
            return qs
        if user.school_id:
            return qs.filter(school_id=user.school_id)
        return qs.filter(id=user.id)

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        if self.action == "retrieve":
            return UserDetailSerializer
        return UserSummarySerializer

    def get_permissions(self):
        if self.action in (
            "create",
            "update",
            "partial_update",
            "destroy",
            "deactivate",
            "activate",
        ):
            return [IsAuthenticated(), HasPermission("users.manage")]
        return [IsAuthenticated(), HasPermission("users.view")]

    def perform_create(self, serializer):
        user = self.request.user
        if not (user.is_superuser or user.has_role("super_admin")):
            instance = serializer.save(school=user.school)
        else:
            instance = serializer.save()
        AuditService.log(
            actor=user,
            action="user.created",
            resource_type="user",
            resource_id=str(instance.id),
            details={"email": instance.email},
            request=self.request,
        )

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        target = self.get_object()
        if target.id == request.user.id:
            return Response(
                {"detail": "You cannot deactivate your own account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        target.is_active = False
        target.save(update_fields=["is_active", "updated_at"])
        AuditService.log(
            actor=request.user,
            action="user.deactivated",
            resource_type="user",
            resource_id=str(target.id),
            request=request,
        )
        return Response({"detail": "User deactivated."})

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        target = self.get_object()
        target.is_active = True
        target.save(update_fields=["is_active", "updated_at"])
        return Response({"detail": "User activated."})

    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def sessions(self, request):
        qs = UserSession.objects.filter(user=request.user, is_revoked=False)
        return Response(UserSessionSerializer(qs, many=True).data)

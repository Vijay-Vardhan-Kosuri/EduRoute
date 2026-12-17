from rest_framework.routers import DefaultRouter

from apps.finance.views import FeeStructureViewSet, InvoiceViewSet, PaymentViewSet

router = DefaultRouter()
router.register("fees", FeeStructureViewSet, basename="fee-structure")
router.register("invoices", InvoiceViewSet, basename="invoice")
router.register("payments", PaymentViewSet, basename="payment")

urlpatterns = router.urls

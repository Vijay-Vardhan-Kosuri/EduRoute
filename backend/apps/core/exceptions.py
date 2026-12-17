"""Consistent API exception handling and domain exception classes."""

import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger("apps.core.exceptions")


class DomainError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "A business rule validation error occurred."
    default_code = "domain_error"


class ConflictError(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "The requested operation conflicts with existing state."
    default_code = "conflict"


class CapacityExceededError(DomainError):
    default_detail = "Capacity limit exceeded for the selected resource."
    default_code = "capacity_exceeded"


class ResourceUnavailableError(ConflictError):
    default_detail = "The requested resource is currently unavailable."
    default_code = "resource_unavailable"


class PermissionDeniedDomainError(APIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "You do not have permission to perform this action."
    default_code = "permission_denied"


def eduroute_exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        detail = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
        return Response(
            {
                "success": False,
                "error": {
                    "code": "validation_error",
                    "message": "Validation failed.",
                    "details": detail,
                },
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    if isinstance(exc, IntegrityError):
        logger.warning("Database integrity error: %s", exc)
        return Response(
            {
                "success": False,
                "error": {
                    "code": "integrity_error",
                    "message": "The record violates a uniqueness or relational constraint.",
                    "details": None,
                },
            },
            status=status.HTTP_409_CONFLICT,
        )

    response = exception_handler(exc, context)
    if response is not None:
        code = getattr(exc, "default_code", "error")
        if hasattr(exc, "get_codes"):
            raw_code = exc.get_codes()
            if isinstance(raw_code, str):
                code = raw_code

        message = "Request could not be completed."
        if isinstance(response.data, dict):
            if "detail" in response.data:
                message = str(response.data["detail"])
            else:
                first_key = next(iter(response.data.keys()), None)
                if first_key:
                    val = response.data[first_key]
                    if isinstance(val, list) and val:
                        message = f"{first_key}: {val[0]}"
                    else:
                        message = f"{first_key}: {val}"
        elif isinstance(response.data, list) and response.data:
            message = str(response.data[0])

        response.data = {
            "success": False,
            "error": {
                "code": code,
                "message": message,
                "details": response.data,
            },
        }
        return response

    logger.exception("Unhandled server exception in %s", context.get("view"))
    return Response(
        {
            "success": False,
            "error": {
                "code": "internal_server_error",
                "message": "An unexpected server error occurred.",
                "details": None,
            },
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )

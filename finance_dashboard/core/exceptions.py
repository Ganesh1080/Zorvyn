"""
Custom exception handlers for the finance dashboard API.
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Custom exception handler that provides consistent error response format.
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    # If response is None, an unhandled exception occurred
    if response is None:
        return Response(
            {
                'error': 'Internal Server Error',
                'detail': str(exc) if context.get('request').user.is_staff else 'An unexpected error occurred.'
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    # Customize the error response format
    custom_response_data = {
        'error': True,
        'status_code': response.status_code,
        'detail': response.data.get('detail', str(response.data)) if isinstance(response.data, dict) else str(response.data)
    }

    # Add field-specific errors if present
    if isinstance(response.data, dict) and 'detail' not in response.data:
        custom_response_data['errors'] = response.data

    return Response(custom_response_data, status=response.status_code)
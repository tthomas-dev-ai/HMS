"""
Custom Exceptions
Application-specific exception classes
"""

from fastapi import HTTPException, status


class AppException(Exception):
    """Base exception for application errors"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class AuthenticationError(AppException):
    """Raised when authentication fails"""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, status.HTTP_401_UNAUTHORIZED)


class AuthorizationError(AppException):
    """Raised when user lacks required permissions"""
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message, status.HTTP_403_FORBIDDEN)


class NotFoundError(AppException):
    """Raised when a resource is not found"""
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, status.HTTP_404_NOT_FOUND)


class ValidationError(AppException):
    """Raised when data validation fails"""
    def __init__(self, message: str = "Validation error"):
        super().__init__(message, status.HTTP_422_UNPROCESSABLE_ENTITY)


class ConflictError(AppException):
    """Raised when there's a conflict (e.g., duplicate entry)"""
    def __init__(self, message: str = "Resource conflict"):
        super().__init__(message, status.HTTP_409_CONFLICT)


class InvalidStateTransitionError(AppException):
    """Raised when an invalid state transition is attempted"""
    def __init__(self, message: str = "Invalid state transition"):
        super().__init__(message, status.HTTP_400_BAD_REQUEST)


class TriageServiceError(AppException):
    """Raised when triage service fails"""
    def __init__(self, message: str = "Triage service error"):
        super().__init__(message, status.HTTP_503_SERVICE_UNAVAILABLE)


class TokenAssignmentError(AppException):
    """Raised when token assignment fails"""
    def __init__(self, message: str = "Token assignment failed"):
        super().__init__(message, status.HTTP_500_INTERNAL_SERVER_ERROR)


class ExternalServiceError(AppException):
    """Raised when an external service (like AI triage) fails"""
    def __init__(self, message: str = "External service error"):
        super().__init__(message, status.HTTP_503_SERVICE_UNAVAILABLE)


def to_http_exception(exc: AppException) -> HTTPException:
    """
    Convert AppException to FastAPI HTTPException.
    
    Args:
        exc: Application exception
        
    Returns:
        HTTPException with appropriate status code and detail
    """
    return HTTPException(
        status_code=exc.status_code,
        detail=exc.message
    )

# Made with Bob

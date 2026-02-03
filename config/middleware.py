import logging
import time
from uuid import uuid4

from django.http import JsonResponse
from rest_framework_simplejwt.authentication import JWTAuthentication

logger = logging.getLogger("gym.request")


class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.monotonic()
        status = 500

        try:
            response = self.get_response(request)
            status = response.status_code
            return response

        finally:
            duration_ms = round((time.monotonic() - start) * 1000, 2)

            user_id = getattr(getattr(request, "user", None), "id", None)
            request_id = getattr(request, "request_id", None)

            logger.info(
                "request",
                extra={
                    "method": request.method,
                    "path": request.path,
                    "status": status,
                    "duration_ms": duration_ms,
                    "user_id": user_id,
                    "request_id": request_id,
                },
            )



class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.monotonic()
        status = 500
        try:
            response = self.get_response(request)
            status = response.status_code
            return response
        finally:
            duration_ms = (time.monotonic() - start) * 1000
            user_id = getattr(getattr(request, "user", None), "id", None)
            request_id = getattr(request, "request_id", None)
            logger.info(
                "%s %s %s %sms user=%s request_id=%s",
                request.method,
                request.path,
                status,
                f"{duration_ms:.1f}",
                user_id,
                request_id,
            )


class JwtAuthCheckMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.jwt_auth = JWTAuthentication()

    def __call__(self, request):
        if not request.path.startswith("/api/"):
            return self.get_response(request)

        if request.method == "OPTIONS":
            return self.get_response(request)

        if self._is_exempt_path(request.path):
            return self.get_response(request)

        try:
            user_auth = self.jwt_auth.authenticate(request)
        except Exception:
            return JsonResponse({"detail": "Invalid or expired token"}, status=401)

        if user_auth is None:
            return JsonResponse({"detail": "Authentication credentials were not provided."}, status=401)

        request.user, request.auth = user_auth
        return self.get_response(request)

    @staticmethod
    def _is_exempt_path(path: str) -> bool:
        exempt_prefixes = (
            "/admin/",
            "/api/auth/token/",
            "/api/auth/token/refresh/",
            "/api/auth/register/",
            "/api/auth/login/",
        )
        return path.startswith(exempt_prefixes)
    

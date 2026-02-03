from django.contrib import admin
from django.urls import path, include
from core.views import health_check

from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
def trigger_error(request):
    division_by_zero = 1 / 0


urlpatterns = [
    path("admin/", admin.site.urls),

    # JWT
    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # optional: register endpoint lives in users app
    path("api/auth/", include("users.urls")),

    # qr app
    path("api/", include("qr.urls")),
    path("health/", health_check, name="health"),
     path('sentry-debug/', trigger_error),
]

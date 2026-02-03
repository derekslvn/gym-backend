from django.urls import path
from .views import MemberQRView, ValidateQRView, MemberTodayView

urlpatterns = [
    path("member/qr/", MemberQRView.as_view(), name="member-qr"),
    path("member/today/", MemberTodayView.as_view(), name="member-today"),
    path("staff/validate-qr/", ValidateQRView.as_view(), name="staff-validate-qr"),
]

from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import EntryLog
from .utils import generate_qr_token, validate_qr_token
from users.models import Member


class MemberQRView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        member = request.user.member
        token = generate_qr_token(member.id)
        return Response({"qr_token": token})


class ValidateQRView(APIView):
    """
    Staff scans QR (must be logged-in staff user).
    POST { "qr_token": "..." }
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        qr_token = request.data.get("qr_token")
        if not qr_token:
            return Response({"status": "DENIED", "reason": "qr_token is required"}, status=400)

        # 1) Validate signed + expiry token
        try:
            payload = validate_qr_token(qr_token)
        except Exception:
            return Response({"status": "DENIED", "reason": "Invalid/expired QR"}, status=403)

        member_id = payload.get("member_id")
        if not member_id:
            return Response({"status": "DENIED", "reason": "Invalid token payload"}, status=403)

        # 2) Load member
        try:
            member = Member.objects.select_related("plan", "user").get(id=member_id)
        except Member.DoesNotExist:
            return Response({"status": "DENIED", "reason": "Member not found"}, status=404)

        today = timezone.localdate()

        # 3) Membership active?
        if not member.membership_active:
            EntryLog.objects.create(member=member, scanned_by=request.user, allowed=False, reason="Membership inactive")
            return Response({"status": "DENIED", "reason": "Membership inactive"}, status=403)

        # 4) Expired?
        if member.membership_expires_at and member.membership_expires_at < today:
            EntryLog.objects.create(member=member, scanned_by=request.user, allowed=False, reason="Membership expired")
            return Response({"status": "DENIED", "reason": "Membership expired"}, status=403)

        # 5) One check-in per day
        if EntryLog.objects.filter(member=member, allowed=True, created_at__date=today).exists():
            return Response({"status": "ALLOWED", "reason": "Already checked in today"}, status=200)

        # 6) Monthly limit (if plan exists)
        month_start = today.replace(day=1)
        month_count = EntryLog.objects.filter(
            member=member,
            allowed=True,
            created_at__date__gte=month_start,
        ).count()

        if member.plan and month_count >= member.plan.monthly_sessions:
            EntryLog.objects.create(
                member=member,
                scanned_by=request.user,
                allowed=False,
                reason="Monthly session limit reached",
            )
            return Response({"status": "DENIED", "reason": "Monthly session limit reached"}, status=403)

        # ✅ Allow entry
        EntryLog.objects.create(member=member, scanned_by=request.user, allowed=True, reason="Check-in recorded")
        return Response({"status": "ALLOWED", "reason": "Check-in recorded"}, status=200)


class MemberTodayView(APIView):
    """
    Member dashboard stats.
    GET /api/member/today/ (JWT)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        member = request.user.member
        today = timezone.localdate()

        # checked in today?
        today_log = EntryLog.objects.filter(member=member, allowed=True, created_at__date=today).first()
        checked_in_today = today_log is not None

        # month count
        month_start = today.replace(day=1)
        month_count = EntryLog.objects.filter(
            member=member,
            allowed=True,
            created_at__date__gte=month_start,
        ).count()

        # week count (Mon..Sun)
        weekday = today.weekday()  # Mon=0
        week_start = today - timezone.timedelta(days=weekday)
        week_count = EntryLog.objects.filter(
            member=member,
            allowed=True,
            created_at__date__gte=week_start,
        ).count()

        monthly_limit = member.plan.monthly_sessions if member.plan else None

        return Response({
            "checked_in_today": checked_in_today,
            "checkin_time": today_log.created_at.isoformat() if today_log else None,
            "week_count": week_count,
            "month_count": month_count,
            "monthly_limit": monthly_limit,
        })

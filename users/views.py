from django.db.models import Count
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Member, WeightEntry
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    MemberProfileSerializer,
    MemberProfileUpdateSerializer,
    WeightEntrySerializer,
    WeightEntryCreateSerializer,
    AdminAnalyticsSerializer,
)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({"refresh": str(refresh), "access": str(refresh.access_token)}, status=200)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        return Response({"refresh": str(refresh), "access": str(refresh.access_token)}, status=200)


class MemberProfileView(APIView):
    """
    GET  /api/auth/profile/   (JWT)
    PUT  /api/auth/profile/   (JWT)  body: height_cm?, goal_weight_kg?, weight_kg?
      - If weight_kg is provided: creates a new WeightEntry
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        m: Member = request.user.member
        serializer = MemberProfileSerializer(m)
        return Response(serializer.data, status=200)

    def put(self, request):
        m: Member = request.user.member
        serializer = MemberProfileUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if "height_cm" in data:
            m.height_cm = data["height_cm"]

        if "goal_weight_kg" in data:
            m.goal_weight_kg = data["goal_weight_kg"]

        if "weight_kg" in data:
            WeightEntry.objects.create(
                member=m,
                weight_kg=data["weight_kg"],
                created_at=timezone.now(),
            )

        m.save()
        return Response({"status": "updated"}, status=200)


class WeightHistoryView(APIView):
    """
    GET    /api/auth/weights/           -> list weight entries
    POST   /api/auth/weights/           -> add entry {weight_kg}
    DELETE /api/auth/weights/<id>/      -> delete entry
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        m: Member = request.user.member
        entries = m.weight_entries.all()
        serializer = WeightEntrySerializer(entries, many=True)
        return Response(serializer.data, status=200)

    def post(self, request):
        m: Member = request.user.member
        serializer = WeightEntryCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        w = WeightEntry.objects.create(
            member=m,
            weight_kg=serializer.validated_data["weight_kg"],
            created_at=timezone.now(),
        )
        return Response(WeightEntrySerializer(w).data, status=201)

    def delete(self, request, entry_id: int):
        m: Member = request.user.member
        try:
            w = WeightEntry.objects.get(id=entry_id, member=m)
        except WeightEntry.DoesNotExist:
            return Response({"detail": "Not found"}, status=404)
        w.delete()
        return Response({"status": "deleted"}, status=200)


class AdminAnalyticsView(APIView):
    """
    GET /api/auth/admin/analytics/  (Admin/Staff)
    Shows simple trainer analytics + member status.
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        members = Member.objects.select_related("user", "plan").annotate(weights_count=Count("weight_entries"))
        serializer = AdminAnalyticsSerializer(members, many=True)
        return Response(serializer.data, status=200)
class MemberTodayView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        m: Member = request.user.member

        checked_in_today = False  # adjust if you track check-ins

        return Response({
            "username": request.user.username,   # ✅ THIS IS THE KEY FIX
            "plan": m.plan.name if m.plan else None,
            "checked_in_today": checked_in_today,
            "sessions_left": m.sessions_left if hasattr(m, "sessions_left") else None,
        }, status=200)

def health_check(request):
    try:
        connections["default"].cursor()
        db_status = "ok"
    except Exception:
        db_status = "error"

    return JsonResponse({
        "status": "ok",
        "database": db_status,
    })
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Member, WeightEntry


def _safe_float(value):
    try:
        return float(value)
    except Exception:
        return None


def _compute_bmi(height_cm: int | None, weight_kg):
    w = _safe_float(weight_kg)
    if not height_cm or not w or height_cm <= 0:
        return None
    h_m = height_cm / 100.0
    return round(w / (h_m * h_m), 2)


def _compute_progress_percent(start_w, current_w, goal_w):
    s = _safe_float(start_w)
    c = _safe_float(current_w)
    g = _safe_float(goal_w)
    if s is None or c is None or g is None:
        return None
    denom = (s - g)
    if denom == 0:
        return None
    return round(((s - c) / denom) * 100.0, 2)


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField(required=True, allow_blank=True)
    password = serializers.CharField(write_only=True, min_length=6)

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("username already exists")
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email", ""),
            password=validated_data["password"],
        )
        Member.objects.create(user=user, membership_active=True)
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs.get("username"), password=attrs.get("password"))
        if user is None:
            raise serializers.ValidationError("Invalid username or password")
        attrs["user"] = user
        return attrs


class MemberProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    plan = serializers.SerializerMethodField()
    membership_expires_at = serializers.DateField(allow_null=True, read_only=True)
    created_at = serializers.DateTimeField(allow_null=True, read_only=True)
    start_weight_kg = serializers.SerializerMethodField()
    current_weight_kg = serializers.SerializerMethodField()
    bmi = serializers.SerializerMethodField()
    progress_percent = serializers.SerializerMethodField()

    class Meta:
        model = Member
        fields = [
            "username",
            "email",
            "height_cm",
            "goal_weight_kg",
            "plan",
            "membership_active",
            "membership_expires_at",
            "created_at",
            "start_weight_kg",
            "current_weight_kg",
            "bmi",
            "progress_percent",
        ]

    def get_plan(self, obj):
        return obj.plan.name if obj.plan else None

    def _weight_queryset(self, obj):
        return obj.weight_entries.all()

    def get_start_weight_kg(self, obj):
        qs = self._weight_queryset(obj)
        if not qs.exists():
            return None
        return str(qs.first().weight_kg)

    def get_current_weight_kg(self, obj):
        qs = self._weight_queryset(obj)
        if not qs.exists():
            return None
        return str(qs.last().weight_kg)

    def get_bmi(self, obj):
        qs = self._weight_queryset(obj)
        current_weight = qs.last().weight_kg if qs.exists() else None
        return _compute_bmi(obj.height_cm, current_weight)

    def get_progress_percent(self, obj):
        qs = self._weight_queryset(obj)
        if not qs.exists():
            return None
        start_weight = qs.first().weight_kg
        current_weight = qs.last().weight_kg
        return _compute_progress_percent(start_weight, current_weight, obj.goal_weight_kg)


class MemberProfileUpdateSerializer(serializers.Serializer):
    height_cm = serializers.IntegerField(required=False, min_value=1)
    goal_weight_kg = serializers.DecimalField(max_digits=5, decimal_places=2, required=False)
    weight_kg = serializers.DecimalField(max_digits=5, decimal_places=2, required=False)


class WeightEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = WeightEntry
        fields = ["id", "weight_kg", "created_at"]


class WeightEntryCreateSerializer(serializers.Serializer):
    weight_kg = serializers.DecimalField(max_digits=5, decimal_places=2)


class AdminAnalyticsSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    plan = serializers.SerializerMethodField()
    current_weight_kg = serializers.SerializerMethodField()
    bmi = serializers.SerializerMethodField()
    progress_percent = serializers.SerializerMethodField()
    membership_expires_at = serializers.DateField(allow_null=True, read_only=True)
    weights_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Member
        fields = [
            "username",
            "email",
            "membership_active",
            "membership_expires_at",
            "plan",
            "height_cm",
            "goal_weight_kg",
            "weights_count",
            "current_weight_kg",
            "bmi",
            "progress_percent",
        ]

    def get_plan(self, obj):
        return obj.plan.name if obj.plan else None

    def get_current_weight_kg(self, obj):
        qs = obj.weight_entries.all()
        if not qs.exists():
            return None
        return str(qs.last().weight_kg)

    def get_bmi(self, obj):
        qs = obj.weight_entries.all()
        current_weight = qs.last().weight_kg if qs.exists() else None
        return _compute_bmi(obj.height_cm, current_weight)

    def get_progress_percent(self, obj):
        qs = obj.weight_entries.all()
        if not qs.exists():
            return None
        start_weight = qs.first().weight_kg
        current_weight = qs.last().weight_kg
        return _compute_progress_percent(start_weight, current_weight, obj.goal_weight_kg)

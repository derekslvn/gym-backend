from django.contrib import admin
from .models import Member, MembershipPlan, WeightEntry


@admin.register(MembershipPlan)
class MembershipPlanAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "monthly_sessions")
    search_fields = ("name",)


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "membership_active", "membership_expires_at", "plan", "height_cm", "goal_weight_kg", "created_at")
    list_filter = ("membership_active", "plan")
    search_fields = ("user__username", "user__email")


@admin.register(WeightEntry)
class WeightEntryAdmin(admin.ModelAdmin):
    list_display = ("id", "member", "weight_kg", "created_at")
    list_filter = ("created_at",)
    search_fields = ("member__user__username",)

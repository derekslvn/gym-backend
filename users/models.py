from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class MembershipPlan(models.Model):
    name = models.CharField(max_length=50)
    monthly_sessions = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.name} ({self.monthly_sessions}/month)"


class Member(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    plan = models.ForeignKey(
        MembershipPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    membership_active = models.BooleanField(default=True)
    membership_expires_at = models.DateField(null=True, blank=True)

    # Profile tracking
    height_cm = models.PositiveIntegerField(null=True, blank=True)
    goal_weight_kg = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.user.username


class WeightEntry(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="weight_entries")
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.member.user.username} - {self.weight_kg}kg @ {self.created_at}"

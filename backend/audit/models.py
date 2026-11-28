from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    class Action(models.TextChoices):
        REGISTER = "register", "Register"
        LOGIN = "login", "Login"
        LOGIN_FAILED = "login_failed", "Login failed"
        LOGOUT = "logout", "Logout"

        PROFILE_UPDATED = "profile_updated", "Profile updated"

        GRADE_CREATED = "grade_created", "Grade created"
        GRADE_UPDATED = "grade_updated", "Grade updated"

        EVENT_CREATED = "event_created", "Event created"

        USER_BLOCKED = "user_blocked", "User blocked"
        USER_UNBLOCKED = "user_unblocked", "User unblocked"
        ROLE_CHANGED = "role_changed", "Role changed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )

    action = models.CharField(
        max_length=50,
        choices=Action.choices,
    )

    description = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = [
            "-created_at",
        ]

    def __str__(self):
        return f"{self.action} - {self.created_at}"
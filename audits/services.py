from .models import AuditLog


def log_action(booking, action, actor_user=None):
    AuditLog.objects.create(
        booking=booking,
        action=action,
        actor_user=actor_user
    )
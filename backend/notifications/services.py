import logging

from django.conf import settings
from django.core.mail import send_mail

from user.models import User

from .models import Notification


logger = logging.getLogger(__name__)


def notify_students_about_event(event):
    logger.info(
        "Starting event notifications: "
        "event_id=%s, title=%s, important=%s",
        event.id,
        event.title,
        event.is_important,
    )

    students = list(
        User.objects.filter(
            role=User.Role.STUDENT,
            is_active=True,
            is_blocked=False,
        )
    )

    if not students:
        logger.info(
            "No active students found for event notifications: "
            "event_id=%s",
            event.id,
        )
        return

    notifications = [
        Notification(
            user=student,
            title=event.title,
            message=event.description,
            related_event=event,
        )
        for student in students
    ]

    try:
        Notification.objects.bulk_create(
            notifications
        )

        logger.info(
            "Notifications created successfully: "
            "event_id=%s, count=%s",
            event.id,
            len(notifications),
        )

    except Exception:
        logger.exception(
            "Failed to create notifications: "
            "event_id=%s",
            event.id,
        )
        return

    if not event.is_important:
        logger.info(
            "Event is not important, email sending skipped: "
            "event_id=%s",
            event.id,
        )
        return

    logger.info(
        "Important event detected. "
        "Starting email processing: "
        "event_id=%s, backend=%s",
        event.id,
        settings.EMAIL_BACKEND,
    )

    sent_count = 0
    failed_count = 0
    skipped_count = 0

    for student in students:
        if not student.email:
            skipped_count += 1

            logger.warning(
                "Email skipped because student has no email: "
                "user_id=%s, event_id=%s",
                student.id,
                event.id,
            )

            continue

        try:
            result = send_mail(
                subject=f"StudentHub: {event.title}",
                message=(
                    f"Hello, "
                    f"{student.get_full_name() or student.email}!\n\n"
                    f"{event.description}\n\n"
                    f"Location: {event.location or '-'}\n"
                    f"Starts at: {event.starts_at}\n"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[
                    student.email
                ],
                fail_silently=False,
            )

            if result:
                sent_count += 1

                logger.info(
                    "Event email processed successfully: "
                    "event_id=%s, user_id=%s, email=%s",
                    event.id,
                    student.id,
                    student.email,
                )

            else:
                failed_count += 1

                logger.warning(
                    "Email backend returned no sent messages: "
                    "event_id=%s, user_id=%s, email=%s",
                    event.id,
                    student.id,
                    student.email,
                )

        except Exception:
            failed_count += 1

            logger.exception(
                "Failed to process event email: "
                "event_id=%s, user_id=%s, email=%s",
                event.id,
                student.id,
                student.email,
            )

    logger.info(
        "Event email processing completed: "
        "event_id=%s, successful=%s, failed=%s, skipped=%s",
        event.id,
        sent_count,
        failed_count,
        skipped_count,
    )
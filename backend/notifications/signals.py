import logging

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from events.models import UniversityEvent
from grades.models import Grade
from notifications.models import Notification
from schedule.models import Lesson
from user.models import User


logger = logging.getLogger(__name__)


def _create_notification(
    *,
    user,
    title,
    message,
    related_event=None,
):
    """
    Create a notification for one active, non-blocked user.

    This helper intentionally lives in signals.py so that the existing
    notifications/services.py remains untouched.
    """
    if user is None:
        return None

    if not getattr(user, "is_active", True):
        return None

    if getattr(user, "is_blocked", False):
        return None

    notification = Notification.objects.create(
        user=user,
        title=title,
        message=message,
        related_event=related_event,
    )

    logger.info(
        "Notification created from signal: "
        "id=%s user_id=%s title=%s",
        notification.id,
        user.id,
        title,
    )

    return notification


def _create_notifications(
    *,
    users,
    title,
    message,
    related_event=None,
):
    """Create one notification per unique recipient."""
    seen_user_ids = set()

    for user in users:
        if user is None:
            continue

        user_id = getattr(user, "id", None)

        if user_id is None or user_id in seen_user_ids:
            continue

        seen_user_ids.add(user_id)

        _create_notification(
            user=user,
            title=title,
            message=message,
            related_event=related_event,
        )


# =========================================================
# GRADE NOTIFICATIONS
# =========================================================


@receiver(post_save, sender=Grade)
def notify_student_about_grade(
    sender,
    instance,
    created,
    **kwargs,
):
    """
    Notify the graded student when a grade is created or updated.

    Grade.student is StudentProfile, therefore the recipient is
    Grade.student.user.
    """
    student_profile = getattr(
        instance,
        "student",
        None,
    )

    student_user = getattr(
        student_profile,
        "user",
        None,
    )

    assignment = getattr(
        instance,
        "assignment",
        None,
    )

    if student_user is None or assignment is None:
        return

    assignment_title = getattr(
        assignment,
        "title",
        "Assignment",
    )

    max_score = getattr(
        assignment,
        "max_score",
        None,
    )

    score = getattr(
        instance,
        "score",
        None,
    )

    score_text = (
        f"{score}/{max_score}"
        if max_score is not None
        else str(score)
    )

    title = (
        "New grade received"
        if created
        else "Grade updated"
    )

    message = (
        f"Your grade for {assignment_title} is {score_text}."
        if created
        else
        f"Your grade for {assignment_title} "
        f"was updated to {score_text}."
    )

    _create_notification(
        user=student_user,
        title=title,
        message=message,
    )


# =========================================================
# IMPORTANT EVENT NOTIFICATIONS FOR TEACHERS
# =========================================================


@receiver(pre_save, sender=UniversityEvent)
def remember_previous_event_state(
    sender,
    instance,
    **kwargs,
):
    instance._previous_important = None

    if not instance.pk:
        return

    try:
        previous = (
            UniversityEvent.objects
            .only("important")
            .get(pk=instance.pk)
        )
    except UniversityEvent.DoesNotExist:
        return

    instance._previous_important = (
        previous.important
    )


@receiver(post_save, sender=UniversityEvent)
def notify_teachers_about_important_event(
    sender,
    instance,
    created,
    **kwargs,
):
    """
    Existing Event logic already notifies students.
    This signal adds notifications for teachers only.
    """
    if not getattr(
        instance,
        "important",
        False,
    ):
        return

    became_important = (
        created
        or getattr(
            instance,
            "_previous_important",
            None,
        ) is False
    )

    if not became_important:
        return

    teachers = User.objects.filter(
        role=User.Role.TEACHER,
        is_active=True,
        is_blocked=False,
    )

    starts_at = getattr(
        instance,
        "starts_at",
        None,
    )

    location = (
        getattr(
            instance,
            "location",
            "",
        )
        or "Location not specified"
    )

    if starts_at is not None:
        try:
            starts_text = (
                starts_at.astimezone()
                .strftime(
                    "%d %b %Y, %H:%M"
                )
            )
        except (
            ValueError,
            OSError,
        ):
            starts_text = str(
                starts_at
            )
    else:
        starts_text = (
            "Date not specified"
        )

    _create_notifications(
        users=teachers,
        title="Important university event",
        message=(
            f"{instance.title} starts "
            f"{starts_text}. "
            f"Location: {location}."
        ),
        related_event=instance,
    )


# =========================================================
# SCHEDULE CHANGE NOTIFICATIONS
# =========================================================


SCHEDULE_FIELDS = (
    "course_offering_id",
    "weekday",
    "start_time",
    "end_time",
    "room",
    "lesson_type",
    "is_active",
)


@receiver(pre_save, sender=Lesson)
def remember_previous_lesson_state(
    sender,
    instance,
    **kwargs,
):
    instance._previous_schedule_state = None

    if not instance.pk:
        return

    try:
        previous = (
            Lesson.objects
            .select_related(
                "course_offering",
                "course_offering__course",
                "course_offering__group",
                "course_offering__teacher",
                "course_offering__teacher__user",
            )
            .get(pk=instance.pk)
        )
    except Lesson.DoesNotExist:
        return

    instance._previous_schedule_state = {
        field: getattr(
            previous,
            field,
            None,
        )
        for field in SCHEDULE_FIELDS
    }


@receiver(post_save, sender=Lesson)
def notify_about_schedule_change(
    sender,
    instance,
    created,
    **kwargs,
):
    """
    Notify students in the affected group and the assigned teacher
    when an existing lesson changes.
    """
    if created:
        return

    previous = getattr(
        instance,
        "_previous_schedule_state",
        None,
    )

    if previous is None:
        return

    changed_fields = [
        field
        for field in SCHEDULE_FIELDS
        if previous.get(field)
        != getattr(
            instance,
            field,
            None,
        )
    ]

    if not changed_fields:
        return

    offering = getattr(
        instance,
        "course_offering",
        None,
    )

    if offering is None:
        return

    course = getattr(
        offering,
        "course",
        None,
    )

    group = getattr(
        offering,
        "group",
        None,
    )

    teacher_profile = getattr(
        offering,
        "teacher",
        None,
    )

    course_name = getattr(
        course,
        "name",
        "Course",
    )

    group_name = getattr(
        group,
        "name",
        "Group",
    )

    try:
        day_name = (
            instance.get_weekday_display()
        )
    except AttributeError:
        day_name = str(
            instance.weekday
        )

    start_text = (
        instance.start_time.strftime(
            "%H:%M"
        )
        if instance.start_time
        else "—"
    )

    end_text = (
        instance.end_time.strftime(
            "%H:%M"
        )
        if instance.end_time
        else "—"
    )

    room_text = (
        instance.room
        or "Not specified"
    )

    recipients = []

    if group is not None:
        students = User.objects.filter(
            role=User.Role.STUDENT,
            is_active=True,
            is_blocked=False,
            student_profile__group=group,
        )

        recipients.extend(
            list(students)
        )

    teacher_user = getattr(
        teacher_profile,
        "user",
        None,
    )

    if teacher_user is not None:
        recipients.append(
            teacher_user
        )

    _create_notifications(
        users=recipients,
        title="Schedule changed",
        message=(
            f"{course_name} for {group_name} "
            f"was updated: {day_name}, "
            f"{start_text}–{end_text}, "
            f"room {room_text}."
        ),
    )

    logger.info(
        "Schedule-change notifications created: "
        "lesson_id=%s changed_fields=%s",
        instance.id,
        ",".join(
            changed_fields
        ),
    )

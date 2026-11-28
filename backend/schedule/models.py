from django.db import models


class Lesson(models.Model):
    class Weekday(models.IntegerChoices):
        MONDAY = 1, "Monday"
        TUESDAY = 2, "Tuesday"
        WEDNESDAY = 3, "Wednesday"
        THURSDAY = 4, "Thursday"
        FRIDAY = 5, "Friday"
        SATURDAY = 6, "Saturday"

    class LessonType(models.TextChoices):
        LECTURE = "lecture", "Lecture"
        PRACTICE = "practice", "Practice"
        LAB = "lab", "Laboratory"

    course_offering = models.ForeignKey(
        "course.CourseOffering",
        on_delete=models.CASCADE,
        related_name="lessons",
    )

    weekday = models.PositiveSmallIntegerField(
        choices=Weekday.choices,
    )

    start_time = models.TimeField()

    end_time = models.TimeField()

    room = models.CharField(
        max_length=50,
    )

    lesson_type = models.CharField(
        max_length=20,
        choices=LessonType.choices,
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        ordering = [
            "weekday",
            "start_time",
        ]

    def __str__(self):
        return (
            f"{self.course_offering.course.name} - "
            f"{self.get_weekday_display()} "
            f"{self.start_time}"
        )
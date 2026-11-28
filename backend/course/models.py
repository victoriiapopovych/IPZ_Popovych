from django.db import models


class Course(models.Model):
    code = models.CharField(
        max_length=20,
        unique=True,
    )

    name = models.CharField(
        max_length=255,
    )

    department = models.ForeignKey(
        "academic.Department",
        on_delete=models.CASCADE,
        related_name="courses",
    )

    credits = models.PositiveSmallIntegerField(
        default=3,
    )

    is_active = models.BooleanField(
        default=True,
    )

    def __str__(self):
        return f"{self.code} - {self.name}"


class CourseOffering(models.Model):
    class Semester(models.IntegerChoices):
        FIRST = 1, "1"
        SECOND = 2, "2"
        THIRD = 3, "3"
        FOURTH = 4, "4"
        FIFTH = 5, "5"
        SIXTH = 6, "6"
        SEVENTH = 7, "7"
        EIGHTH = 8, "8"

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="offerings",
    )

    teacher = models.ForeignKey(
        "user.TeacherProfile",
        on_delete=models.SET_NULL,
        null=True,
        related_name="course_offerings",
    )

    group = models.ForeignKey(
        "academic.StudentGroup",
        on_delete=models.CASCADE,
        related_name="course_offerings",
    )

    semester = models.PositiveSmallIntegerField(
        choices=Semester.choices,
    )

    academic_year = models.CharField(
        max_length=9,
        help_text="Example: 2026/2027",
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "course",
                    "group",
                    "semester",
                    "academic_year",
                ],
                name="unique_course_offering",
            )
        ]

    def __str__(self):
        return (
            f"{self.course.name} - "
            f"{self.group.name} - "
            f"{self.academic_year}"
        )
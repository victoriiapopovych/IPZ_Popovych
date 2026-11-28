from django.db import models


class Assignment(models.Model):
    class AssignmentType(models.TextChoices):
        LAB = "lab", "Laboratory"
        PRACTICE = "practice", "Practical work"
        TEST = "test", "Test"
        MODULE = "module", "Module"
        EXAM = "exam", "Exam"
        OTHER = "other", "Other"

    course_offering = models.ForeignKey(
        "course.CourseOffering",
        on_delete=models.CASCADE,
        related_name="assignments",
    )

    title = models.CharField(
        max_length=255,
    )

    assignment_type = models.CharField(
        max_length=20,
        choices=AssignmentType.choices,
        default=AssignmentType.LAB,
    )

    max_score = models.PositiveSmallIntegerField(
        default=100,
    )

    due_date = models.DateTimeField(
        null=True,
        blank=True,
    )

    description = models.TextField(
        blank=True,
    )

    def __str__(self):
        return f"{self.course_offering.course.name} - {self.title}"


class Grade(models.Model):
    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name="grades",
    )

    student = models.ForeignKey(
        "user.StudentProfile",
        on_delete=models.CASCADE,
        related_name="grades",
    )

    score = models.PositiveSmallIntegerField()

    comment = models.TextField(
        blank=True,
    )

    graded_by = models.ForeignKey(
        "user.TeacherProfile",
        on_delete=models.SET_NULL,
        null=True,
        related_name="given_grades",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["assignment", "student"],
                name="unique_grade_per_assignment_student",
            )
        ]

    def __str__(self):
        return (
            f"{self.student.user.get_full_name()} - "
            f"{self.assignment.title}: {self.score}"
        )
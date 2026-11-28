from django.db import models


class Faculty(models.Model):
    name = models.CharField(
        max_length=255,
        unique=True,
    )

    abbreviation = models.CharField(
        max_length=20,
        unique=True,
    )

    def __str__(self):
        return f"{self.name} ({self.abbreviation})"


class Department(models.Model):
    name = models.CharField(
        max_length=255,
    )

    abbreviation = models.CharField(
        max_length=20,
    )

    faculty = models.ForeignKey(
        Faculty,
        on_delete=models.CASCADE,
        related_name="departments",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["faculty", "name"],
                name="unique_department_per_faculty",
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.abbreviation})"


class StudentGroup(models.Model):
    name = models.CharField(
        max_length=30,
        unique=True,
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name="student_groups",
    )

    course = models.PositiveSmallIntegerField()

    admission_year = models.PositiveSmallIntegerField()

    def __str__(self):
        return self.name
from rest_framework import serializers

from .models import Course, CourseOffering


class CourseSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(
        source="department.name",
        read_only=True,
    )

    class Meta:
        model = Course
        fields = [
            "id",
            "code",
            "name",
            "department",
            "department_name",
            "credits",
            "is_active",
        ]


class CourseOfferingSerializer(serializers.ModelSerializer):
    course_name = serializers.CharField(
        source="course.name",
        read_only=True,
    )

    group_name = serializers.CharField(
        source="group.name",
        read_only=True,
    )

    teacher_name = serializers.CharField(
        source="teacher.user.get_full_name",
        read_only=True,
    )

    class Meta:
        model = CourseOffering
        fields = [
            "id",
            "course",
            "course_name",
            "teacher",
            "teacher_name",
            "group",
            "group_name",
            "semester",
            "academic_year",
            "is_active",
        ]
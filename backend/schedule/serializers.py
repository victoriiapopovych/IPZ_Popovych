from rest_framework import serializers

from .models import Lesson


class LessonSerializer(serializers.ModelSerializer):
    course_name = serializers.CharField(
        source="course_offering.course.name",
        read_only=True,
    )

    group_name = serializers.CharField(
        source="course_offering.group.name",
        read_only=True,
    )

    teacher_name = serializers.CharField(
        source="course_offering.teacher.user.get_full_name",
        read_only=True,
    )

    weekday_name = serializers.CharField(
        source="get_weekday_display",
        read_only=True,
    )

    lesson_type_name = serializers.CharField(
        source="get_lesson_type_display",
        read_only=True,
    )

    class Meta:
        model = Lesson
        fields = [
            "id",
            "course_offering",
            "course_name",
            "group_name",
            "teacher_name",
            "weekday",
            "weekday_name",
            "start_time",
            "end_time",
            "room",
            "lesson_type",
            "lesson_type_name",
            "is_active",
        ]
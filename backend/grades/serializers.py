from rest_framework import serializers

from .models import Assignment, Grade


class AssignmentSerializer(serializers.ModelSerializer):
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

    class Meta:
        model = Assignment
        fields = [
            "id",
            "course_offering",
            "course_name",
            "group_name",
            "teacher_name",
            "title",
            "assignment_type",
            "max_score",
            "due_date",
            "description",
        ]


class GradeSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(
        source="student.user.get_full_name",
        read_only=True,
    )

    student_number = serializers.CharField(
        source="student.student_number",
        read_only=True,
    )

    assignment_title = serializers.CharField(
        source="assignment.title",
        read_only=True,
    )

    course_name = serializers.CharField(
        source="assignment.course_offering.course.name",
        read_only=True,
    )

    max_score = serializers.IntegerField(
        source="assignment.max_score",
        read_only=True,
    )

    graded_by_name = serializers.CharField(
        source="graded_by.user.get_full_name",
        read_only=True,
    )

    class Meta:
        model = Grade
        fields = [
            "id",
            "assignment",
            "assignment_title",
            "course_name",
            "student",
            "student_name",
            "student_number",
            "score",
            "max_score",
            "comment",
            "graded_by",
            "graded_by_name",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "graded_by",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        assignment = attrs.get(
            "assignment",
            getattr(self.instance, "assignment", None),
        )

        student = attrs.get(
            "student",
            getattr(self.instance, "student", None),
        )

        score = attrs.get(
            "score",
            getattr(self.instance, "score", None),
        )

        if (
            assignment
            and score is not None
            and score > assignment.max_score
        ):
            raise serializers.ValidationError(
                {
                    "score": (
                        f"Score cannot exceed "
                        f"{assignment.max_score}."
                    )
                }
            )

        if assignment and student:
            offering_group = assignment.course_offering.group

            if student.group != offering_group:
                raise serializers.ValidationError(
                    {
                        "student": (
                            "Student does not belong to "
                            "the group of this course."
                        )
                    }
                )

        request = self.context.get("request")

        if (
            request
            and request.user.is_authenticated
            and request.user.role == "teacher"
            and assignment
        ):
            try:
                teacher = request.user.teacher_profile
            except Exception:
                raise serializers.ValidationError(
                    "Teacher profile does not exist."
                )

            if assignment.course_offering.teacher != teacher:
                raise serializers.ValidationError(
                    "You cannot grade students from another course."
                )

        return attrs
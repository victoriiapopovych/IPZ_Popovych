from rest_framework import serializers

from .models import Faculty, Department, StudentGroup


class FacultySerializer(serializers.ModelSerializer):
    class Meta:
        model = Faculty
        fields = [
            "id",
            "name",
            "abbreviation",
        ]


class DepartmentSerializer(serializers.ModelSerializer):
    faculty_name = serializers.CharField(
        source="faculty.name",
        read_only=True,
    )

    class Meta:
        model = Department
        fields = [
            "id",
            "name",
            "abbreviation",
            "faculty",
            "faculty_name",
        ]


class StudentGroupSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(
        source="department.name",
        read_only=True,
    )

    faculty_name = serializers.CharField(
        source="department.faculty.name",
        read_only=True,
    )

    class Meta:
        model = StudentGroup
        fields = [
            "id",
            "name",
            "department",
            "department_name",
            "faculty_name",
            "course",
            "admission_year",
        ]
import logging

from django.contrib.auth.password_validation import validate_password
from django.db import transaction

from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed

from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
)

from academic.models import StudentGroup
from audit.models import AuditLog

from .models import (
    StudentProfile,
    TeacherProfile,
    User,
)


logger = logging.getLogger(__name__)


def create_audit_log(user, action, description):
    """
    Creates an audit log without breaking the main operation
    if audit logging unexpectedly fails.
    """
    try:
        AuditLog.objects.create(
            user=user,
            action=action,
            description=description,
        )
    except Exception:
        logger.exception(
            "Failed to create audit log: action=%s, user_id=%s",
            action,
            getattr(user, "id", None),
        )


class StudentProfileSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(
        source="group.name",
        read_only=True,
    )

    class Meta:
        model = StudentProfile
        fields = [
            "student_number",
            "group",
            "group_name",
            "date_of_birth",
            "phone_number",
            "telegram",
            "bio",
        ]

        read_only_fields = [
            "student_number",
            "group",
            "group_name",
        ]


class StudentPublicProfileSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(
        source="group.name",
        read_only=True,
    )

    class Meta:
        model = StudentProfile
        fields = [
            "group_name",
            "telegram",
            "bio",
        ]


class TeacherProfileSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(
        source="department.name",
        read_only=True,
    )

    class Meta:
        model = TeacherProfile
        fields = [
            "department",
            "department_name",
            "academic_title",
            "phone_number",
            "bio",
        ]

        read_only_fields = [
            "department",
            "department_name",
        ]


class UserListSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "is_blocked",
        ]


class UserDetailSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=False,
    )

    student_profile = StudentProfileSerializer(
        required=False,
    )

    teacher_profile = TeacherProfileSerializer(
        required=False,
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "password",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "is_blocked",
            "student_profile",
            "teacher_profile",
        ]

        read_only_fields = [
            "id",
            "role",
            "is_active",
            "is_blocked",
        ]

    def validate_password(self, value):
        validate_password(
            value,
            user=self.instance,
        )

        return value

    def validate(self, attrs):
        instance = self.instance

        if instance is None:
            return attrs

        student_profile_data = attrs.get(
            "student_profile"
        )

        teacher_profile_data = attrs.get(
            "teacher_profile"
        )

        if (
            student_profile_data is not None
            and instance.role != User.Role.STUDENT
        ):
            raise serializers.ValidationError(
                {
                    "student_profile":
                        "Only student users can update "
                        "a student profile."
                }
            )

        if (
            teacher_profile_data is not None
            and instance.role != User.Role.TEACHER
        ):
            raise serializers.ValidationError(
                {
                    "teacher_profile":
                        "Only teacher users can update "
                        "a teacher profile."
                }
            )

        return attrs

    def create(self, validated_data):
        password = validated_data.pop(
            "password",
            None,
        )

        validated_data.pop(
            "student_profile",
            None,
        )

        validated_data.pop(
            "teacher_profile",
            None,
        )

        return User.objects.create_user(
            password=password,
            **validated_data,
        )

    @transaction.atomic
    def update(self, instance, validated_data):
        password = validated_data.pop(
            "password",
            None,
        )

        student_profile_data = validated_data.pop(
            "student_profile",
            None,
        )

        teacher_profile_data = validated_data.pop(
            "teacher_profile",
            None,
        )

        for attribute, value in validated_data.items():
            setattr(
                instance,
                attribute,
                value,
            )

        if password:
            instance.set_password(password)

        instance.save()

        if (
            student_profile_data is not None
            and instance.role == User.Role.STUDENT
        ):
            try:
                student_profile = instance.student_profile
            except StudentProfile.DoesNotExist:
                raise serializers.ValidationError(
                    {
                        "student_profile":
                            "Student profile does not exist."
                    }
                )

            for attribute, value in (
                student_profile_data.items()
            ):
                setattr(
                    student_profile,
                    attribute,
                    value,
                )

            student_profile.save()

        if (
            teacher_profile_data is not None
            and instance.role == User.Role.TEACHER
        ):
            try:
                teacher_profile = instance.teacher_profile
            except TeacherProfile.DoesNotExist:
                raise serializers.ValidationError(
                    {
                        "teacher_profile":
                            "Teacher profile does not exist."
                    }
                )

            for attribute, value in (
                teacher_profile_data.items()
            ):
                setattr(
                    teacher_profile,
                    attribute,
                    value,
                )

            teacher_profile.save()

        return instance


class StudentPublicSerializer(serializers.ModelSerializer):
    student_profile = StudentPublicProfileSerializer(
        read_only=True,
    )

    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "student_profile",
        ]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
    )

    password_confirm = serializers.CharField(
        write_only=True,
    )

    student_number = serializers.CharField(
        write_only=True,
    )

    group = serializers.PrimaryKeyRelatedField(
        queryset=StudentGroup.objects.all(),
        required=False,
        allow_null=True,
        write_only=True,
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "password",
            "password_confirm",
            "first_name",
            "last_name",
            "student_number",
            "group",
        ]

        read_only_fields = [
            "id",
        ]

    def validate_password(self, value):
        validate_password(value)

        return value

    def validate(self, attrs):
        if (
            attrs["password"]
            != attrs["password_confirm"]
        ):
            raise serializers.ValidationError(
                {
                    "password_confirm":
                        "Passwords do not match."
                }
            )

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop(
            "password_confirm"
        )

        student_number = validated_data.pop(
            "student_number"
        )

        group = validated_data.pop(
            "group",
            None,
        )

        password = validated_data.pop(
            "password"
        )

        user = User.objects.create_user(
            password=password,
            role=User.Role.STUDENT,
            **validated_data,
        )

        StudentProfile.objects.create(
            user=user,
            student_number=student_number,
            group=group,
        )

        return user


class CustomTokenObtainPairSerializer(
    TokenObtainPairSerializer
):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token["user_id"] = user.id
        token["email"] = user.email
        token["role"] = user.role

        return token

    def validate(self, attrs):
        attempted_email = attrs.get(
            self.username_field,
            "",
        )

        try:
            data = super().validate(attrs)

        except AuthenticationFailed:
            attempted_user = (
                User.objects
                .filter(
                    email__iexact=attempted_email
                )
                .first()
            )

            logger.warning(
                "Failed login attempt: "
                "email=%s, user_exists=%s",
                attempted_email,
                attempted_user is not None,
            )

            create_audit_log(
                user=attempted_user,
                action=AuditLog.Action.LOGIN_FAILED,
                description=(
                    "Failed login attempt "
                    f"for email {attempted_email}."
                ),
            )

            raise

        if self.user.is_blocked:
            logger.warning(
                "Blocked user attempted login: "
                "user_id=%s, email=%s",
                self.user.id,
                self.user.email,
            )

            create_audit_log(
                user=self.user,
                action=AuditLog.Action.LOGIN_FAILED,
                description=(
                    "Blocked user attempted to log in."
                ),
            )

            raise serializers.ValidationError(
                {
                    "detail":
                        "This account is blocked."
                }
            )

        logger.info(
            "User logged in successfully: "
            "user_id=%s, email=%s, role=%s",
            self.user.id,
            self.user.email,
            self.user.role,
        )

        create_audit_log(
            user=self.user,
            action=AuditLog.Action.LOGIN,
            description=(
                "User logged in successfully."
            ),
        )

        data["user"] = {
            "id": self.user.id,
            "email": self.user.email,
            "first_name": self.user.first_name,
            "last_name": self.user.last_name,
            "role": self.user.role,
        }

        return data


class ChangeRoleSerializer(serializers.Serializer):
    role = serializers.ChoiceField(
        choices=User.Role.choices,
    )
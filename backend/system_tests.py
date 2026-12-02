from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from academic.models import (
    Department,
    Faculty,
    StudentGroup,
)
from audit.models import AuditLog
from course.models import (
    Course,
    CourseOffering,
)
from grades.models import (
    Assignment,
    Grade,
)
from user.models import (
    StudentProfile,
    TeacherProfile,
    User,
)


class StudentHubSystemTests(APITestCase):
    """
    End-to-end backend tests for StudentHub.

    The suite checks authentication, roles, access control,
    academic management, course visibility, grades and audit logging.
    """

    PASSWORD = "StrongPass123!"

    @classmethod
    def setUpTestData(cls):
        # =========================================================
        # ACADEMIC STRUCTURE
        # =========================================================

        cls.faculty = Faculty.objects.create(
            name="Faculty of Computer Science",
            abbreviation="FCS",
        )

        cls.department = Department.objects.create(
            name="Department of Software Engineering",
            abbreviation="SE",
            faculty=cls.faculty,
        )

        cls.group_31 = StudentGroup.objects.create(
            name="SE-31",
            department=cls.department,
            course=3,
            admission_year=2024,
        )

        cls.group_32 = StudentGroup.objects.create(
            name="SE-32",
            department=cls.department,
            course=3,
            admission_year=2024,
        )

        # =========================================================
        # USERS
        # =========================================================

        cls.admin = User.objects.create_superuser(
            email="admin@test.com",
            password=cls.PASSWORD,
            first_name="System",
            last_name="Admin",
            role=User.Role.ADMIN,
        )

        cls.manager = User.objects.create_user(
            email="manager@test.com",
            password=cls.PASSWORD,
            first_name="Iryna",
            last_name="Bondar",
            role=User.Role.ACADEMIC_MANAGER,
        )

        cls.teacher_1 = User.objects.create_user(
            email="teacher1@test.com",
            password=cls.PASSWORD,
            first_name="Andrii",
            last_name="Shevchenko",
            role=User.Role.TEACHER,
        )

        cls.teacher_2 = User.objects.create_user(
            email="teacher2@test.com",
            password=cls.PASSWORD,
            first_name="Test",
            last_name="Teacher",
            role=User.Role.TEACHER,
        )

        cls.teacher_profile_1 = TeacherProfile.objects.create(
            user=cls.teacher_1,
            department=cls.department,
            academic_title="Associate Professor",
        )

        cls.teacher_profile_2 = TeacherProfile.objects.create(
            user=cls.teacher_2,
            department=cls.department,
            academic_title="Assistant",
        )

        cls.student_1 = User.objects.create_user(
            email="student1@test.com",
            password=cls.PASSWORD,
            first_name="Viktoriia",
            last_name="Popovych",
            role=User.Role.STUDENT,
        )

        cls.student_2 = User.objects.create_user(
            email="student2@test.com",
            password=cls.PASSWORD,
            first_name="Anna",
            last_name="Koval",
            role=User.Role.STUDENT,
        )

        cls.student_3 = User.objects.create_user(
            email="student3@test.com",
            password=cls.PASSWORD,
            first_name="Oleh",
            last_name="Melnyk",
            role=User.Role.STUDENT,
        )

        cls.student_profile_1 = StudentProfile.objects.create(
            user=cls.student_1,
            student_number="ST001",
            group=cls.group_31,
        )

        cls.student_profile_2 = StudentProfile.objects.create(
            user=cls.student_2,
            student_number="ST002",
            group=cls.group_32,
        )

        cls.student_profile_3 = StudentProfile.objects.create(
            user=cls.student_3,
            student_number="ST003",
            group=cls.group_31,
        )

        # =========================================================
        # COURSES / OFFERINGS
        # =========================================================

        cls.course = Course.objects.create(
            code="SE301",
            name="Software Engineering",
            department=cls.department,
            credits=4,
            is_active=True,
        )

        cls.offering_31 = CourseOffering.objects.create(
            course=cls.course,
            teacher=cls.teacher_profile_1,
            group=cls.group_31,
            semester=5,
            academic_year="2026/2027",
            is_active=True,
        )

        cls.offering_32 = CourseOffering.objects.create(
            course=cls.course,
            teacher=cls.teacher_profile_2,
            group=cls.group_32,
            semester=5,
            academic_year="2026/2027",
            is_active=True,
        )

        # =========================================================
        # ASSIGNMENTS / GRADES
        # =========================================================

        cls.assignment_31 = Assignment.objects.create(
            course_offering=cls.offering_31,
            title="Laboratory Work 1",
            assignment_type="lab",
            max_score=Decimal("30.00"),
            due_date=timezone.now() + timedelta(days=7),
            description="Test assignment for SE-31.",
        )

        cls.assignment_32 = Assignment.objects.create(
            course_offering=cls.offering_32,
            title="Laboratory Work 1",
            assignment_type="lab",
            max_score=Decimal("30.00"),
            due_date=timezone.now() + timedelta(days=7),
            description="Test assignment for SE-32.",
        )

        cls.grade_1 = Grade.objects.create(
            assignment=cls.assignment_31,
            student=cls.student_profile_1,
            score=Decimal("28.00"),
            comment="Good work.",
            graded_by=cls.teacher_profile_1,
        )

        cls.grade_2 = Grade.objects.create(
            assignment=cls.assignment_32,
            student=cls.student_profile_2,
            score=Decimal("25.00"),
            comment="Good result.",
            graded_by=cls.teacher_profile_2,
        )

    # =============================================================
    # HELPERS
    # =============================================================

    def authenticate(self, user):
        self.client.force_authenticate(
            user=user,
        )

    @staticmethod
    def results(response):
        data = response.data

        if isinstance(data, dict):
            return data.get(
                "results",
                [],
            )

        if isinstance(data, list):
            return data

        return []

    # =============================================================
    # 01. AUTHENTICATION
    # =============================================================

    def test_01_valid_login_returns_tokens_and_user(self):
        response = self.client.post(
            "/api/token/",
            {
                "email": self.student_1.email,
                "password": self.PASSWORD,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn(
            "access",
            response.data,
        )
        self.assertIn(
            "refresh",
            response.data,
        )
        self.assertEqual(
            response.data["user"]["role"],
            User.Role.STUDENT,
        )

        self.assertTrue(
            AuditLog.objects.filter(
                user=self.student_1,
                action=AuditLog.Action.LOGIN,
            ).exists()
        )

    # =============================================================
    # 02. FAILED LOGIN
    # =============================================================

    def test_02_invalid_password_creates_failed_login_audit(self):
        response = self.client.post(
            "/api/token/",
            {
                "email": self.student_1.email,
                "password": "WrongPassword123!",
            },
            format="json",
        )

        self.assertIn(
            response.status_code,
            (
                status.HTTP_400_BAD_REQUEST,
                status.HTTP_401_UNAUTHORIZED,
            ),
        )

        self.assertTrue(
            AuditLog.objects.filter(
                user=self.student_1,
                action=AuditLog.Action.LOGIN_FAILED,
            ).exists()
        )

    # =============================================================
    # 03. BLOCKED LOGIN
    # =============================================================

    def test_03_blocked_user_cannot_login(self):
        self.student_1.is_blocked = True
        self.student_1.save(
            update_fields=[
                "is_blocked",
            ]
        )

        response = self.client.post(
            "/api/token/",
            {
                "email": self.student_1.email,
                "password": self.PASSWORD,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertIn(
            "blocked",
            str(response.data).lower(),
        )

    # =============================================================
    # 04. ADMIN BLOCK
    # =============================================================

    def test_04_admin_can_block_user(self):
        self.authenticate(
            self.admin
        )

        response = self.client.patch(
            (
                "/api/user/users/"
                f"{self.teacher_2.id}/block/"
            ),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.teacher_2.refresh_from_db()

        self.assertTrue(
            self.teacher_2.is_blocked
        )

        self.assertTrue(
            AuditLog.objects.filter(
                user=self.admin,
                action=AuditLog.Action.USER_BLOCKED,
            ).exists()
        )

    # =============================================================
    # 05. ADMIN UNBLOCK
    # =============================================================

    def test_05_admin_can_unblock_user(self):
        self.teacher_2.is_blocked = True
        self.teacher_2.save(
            update_fields=[
                "is_blocked",
            ]
        )

        self.authenticate(
            self.admin
        )

        response = self.client.patch(
            (
                "/api/user/users/"
                f"{self.teacher_2.id}/unblock/"
            ),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.teacher_2.refresh_from_db()

        self.assertFalse(
            self.teacher_2.is_blocked
        )

        self.assertTrue(
            AuditLog.objects.filter(
                user=self.admin,
                action=AuditLog.Action.USER_UNBLOCKED,
            ).exists()
        )

    # =============================================================
    # 06. ADMIN ROLE CHANGE
    # =============================================================

    def test_06_admin_can_change_user_role(self):
        self.authenticate(
            self.admin
        )

        response = self.client.patch(
            (
                "/api/user/users/"
                f"{self.teacher_2.id}/change-role/"
            ),
            {
                "role":
                    User.Role.ACADEMIC_MANAGER,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.teacher_2.refresh_from_db()

        self.assertEqual(
            self.teacher_2.role,
            User.Role.ACADEMIC_MANAGER,
        )

        self.assertTrue(
            AuditLog.objects.filter(
                user=self.admin,
                action=AuditLog.Action.ROLE_CHANGED,
            ).exists()
        )

    # =============================================================
    # 07. ADMIN SELF-PROTECTION
    # =============================================================

    def test_07_admin_cannot_block_own_account(self):
        self.authenticate(
            self.admin
        )

        response = self.client.patch(
            (
                "/api/user/users/"
                f"{self.admin.id}/block/"
            ),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.admin.refresh_from_db()

        self.assertFalse(
            self.admin.is_blocked
        )

    # =============================================================
    # 08. ACADEMIC MANAGER CHANGES STUDENT GROUP
    # =============================================================

    def test_08_manager_can_update_student_academic_group(self):
        self.authenticate(
            self.manager
        )

        response = self.client.patch(
            (
                "/api/user/students/"
                f"{self.student_1.id}/academic/"
            ),
            {
                "group": self.group_32.id,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.student_profile_1.refresh_from_db()

        self.assertEqual(
            self.student_profile_1.group_id,
            self.group_32.id,
        )

    # =============================================================
    # 09. STUDENT CANNOT MANAGE ACADEMIC DATA
    # =============================================================

    def test_09_student_cannot_change_own_academic_group(self):
        self.authenticate(
            self.student_1
        )

        response = self.client.patch(
            (
                "/api/user/students/"
                f"{self.student_1.id}/academic/"
            ),
            {
                "group": self.group_32.id,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.student_profile_1.refresh_from_db()

        self.assertEqual(
            self.student_profile_1.group_id,
            self.group_31.id,
        )

    # =============================================================
    # 10. TEACHER SEES ONLY OWN OFFERINGS
    # =============================================================

    def test_10_teacher_sees_only_own_course_offerings(self):
        self.authenticate(
            self.teacher_1
        )

        response = self.client.get(
            "/api/course/offerings/",
            {
                "page_size": 100,
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        ids = {
            item["id"]
            for item in self.results(
                response
            )
        }

        self.assertEqual(
            ids,
            {
                self.offering_31.id,
            },
        )

    # =============================================================
    # 11. STUDENT SEES ONLY OWN GROUP OFFERINGS
    # =============================================================

    def test_11_student_sees_only_current_group_offerings(self):
        self.authenticate(
            self.student_1
        )

        response = self.client.get(
            "/api/course/offerings/",
            {
                "page_size": 100,
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        ids = {
            item["id"]
            for item in self.results(
                response
            )
        }

        self.assertEqual(
            ids,
            {
                self.offering_31.id,
            },
        )

    # =============================================================
    # 12. ADMIN SEES ALL OFFERINGS
    # =============================================================

    def test_12_admin_sees_all_course_offerings(self):
        self.authenticate(
            self.admin
        )

        response = self.client.get(
            "/api/course/offerings/",
            {
                "page_size": 100,
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        ids = {
            item["id"]
            for item in self.results(
                response
            )
        }

        self.assertEqual(
            ids,
            {
                self.offering_31.id,
                self.offering_32.id,
            },
        )

    # =============================================================
    # 13. GRADE VALIDATION
    # =============================================================

    def test_13_grade_cannot_exceed_assignment_max_score(self):
        self.authenticate(
            self.teacher_1
        )

        response = self.client.post(
            "/api/grades/grades/",
            {
                "assignment":
                    self.assignment_31.id,
                "student":
                    self.student_profile_3.id,
                "score": "31.00",
                "comment":
                    "Invalid score test.",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(
            Grade.objects.filter(
                assignment=self.assignment_31,
                student=self.student_profile_3,
            ).exists()
        )

    # =============================================================
    # 14. VALID GRADE CREATION
    # =============================================================

    def test_14_teacher_can_create_valid_grade(self):
        self.authenticate(
            self.teacher_1
        )

        response = self.client.post(
            "/api/grades/grades/",
            {
                "assignment":
                    self.assignment_31.id,
                "student":
                    self.student_profile_3.id,
                "score": "29.00",
                "comment":
                    "Very good.",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        grade = Grade.objects.get(
            assignment=self.assignment_31,
            student=self.student_profile_3,
        )

        self.assertEqual(
            grade.score,
            Decimal("29.00"),
        )

        self.assertEqual(
            grade.graded_by_id,
            self.teacher_profile_1.id,
        )

    # =============================================================
    # 15. STUDENT SEES ONLY OWN GRADES
    # =============================================================

    def test_15_student_sees_only_own_grades(self):
        self.authenticate(
            self.student_1
        )

        response = self.client.get(
            "/api/grades/grades/",
            {
                "page_size": 100,
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        ids = {
            item["id"]
            for item in self.results(
                response
            )
        }

        self.assertEqual(
            ids,
            {
                self.grade_1.id,
            },
        )

    # =============================================================
    # 16. ADMIN CREATES TEACHER + TEACHER PROFILE
    # =============================================================

    def test_16_admin_creates_teacher_with_teacher_profile(self):
        self.authenticate(
            self.admin
        )

        response = self.client.post(
            "/api/user/users/",
            {
                "email":
                    "newteacher@test.com",
                "password":
                    "NewTeacher123!",
                "first_name":
                    "New",
                "last_name":
                    "Teacher",
                "role":
                    User.Role.TEACHER,
                "teacher_department":
                    self.department.id,
                "academic_title":
                    "Assistant",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        new_teacher = User.objects.get(
            email="newteacher@test.com"
        )

        self.assertEqual(
            new_teacher.role,
            User.Role.TEACHER,
        )

        self.assertTrue(
            TeacherProfile.objects.filter(
                user=new_teacher,
                department=self.department,
            ).exists()
        )

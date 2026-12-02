from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class TeacherOverviewPage(QWidget):
    """Dashboard for users with the teacher role."""

    open_page_requested = Signal(str)

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.offerings = []
        self.lessons = []
        self.assignments = []
        self.grades = []

        self.setObjectName("teacherOverviewPage")

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        scroll = QScrollArea()
        scroll.setObjectName("teacherOverviewScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        content.setObjectName("teacherOverviewContent")

        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 26, 30, 30)
        layout.setSpacing(18)

        # Header
        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(4)

        self.title_label = QLabel(self._welcome_title())
        self.title_label.setObjectName("teacherOverviewTitle")

        subtitle = QLabel(
            "Your teaching workspace for courses, assignments, schedules and grades."
        )
        subtitle.setObjectName("teacherOverviewSubtitle")

        title_area.addWidget(self.title_label)
        title_area.addWidget(subtitle)

        refresh_button = QPushButton("↻  Refresh")
        refresh_button.setObjectName("teacherRefreshButton")
        refresh_button.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_button.clicked.connect(self.refresh)

        header.addLayout(title_area)
        header.addStretch()
        header.addWidget(refresh_button)

        layout.addLayout(header)

        # Stats
        stats = QGridLayout()
        stats.setHorizontalSpacing(14)
        stats.setVerticalSpacing(14)

        self.courses_value = QLabel("0")
        self.lessons_value = QLabel("0")
        self.assignments_value = QLabel("0")
        self.graded_value = QLabel("0")

        stats.addWidget(
            self._stat_card(
                "MY COURSES",
                self.courses_value,
                "Active course offerings",
                accent=True,
            ),
            0,
            0,
        )
        stats.addWidget(
            self._stat_card(
                "LESSONS",
                self.lessons_value,
                "Scheduled lessons",
            ),
            0,
            1,
        )
        stats.addWidget(
            self._stat_card(
                "ASSIGNMENTS",
                self.assignments_value,
                "Published assessments",
            ),
            0,
            2,
        )
        stats.addWidget(
            self._stat_card(
                "GRADED WORKS",
                self.graded_value,
                "Submitted grades",
            ),
            0,
            3,
        )

        for column in range(4):
            stats.setColumnStretch(column, 1)

        layout.addLayout(stats)

        # Main content
        dashboard = QGridLayout()
        dashboard.setHorizontalSpacing(16)
        dashboard.setVerticalSpacing(16)

        self.schedule_section = self._create_section(
            "Teaching schedule",
            "Open schedule",
            "schedule",
        )
        self.assignments_section = self._create_section(
            "Recent assignments",
            "Open assignments",
            "assignments",
        )
        self.courses_section = self._create_section(
            "My courses",
            "View all courses",
            "courses",
        )
        self.grades_section = self._create_section(
            "Recent grading activity",
            "Open gradebook",
            "grades",
        )

        dashboard.addWidget(self.schedule_section[0], 0, 0)
        dashboard.addWidget(self.assignments_section[0], 0, 1)
        dashboard.addWidget(self.courses_section[0], 1, 0)
        dashboard.addWidget(self.grades_section[0], 1, 1)

        dashboard.setColumnStretch(0, 1)
        dashboard.setColumnStretch(1, 1)

        layout.addLayout(dashboard)
        layout.addStretch()

        scroll.setWidget(content)
        root.addWidget(scroll)

    def _stat_card(self, title, value_label, description, accent=False):
        card = QFrame()
        card.setObjectName(
            "accentTeacherStatCard" if accent else "teacherStatCard"
        )
        card.setMinimumHeight(106)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 15, 18, 15)
        layout.setSpacing(3)

        title_label = QLabel(title)
        title_label.setObjectName("teacherStatTitle")

        value_label.setObjectName("teacherStatValue")

        description_label = QLabel(description)
        description_label.setObjectName("teacherStatDescription")

        layout.addWidget(title_label)
        layout.addStretch()
        layout.addWidget(value_label)
        layout.addWidget(description_label)

        return card

    def _create_section(self, title, action_text, route_key):
        card = QFrame()
        card.setObjectName("teacherDashboardSection")
        card.setMinimumHeight(220)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        header = QHBoxLayout()

        title_label = QLabel(title)
        title_label.setObjectName("teacherSectionTitle")

        action = QPushButton(action_text)
        action.setObjectName("teacherSectionAction")
        action.setCursor(Qt.CursorShape.PointingHandCursor)
        action.clicked.connect(
            lambda checked=False, key=route_key:
            self.open_page_requested.emit(key)
        )

        header.addWidget(title_label)
        header.addStretch()
        header.addWidget(action)

        separator = QFrame()
        separator.setObjectName("teacherSectionSeparator")
        separator.setFixedHeight(1)

        body = QVBoxLayout()
        body.setSpacing(7)

        layout.addLayout(header)
        layout.addWidget(separator)
        layout.addLayout(body)
        layout.addStretch()

        return card, body

    def refresh(self):
        try:
            self.offerings = self._results(
                self.api_client.get(
                    "/course/offerings/",
                    params={"page_size": 100},
                )
            )
            self.lessons = self._results(
                self.api_client.get(
                    "/schedule/lessons/",
                    params={"page_size": 100},
                )
            )
            self.assignments = self._results(
                self.api_client.get(
                    "/grades/assignments/",
                    params={"page_size": 100},
                )
            )
            self.grades = self._results(
                self.api_client.get(
                    "/grades/grades/",
                    params={"page_size": 100},
                )
            )
        except (ConnectionError, ValueError):
            # Keep the page usable even if one backend request fails.
            self.offerings = self.offerings or []
            self.lessons = self.lessons or []
            self.assignments = self.assignments or []
            self.grades = self.grades or []

        self._render()

    def _render(self):
        active_offerings = [
            item
            for item in self.offerings
            if item.get("is_active", True)
        ]

        self.courses_value.setText(str(len(active_offerings)))
        self.lessons_value.setText(str(len(self.lessons)))
        self.assignments_value.setText(str(len(self.assignments)))
        self.graded_value.setText(str(len(self.grades)))

        self._fill_schedule()
        self._fill_assignments()
        self._fill_courses()
        self._fill_grades()

    def _fill_schedule(self):
        body = self.schedule_section[1]
        self._clear_layout(body)

        items = list(self.lessons)[:4]

        if not items:
            self._add_empty(body, "No lessons scheduled yet.")
            return

        for lesson in items:
            weekday = self._text(
                lesson,
                "weekday_display",
                "weekday",
                default="Lesson",
            )
            time_text = self._lesson_time(lesson)
            course = self._course_name(lesson)
            room = self._text(lesson, "room", default="Room not set")

            self._add_row(
                body,
                course,
                f"{weekday} • {time_text} • {room}",
            )

    def _fill_assignments(self):
        body = self.assignments_section[1]
        self._clear_layout(body)

        assignments = sorted(
            self.assignments,
            key=lambda item: str(item.get("due_date") or ""),
            reverse=True,
        )[:4]

        if not assignments:
            self._add_empty(body, "No assignments created yet.")
            return

        for assignment in assignments:
            title = self._text(
                assignment,
                "title",
                "assignment_title",
                default="Assignment",
            )
            course = self._course_name(assignment)
            due_date = self._format_date(assignment.get("due_date"))

            self._add_row(
                body,
                title,
                f"{course} • Due {due_date}",
            )

    def _fill_courses(self):
        body = self.courses_section[1]
        self._clear_layout(body)

        items = self.offerings[:4]

        if not items:
            self._add_empty(body, "No course offerings assigned yet.")
            return

        for offering in items:
            course = self._course_name(offering)
            group = self._group_name(offering)
            year = self._text(
                offering,
                "academic_year",
                default="Academic year not set",
            )

            self._add_row(
                body,
                course,
                f"{group} • {year}",
            )

    def _fill_grades(self):
        body = self.grades_section[1]
        self._clear_layout(body)

        items = sorted(
            self.grades,
            key=lambda item: str(item.get("updated_at") or ""),
            reverse=True,
        )[:4]

        if not items:
            self._add_empty(body, "No grading activity yet.")
            return

        for grade in items:
            student = self._text(
                grade,
                "student_name",
                "student_full_name",
                default="Student",
            )
            assignment = self._text(
                grade,
                "assignment_title",
                default="Assignment",
            )
            score = grade.get("score")
            max_score = grade.get("max_score")

            score_text = (
                f"{score}/{max_score}"
                if score is not None and max_score is not None
                else "Graded"
            )

            self._add_row(
                body,
                student,
                f"{assignment} • {score_text}",
            )

    def _add_row(self, layout, title, description):
        row = QFrame()
        row.setObjectName("teacherDashboardItem")

        row_layout = QVBoxLayout(row)
        row_layout.setContentsMargins(12, 9, 12, 9)
        row_layout.setSpacing(2)

        title_label = QLabel(title)
        title_label.setObjectName("teacherItemTitle")
        title_label.setWordWrap(True)

        description_label = QLabel(description)
        description_label.setObjectName("teacherItemDescription")
        description_label.setWordWrap(True)

        row_layout.addWidget(title_label)
        row_layout.addWidget(description_label)

        layout.addWidget(row)

    @staticmethod
    def _add_empty(layout, text):
        label = QLabel(text)
        label.setObjectName("teacherEmptyText")
        label.setWordWrap(True)
        layout.addWidget(label)

    @staticmethod
    def _clear_layout(layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child_layout = item.layout()

            if widget is not None:
                widget.deleteLater()
            elif child_layout is not None:
                TeacherOverviewPage._clear_layout(child_layout)

    def set_profile(self, profile):
        self.profile = profile
        self.title_label.setText(self._welcome_title())

    def _welcome_title(self):
        first_name = str(self.profile.get("first_name") or "").strip()
        return f"Teaching overview{', ' + first_name if first_name else ''}"

    @staticmethod
    def _results(data):
        if isinstance(data, dict):
            return data.get("results", [])
        if isinstance(data, list):
            return data
        return []

    @staticmethod
    def _text(data, *keys, default="—"):
        for key in keys:
            value = data.get(key)
            if value not in (None, ""):
                return str(value)
        return default

    @staticmethod
    def _nested_text(data, parent_key, *keys):
        value = data.get(parent_key)
        if not isinstance(value, dict):
            return None

        for key in keys:
            nested = value.get(key)
            if nested not in (None, ""):
                return str(nested)

        return None

    def _course_name(self, item):
        direct = self._text(
            item,
            "course_name",
            "course_title",
            default="",
        )
        if direct:
            return direct

        nested = self._nested_text(
            item,
            "course",
            "name",
            "title",
            "code",
        )
        if nested:
            return nested

        offering = item.get("course_offering")
        if isinstance(offering, dict):
            direct = self._text(
                offering,
                "course_name",
                "course_title",
                default="",
            )
            if direct:
                return direct

            nested = self._nested_text(
                offering,
                "course",
                "name",
                "title",
                "code",
            )
            if nested:
                return nested

        return "Course"

    def _group_name(self, item):
        direct = self._text(
            item,
            "group_name",
            "student_group_name",
            default="",
        )
        if direct:
            return direct

        nested = self._nested_text(
            item,
            "group",
            "name",
        )
        return nested or "Group not set"

    @staticmethod
    def _lesson_time(lesson):
        start = str(lesson.get("start_time") or lesson.get("start") or "")
        end = str(lesson.get("end_time") or lesson.get("end") or "")

        start = start[:5] if start else "—"
        end = end[:5] if end else "—"

        return f"{start}–{end}"

    @staticmethod
    def _format_date(value):
        if not value:
            return "not set"

        try:
            parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
            return parsed.strftime("%d %b %Y")
        except (ValueError, TypeError):
            return str(value)

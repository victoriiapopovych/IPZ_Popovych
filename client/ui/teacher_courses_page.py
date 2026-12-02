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


class TeacherCoursesPage(QWidget):
    """Read-only course-offering overview for the current teacher."""

    navigate_requested = Signal(str)

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile
        self.offerings = []

        self.setObjectName("teacherCoursesPage")

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 26, 30, 30)
        root.setSpacing(18)

        # Header
        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(4)

        title = QLabel("My courses")
        title.setObjectName("teacherCoursesTitle")

        subtitle = QLabel(
            "Course offerings assigned to you for the current academic period."
        )
        subtitle.setObjectName("teacherCoursesSubtitle")

        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        self.refresh_button = QPushButton("↻  Refresh")
        self.refresh_button.setObjectName("teacherRefreshButton")
        self.refresh_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_button.clicked.connect(self.refresh)

        header.addLayout(title_area)
        header.addStretch()
        header.addWidget(self.refresh_button)

        root.addLayout(header)

        # Stats
        stats = QGridLayout()
        stats.setHorizontalSpacing(14)

        self.total_value = QLabel("0")
        self.active_value = QLabel("0")
        self.groups_value = QLabel("0")

        stats.addWidget(
            self._stat_card(
                "COURSE OFFERINGS",
                self.total_value,
                "Assigned offerings",
                accent=True,
            ),
            0,
            0,
        )
        stats.addWidget(
            self._stat_card(
                "ACTIVE",
                self.active_value,
                "Currently active",
            ),
            0,
            1,
        )
        stats.addWidget(
            self._stat_card(
                "GROUPS",
                self.groups_value,
                "Student groups",
            ),
            0,
            2,
        )

        for column in range(3):
            stats.setColumnStretch(column, 1)

        root.addLayout(stats)

        # Course cards
        self.scroll = QScrollArea()
        self.scroll.setObjectName("teacherCoursesScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.content = QWidget()
        self.content.setObjectName("teacherCoursesContent")

        self.grid = QGridLayout(self.content)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(16)
        self.grid.setVerticalSpacing(16)
        self.grid.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll.setWidget(self.content)
        root.addWidget(self.scroll, 1)

        self.error_label = QLabel()
        self.error_label.setObjectName("teacherCoursesError")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        root.addWidget(self.error_label)

    def _stat_card(self, title, value_label, description, accent=False):
        card = QFrame()
        card.setObjectName(
            "accentTeacherStatCard" if accent else "teacherStatCard"
        )
        card.setMinimumHeight(104)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(3)

        caption = QLabel(title)
        caption.setObjectName("teacherStatTitle")

        value_label.setObjectName("teacherStatValue")

        text = QLabel(description)
        text.setObjectName("teacherStatDescription")

        layout.addWidget(caption)
        layout.addStretch()
        layout.addWidget(value_label)
        layout.addWidget(text)

        return card

    def refresh(self):
        self.error_label.hide()
        self.refresh_button.setEnabled(False)

        try:
            data = self.api_client.get(
                "/course/offerings/",
                params={"page_size": 100},
            )
            self.offerings = self._results(data)
        except (ConnectionError, ValueError) as error:
            self.offerings = []
            self.error_label.setText(str(error))
            self.error_label.show()
        finally:
            self.refresh_button.setEnabled(True)

        self._render()

    def _render(self):
        self._clear_grid()

        active = [
            item
            for item in self.offerings
            if item.get("is_active", True)
        ]
        groups = {
            self._group_name(item)
            for item in self.offerings
            if self._group_name(item) != "Group not set"
        }

        self.total_value.setText(str(len(self.offerings)))
        self.active_value.setText(str(len(active)))
        self.groups_value.setText(str(len(groups)))

        if not self.offerings:
            empty = QLabel("No course offerings are assigned to this teacher yet.")
            empty.setObjectName("teacherCoursesEmpty")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.grid.addWidget(empty, 0, 0, 1, 2)
            return

        for index, offering in enumerate(self.offerings):
            self.grid.addWidget(
                self._course_card(offering),
                index // 2,
                index % 2,
            )

        self.grid.setColumnStretch(0, 1)
        self.grid.setColumnStretch(1, 1)

    def _course_card(self, offering):
        card = QFrame()
        card.setObjectName("teacherCourseCard")
        card.setMinimumHeight(220)
        card.setMaximumHeight(260)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(9)

        top = QHBoxLayout()

        code = QLabel(self._course_code(offering))
        code.setObjectName("teacherCourseCode")

        status = QLabel(
            "ACTIVE" if offering.get("is_active", True) else "INACTIVE"
        )
        status.setObjectName(
            "teacherCourseActiveBadge"
            if offering.get("is_active", True)
            else "teacherCourseInactiveBadge"
        )

        top.addWidget(code)
        top.addStretch()
        top.addWidget(status)

        layout.addLayout(top)

        title = QLabel(self._course_name(offering))
        title.setObjectName("teacherCourseTitle")
        title.setWordWrap(True)
        layout.addWidget(title)

        group = QLabel(f"Group  •  {self._group_name(offering)}")
        group.setObjectName("teacherCourseMeta")
        layout.addWidget(group)

        semester = self._text(offering, "semester", default="—")
        academic_year = self._text(
            offering,
            "academic_year",
            default="—",
        )
        period = QLabel(f"Semester {semester}  •  {academic_year}")
        period.setObjectName("teacherCourseMeta")
        layout.addWidget(period)

        layout.addStretch()

        actions = QHBoxLayout()
        actions.setSpacing(8)

        assignments_button = QPushButton("Assignments")
        assignments_button.setObjectName("teacherCourseSecondaryButton")
        assignments_button.setCursor(Qt.CursorShape.PointingHandCursor)
        assignments_button.clicked.connect(
            lambda checked=False:
            self.navigate_requested.emit("assignments")
        )

        gradebook_button = QPushButton("Gradebook")
        gradebook_button.setObjectName("teacherCoursePrimaryButton")
        gradebook_button.setCursor(Qt.CursorShape.PointingHandCursor)
        gradebook_button.clicked.connect(
            lambda checked=False:
            self.navigate_requested.emit("grades")
        )

        actions.addWidget(assignments_button)
        actions.addStretch()
        actions.addWidget(gradebook_button)

        layout.addLayout(actions)

        return card

    def set_profile(self, profile):
        self.profile = profile

    def _clear_grid(self):
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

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

    def _course_name(self, offering):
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
        )
        return nested or "Course"

    def _course_code(self, offering):
        direct = self._text(
            offering,
            "course_code",
            default="",
        )
        if direct:
            return direct

        nested = self._nested_text(
            offering,
            "course",
            "code",
        )
        return nested or "COURSE"

    def _group_name(self, offering):
        direct = self._text(
            offering,
            "group_name",
            "student_group_name",
            default="",
        )
        if direct:
            return direct

        nested = self._nested_text(
            offering,
            "group",
            "name",
        )
        return nested or "Group not set"

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class ManagerOverviewPage(QWidget):
    """Academic manager dashboard."""

    navigate_requested = Signal(str)

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.students = []
        self.courses = []
        self.offerings = []
        self.lessons = []
        self.events = []

        self.setObjectName("managerOverviewPage")

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 26, 30, 30)
        root.setSpacing(18)

        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(4)

        title = QLabel("Academic management")
        title.setObjectName("managerPageTitle")

        subtitle = QLabel(
            "Monitor students, academic offerings, schedules and university events."
        )
        subtitle.setObjectName("managerPageSubtitle")

        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        refresh = QPushButton("↻  Refresh")
        refresh.setObjectName("managerSecondaryButton")
        refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh.clicked.connect(self.refresh)

        header.addLayout(title_area)
        header.addStretch()
        header.addWidget(refresh)

        root.addLayout(header)

        stats = QGridLayout()
        stats.setHorizontalSpacing(14)
        stats.setVerticalSpacing(14)

        self.students_value = QLabel("0")
        self.courses_value = QLabel("0")
        self.offerings_value = QLabel("0")
        self.lessons_value = QLabel("0")

        stats.addWidget(
            self._stat_card(
                "STUDENTS",
                self.students_value,
                "Active student profiles",
                accent=True,
            ),
            0,
            0,
        )
        stats.addWidget(
            self._stat_card(
                "COURSES",
                self.courses_value,
                "Academic courses",
            ),
            0,
            1,
        )
        stats.addWidget(
            self._stat_card(
                "OFFERINGS",
                self.offerings_value,
                "Course offerings",
            ),
            0,
            2,
        )
        stats.addWidget(
            self._stat_card(
                "LESSONS",
                self.lessons_value,
                "Scheduled classes",
            ),
            0,
            3,
        )

        for column in range(4):
            stats.setColumnStretch(column, 1)

        root.addLayout(stats)

        panels = QGridLayout()
        panels.setHorizontalSpacing(16)
        panels.setVerticalSpacing(16)

        quick = self._quick_actions_panel()
        events = self._events_panel()

        panels.addWidget(quick, 0, 0)
        panels.addWidget(events, 0, 1)
        panels.setColumnStretch(0, 1)
        panels.setColumnStretch(1, 1)

        root.addLayout(panels, 1)

        self.error_label = QLabel()
        self.error_label.setObjectName("managerError")
        self.error_label.setWordWrap(True)
        self.error_label.hide()

        root.addWidget(self.error_label)

    def _stat_card(self, title, value_label, description, accent=False):
        card = QFrame()
        card.setObjectName(
            "managerAccentStatCard" if accent else "managerStatCard"
        )
        card.setMinimumHeight(106)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(3)

        caption = QLabel(title)
        caption.setObjectName("managerStatTitle")

        value_label.setObjectName("managerStatValue")

        desc = QLabel(description)
        desc.setObjectName("managerStatDescription")

        layout.addWidget(caption)
        layout.addStretch()
        layout.addWidget(value_label)
        layout.addWidget(desc)

        return card

    def _quick_actions_panel(self):
        panel = QFrame()
        panel.setObjectName("managerPanel")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(12)

        title = QLabel("Management shortcuts")
        title.setObjectName("managerSectionTitle")
        layout.addWidget(title)

        actions = [
            (
                "Students",
                "Assign student numbers and academic groups.",
                "students",
            ),
            (
                "Academic structure",
                "Manage faculties, departments and student groups.",
                "academic_structure",
            ),
            (
                "Courses & offerings",
                "Manage courses and teaching assignments.",
                "courses",
            ),
            (
                "Schedule",
                "Create and edit lessons for student groups.",
                "schedule",
            ),
            (
                "Events",
                "Publish and manage university events.",
                "events",
            ),
        ]

        for label, description, key in actions:
            row = QFrame()
            row.setObjectName("managerActionRow")

            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(14, 12, 14, 12)
            row_layout.setSpacing(12)

            text_layout = QVBoxLayout()
            text_layout.setSpacing(2)

            name = QLabel(label)
            name.setObjectName("managerActionTitle")

            text = QLabel(description)
            text.setObjectName("managerActionText")
            text.setWordWrap(True)

            text_layout.addWidget(name)
            text_layout.addWidget(text)

            button = QPushButton("Open")
            button.setObjectName("managerGhostButton")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda checked=False, page_key=key:
                self.navigate_requested.emit(page_key)
            )

            row_layout.addLayout(text_layout, 1)
            row_layout.addWidget(button)

            layout.addWidget(row)

        layout.addStretch()
        return panel

    def _events_panel(self):
        panel = QFrame()
        panel.setObjectName("managerPanel")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(12)

        top = QHBoxLayout()

        title = QLabel("Upcoming events")
        title.setObjectName("managerSectionTitle")

        open_button = QPushButton("Manage events")
        open_button.setObjectName("managerGhostButton")
        open_button.setCursor(Qt.CursorShape.PointingHandCursor)
        open_button.clicked.connect(
            lambda:
            self.navigate_requested.emit("events")
        )

        top.addWidget(title)
        top.addStretch()
        top.addWidget(open_button)

        layout.addLayout(top)

        self.events_container = QVBoxLayout()
        self.events_container.setSpacing(8)
        layout.addLayout(self.events_container)
        layout.addStretch()

        return panel

    def refresh(self):
        self.error_label.hide()

        errors = []

        self.students = self._load(
            "/user/students/",
            errors,
        )
        self.courses = self._load(
            "/course/courses/",
            errors,
        )
        self.offerings = self._load(
            "/course/offerings/",
            errors,
        )
        self.lessons = self._load(
            "/schedule/lessons/",
            errors,
        )
        self.events = self._load(
            "/events/events/",
            errors,
        )

        self.students_value.setText(str(len(self.students)))
        self.courses_value.setText(str(len(self.courses)))
        self.offerings_value.setText(str(len(self.offerings)))
        self.lessons_value.setText(str(len(self.lessons)))

        self._render_events()

        if errors:
            self.error_label.setText(" • ".join(errors))
            self.error_label.show()

    def _load(self, endpoint, errors):
        try:
            data = self.api_client.get(
                endpoint,
                params={"page_size": 100},
            )
            return self._results(data)
        except (ConnectionError, ValueError) as error:
            errors.append(str(error))
            return []

    def _render_events(self):
        while self.events_container.count():
            item = self.events_container.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        now = datetime.now().astimezone()

        upcoming = []
        for event in self.events:
            starts = self._parse_datetime(
                event.get("starts_at")
            )
            if starts is None or starts >= now:
                upcoming.append((starts, event))

        upcoming.sort(
            key=lambda item: (
                item[0] is None,
                item[0] or now,
            )
        )

        if not upcoming:
            empty = QLabel("No upcoming events.")
            empty.setObjectName("managerEmptyText")
            self.events_container.addWidget(empty)
            return

        for _, event in upcoming[:4]:
            row = QFrame()
            row.setObjectName(
                "managerImportantEventRow"
                if event.get("important", False)
                else "managerEventRow"
            )

            layout = QVBoxLayout(row)
            layout.setContentsMargins(14, 11, 14, 11)
            layout.setSpacing(3)

            title = QLabel(
                str(event.get("title") or "University event")
            )
            title.setObjectName("managerActionTitle")
            title.setWordWrap(True)

            meta = QLabel(
                self._format_datetime(event.get("starts_at"))
            )
            meta.setObjectName("managerActionText")

            layout.addWidget(title)
            layout.addWidget(meta)

            self.events_container.addWidget(row)

    def set_profile(self, profile):
        self.profile = profile

    @staticmethod
    def _results(data):
        if isinstance(data, dict):
            return data.get("results", [])
        if isinstance(data, list):
            return data
        return []

    @staticmethod
    def _parse_datetime(value):
        if not value:
            return None
        try:
            return datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            ).astimezone()
        except (TypeError, ValueError):
            return None

    def _format_datetime(self, value):
        parsed = self._parse_datetime(value)
        if parsed is None:
            return "Date not specified"
        return parsed.strftime("%d %b %Y • %H:%M")

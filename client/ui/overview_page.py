from datetime import datetime, timezone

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


class OverviewPage(QWidget):
    open_page_requested = Signal(int)

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.lessons = []
        self.grades = []
        self.events = []
        self.notifications = []

        self.setObjectName("overviewPage")

        self._build_ui()
        self.refresh()

    # =====================================================
    # UI
    # =====================================================

    def _build_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        self.scroll = QScrollArea()
        self.scroll.setObjectName(
            "overviewScroll"
        )
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        content = QWidget()
        content.setObjectName(
            "overviewContent"
        )

        content_layout = QVBoxLayout(
            content
        )

        content_layout.setContentsMargins(
            28,
            24,
            28,
            32,
        )

        content_layout.setSpacing(18)

        # Welcome block
        content_layout.addWidget(
            self._create_welcome_card()
        )

        # Statistics
        content_layout.addLayout(
            self._create_metrics()
        )

        # Main dashboard grid
        dashboard_grid = QGridLayout()

        dashboard_grid.setHorizontalSpacing(
            18
        )

        dashboard_grid.setVerticalSpacing(
            18
        )

        schedule_card = (
            self._create_dashboard_card(
                "Upcoming lessons",
                "Open schedule",
                2,
            )
        )

        grades_card = (
            self._create_dashboard_card(
                "Recent grades",
                "Open grades",
                3,
            )
        )

        events_card = (
            self._create_dashboard_card(
                "Upcoming events",
                "Open events",
                4,
            )
        )

        notifications_card = (
            self._create_dashboard_card(
                "Notifications",
                "View all",
                5,
            )
        )

        self.schedule_items = (
            schedule_card.property(
                "items_layout"
            )
        )

        self.grades_items = (
            grades_card.property(
                "items_layout"
            )
        )

        self.events_items = (
            events_card.property(
                "items_layout"
            )
        )

        self.notifications_items = (
            notifications_card.property(
                "items_layout"
            )
        )

        dashboard_grid.addWidget(
            schedule_card,
            0,
            0,
        )

        dashboard_grid.addWidget(
            grades_card,
            0,
            1,
        )

        dashboard_grid.addWidget(
            events_card,
            1,
            0,
        )

        dashboard_grid.addWidget(
            notifications_card,
            1,
            1,
        )

        dashboard_grid.setColumnStretch(
            0,
            1,
        )

        dashboard_grid.setColumnStretch(
            1,
            1,
        )

        content_layout.addLayout(
            dashboard_grid
        )

        content_layout.addStretch()

        self.scroll.setWidget(
            content
        )

        root_layout.addWidget(
            self.scroll
        )

    # =====================================================
    # WELCOME
    # =====================================================

    def _create_welcome_card(self):
        card = QFrame()
        card.setObjectName(
            "welcomeCard"
        )
        card.setFixedHeight(145)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(
            24,
            20,
            24,
            20,
        )
        layout.setSpacing(18)

        self.avatar_label = QLabel(
            self._get_initials()
        )
        self.avatar_label.setObjectName(
            "overviewAvatar"
        )
        self.avatar_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.avatar_label.setFixedSize(
            70,
            70,
        )

        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)

        self.name_label = QLabel(
            self._get_full_name()
        )
        self.name_label.setObjectName(
            "welcomeTitle"
        )

        self.details_label = QLabel(
            self._get_academic_details()
        )
        self.details_label.setObjectName(
            "welcomeDetails"
        )

        self.email_label = QLabel(
            self.profile.get(
                "email",
                "",
            )
        )
        self.email_label.setObjectName(
            "welcomeEmail"
        )

        info_layout.addStretch()
        info_layout.addWidget(
            self.name_label
        )
        info_layout.addWidget(
            self.details_label
        )
        info_layout.addWidget(
            self.email_label
        )
        info_layout.addStretch()

        profile_button = QPushButton(
            "View profile"
        )
        profile_button.setObjectName(
            "outlineActionButton"
        )
        profile_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        profile_button.clicked.connect(
            lambda:
            self.open_page_requested.emit(1)
        )

        layout.addWidget(
            self.avatar_label
        )

        layout.addLayout(
            info_layout,
            1,
        )

        layout.addWidget(
            profile_button
        )

        return card

    # =====================================================
    # METRICS
    # =====================================================

    def _create_metrics(self):
        layout = QGridLayout()

        layout.setHorizontalSpacing(
            14
        )

        self.lessons_value = QLabel("—")
        self.average_value = QLabel("—")
        self.events_value = QLabel("—")
        self.notifications_value = QLabel(
            "—"
        )

        layout.addWidget(
            self._metric_card(
                "LESSONS",
                self.lessons_value,
                "Available schedule",
            ),
            0,
            0,
        )

        layout.addWidget(
            self._metric_card(
                "PERFORMANCE",
                self.average_value,
                "Average result",
            ),
            0,
            1,
        )

        layout.addWidget(
            self._metric_card(
                "EVENTS",
                self.events_value,
                "Upcoming",
            ),
            0,
            2,
        )

        layout.addWidget(
            self._metric_card(
                "UNREAD",
                self.notifications_value,
                "Notifications",
                accent=True,
            ),
            0,
            3,
        )

        for column in range(4):
            layout.setColumnStretch(
                column,
                1,
            )

        return layout

    def _metric_card(
        self,
        title,
        value_label,
        description,
        accent=False,
    ):
        card = QFrame()

        card.setObjectName(
            "accentMetricCard"
            if accent
            else "metricCard"
        )

        card.setMinimumHeight(115)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(
            18,
            15,
            18,
            15,
        )

        title_label = QLabel(title)
        title_label.setObjectName(
            "metricTitle"
        )

        value_label.setObjectName(
            "metricValue"
        )

        description_label = QLabel(
            description
        )
        description_label.setObjectName(
            "metricDescription"
        )

        layout.addWidget(
            title_label
        )

        layout.addStretch()

        layout.addWidget(
            value_label
        )

        layout.addWidget(
            description_label
        )

        return card

    # =====================================================
    # DASHBOARD CARDS
    # =====================================================

    def _create_dashboard_card(
        self,
        title,
        button_text,
        page_index,
    ):
        card = QFrame()
        card.setObjectName(
            "dashboardSection"
        )
        card.setMinimumHeight(285)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(
            18,
            16,
            18,
            16,
        )
        layout.setSpacing(9)

        header = QHBoxLayout()

        title_label = QLabel(title)
        title_label.setObjectName(
            "dashboardSectionTitle"
        )

        button = QPushButton(
            button_text
        )
        button.setObjectName(
            "sectionActionButton"
        )
        button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        button.clicked.connect(
            lambda:
            self.open_page_requested.emit(
                page_index
            )
        )

        header.addWidget(
            title_label
        )
        header.addStretch()
        header.addWidget(
            button
        )

        separator = QFrame()
        separator.setObjectName(
            "dashboardSeparator"
        )
        separator.setFixedHeight(1)

        items_container = QWidget()

        items_layout = QVBoxLayout(
            items_container
        )
        items_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )
        items_layout.setSpacing(7)

        layout.addLayout(header)
        layout.addWidget(separator)
        layout.addWidget(
            items_container,
            1,
        )

        card.setProperty(
            "items_layout",
            items_layout,
        )

        return card

    # =====================================================
    # API
    # =====================================================

    def refresh(self):
        self.lessons = self._load_results(
            "/schedule/lessons/"
        )

        self.grades = self._load_results(
            "/grades/grades/"
        )

        self.events = self._load_results(
            "/events/events/"
        )

        self.notifications = (
            self._load_results(
                "/notifications/notifications/"
            )
        )

        self._update_metrics()

        self._render_lessons()
        self._render_grades()
        self._render_events()
        self._render_notifications()

    def _load_results(
        self,
        endpoint,
    ):
        try:
            data = self.api_client.get(
                endpoint,
                params={
                    "page_size": 100,
                },
            )

            if isinstance(
                data,
                dict,
            ):
                return data.get(
                    "results",
                    [],
                )

            if isinstance(
                data,
                list,
            ):
                return data

        except (
            ConnectionError,
            ValueError,
        ):
            return []

        return []

    # =====================================================
    # METRIC DATA
    # =====================================================

    def _update_metrics(self):
        self.lessons_value.setText(
            str(len(self.lessons))
        )

        self.average_value.setText(
            self._calculate_average()
        )

        future_events = (
            self._future_events()
        )

        self.events_value.setText(
            str(len(future_events))
        )

        unread = sum(
            1
            for notification
            in self.notifications
            if not notification.get(
                "is_read",
                False,
            )
        )

        self.notifications_value.setText(
            str(unread)
        )

    def _calculate_average(self):
        values = []

        for grade in self.grades:
            score = grade.get(
                "score"
            )

            max_score = grade.get(
                "max_score"
            )

            if (
                score is None
                or not max_score
            ):
                continue

            values.append(
                score
                / max_score
                * 100
            )

        if not values:
            return "—"

        average = (
            sum(values)
            / len(values)
        )

        return f"{average:.0f}%"

    # =====================================================
    # LESSONS
    # =====================================================

    def _render_lessons(self):
        self._clear_layout(
            self.schedule_items
        )

        lessons = sorted(
            self.lessons,
            key=lambda lesson: (
                lesson.get(
                    "weekday",
                    99,
                ),
                lesson.get(
                    "start_time",
                    "",
                ),
            ),
        )

        if not lessons:
            self.schedule_items.addWidget(
                self._empty_label(
                    "No lessons available."
                )
            )
            return

        for lesson in lessons[:4]:
            course = lesson.get(
                "course_name",
                "Course",
            )

            day = lesson.get(
                "weekday_name",
                "",
            )

            time = lesson.get(
                "start_time",
                "",
            )

            if time:
                time = time[:5]

            room = lesson.get(
                "room",
                "—",
            )

            lesson_type = lesson.get(
                "lesson_type_name",
                "",
            )

            self.schedule_items.addWidget(
                self._list_item(
                    course,
                    (
                        f"{day} • "
                        f"{time} • "
                        f"{room}"
                    ),
                    lesson_type,
                )
            )

        self.schedule_items.addStretch()

    # =====================================================
    # GRADES
    # =====================================================

    def _render_grades(self):
        self._clear_layout(
            self.grades_items
        )

        if not self.grades:
            self.grades_items.addWidget(
                self._empty_label(
                    "No grades available."
                )
            )
            return

        for grade in self.grades[:4]:
            title = grade.get(
                "assignment_title",
                "Assignment",
            )

            course = grade.get(
                "course_name",
                "",
            )

            score = grade.get(
                "score",
                "—",
            )

            max_score = grade.get(
                "max_score",
                "—",
            )

            self.grades_items.addWidget(
                self._list_item(
                    title,
                    course,
                    f"{score}/{max_score}",
                )
            )

        self.grades_items.addStretch()

    # =====================================================
    # EVENTS
    # =====================================================

    def _render_events(self):
        self._clear_layout(
            self.events_items
        )

        events = self._future_events()

        if not events:
            self.events_items.addWidget(
                self._empty_label(
                    "No upcoming events."
                )
            )
            return

        for event in events[:4]:
            title = event.get(
                "title",
                "Event",
            )

            location = (
                event.get(
                    "location"
                )
                or "No location"
            )

            date = self._format_datetime(
                event.get(
                    "starts_at"
                )
            )

            category = (
                event.get(
                    "category",
                    "event",
                )
                .replace(
                    "_",
                    " ",
                )
                .title()
            )

            self.events_items.addWidget(
                self._list_item(
                    title,
                    (
                        f"{date} • "
                        f"{location}"
                    ),
                    category,
                )
            )

        self.events_items.addStretch()

    def _future_events(self):
        now = datetime.now(
            timezone.utc
        )

        result = []

        for event in self.events:
            value = event.get(
                "starts_at"
            )

            parsed = (
                self._parse_datetime(
                    value
                )
            )

            if parsed is None:
                continue

            if parsed >= now:
                result.append(
                    event
                )

        result.sort(
            key=lambda item:
            item.get(
                "starts_at",
                "",
            )
        )

        return result

    # =====================================================
    # NOTIFICATIONS
    # =====================================================

    def _render_notifications(self):
        self._clear_layout(
            self.notifications_items
        )

        if not self.notifications:
            self.notifications_items.addWidget(
                self._empty_label(
                    "No notifications."
                )
            )
            return

        for notification in (
            self.notifications[:4]
        ):
            title = notification.get(
                "title",
                "Notification",
            )

            message = notification.get(
                "message",
                "",
            )

            if len(message) > 65:
                message = (
                    message[:62]
                    + "..."
                )

            is_read = (
                notification.get(
                    "is_read",
                    False,
                )
            )

            self.notifications_items.addWidget(
                self._list_item(
                    title,
                    message,
                    (
                        "Read"
                        if is_read
                        else "New"
                    ),
                    highlight=not is_read,
                )
            )

        self.notifications_items.addStretch()

    # =====================================================
    # ITEM
    # =====================================================

    def _list_item(
        self,
        title,
        description,
        badge,
        highlight=False,
    ):
        frame = QFrame()

        frame.setObjectName(
            "highlightListItem"
            if highlight
            else "dashboardListItem"
        )

        frame.setMinimumHeight(54)

        layout = QHBoxLayout(frame)

        layout.setContentsMargins(
            11,
            8,
            11,
            8,
        )

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        title_label = QLabel(
            str(title)
        )

        title_label.setObjectName(
            "listItemTitle"
        )

        description_label = QLabel(
            str(description)
        )

        description_label.setObjectName(
            "listItemDescription"
        )

        text_layout.addWidget(
            title_label
        )

        text_layout.addWidget(
            description_label
        )

        badge_label = QLabel(
            str(badge)
        )

        badge_label.setObjectName(
            "listItemBadge"
        )

        badge_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addLayout(
            text_layout,
            1,
        )

        layout.addWidget(
            badge_label
        )

        return frame

    @staticmethod
    def _empty_label(text):
        label = QLabel(text)

        label.setObjectName(
            "emptyDashboardText"
        )

        label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        label.setMinimumHeight(
            130
        )

        return label

    @staticmethod
    def _clear_layout(layout):
        while layout.count():
            item = layout.takeAt(0)

            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

    # =====================================================
    # PROFILE
    # =====================================================

    def set_profile(
        self,
        profile,
    ):
        self.profile = profile

        self.avatar_label.setText(
            self._get_initials()
        )

        self.name_label.setText(
            self._get_full_name()
        )

        self.details_label.setText(
            self._get_academic_details()
        )

        self.email_label.setText(
            self.profile.get(
                "email",
                "",
            )
        )

    # =====================================================
    # HELPERS
    # =====================================================

    def _get_full_name(self):
        first_name = (
            self.profile.get(
                "first_name",
                "",
            )
        )

        last_name = (
            self.profile.get(
                "last_name",
                "",
            )
        )

        name = (
            f"{first_name} {last_name}"
        ).strip()

        return (
            name
            or "StudentHub User"
        )

    def _get_initials(self):
        first_name = (
            self.profile.get(
                "first_name",
                "",
            )
        )

        last_name = (
            self.profile.get(
                "last_name",
                "",
            )
        )

        initials = (
            f"{first_name[:1]}"
            f"{last_name[:1]}"
        ).upper()

        return initials or "SH"

    def _get_academic_details(self):
        role = self.profile.get(
            "role",
            "",
        )

        readable_role = (
            role
            .replace("_", " ")
            .title()
        )

        if role == "student":
            student = (
                self.profile.get(
                    "student_profile"
                )
                or {}
            )

            group = student.get(
                "group_name",
                "No group",
            )

            number = student.get(
                "student_number",
                "—",
            )

            return (
                f"{readable_role}"
                f" • {group}"
                f" • {number}"
            )

        if role == "teacher":
            teacher = (
                self.profile.get(
                    "teacher_profile"
                )
                or {}
            )

            department = (
                teacher.get(
                    "department_name",
                    "No department",
                )
            )

            return (
                f"{readable_role}"
                f" • {department}"
            )

        return readable_role

    @staticmethod
    def _parse_datetime(value):
        if not value:
            return None

        try:
            value = value.replace(
                "Z",
                "+00:00",
            )

            result = (
                datetime.fromisoformat(
                    value
                )
            )

            if result.tzinfo is None:
                result = (
                    result.replace(
                        tzinfo=timezone.utc
                    )
                )

            return result.astimezone(
                timezone.utc
            )

        except ValueError:
            return None

    def _format_datetime(
        self,
        value,
    ):
        result = self._parse_datetime(
            value
        )

        if result is None:
            return "Unknown date"

        return (
            result
            .astimezone()
            .strftime(
                "%d %b, %H:%M"
            )
        )
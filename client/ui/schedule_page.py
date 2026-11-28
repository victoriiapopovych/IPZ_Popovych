from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
    QHeaderView,
    QAbstractItemView,
)

from models.schedule_model import (
    ScheduleTableModel,
)


class SchedulePage(QWidget):
    WEEKDAYS = [
        ("All", None),
        ("Monday", 1),
        ("Tuesday", 2),
        ("Wednesday", 3),
        ("Thursday", 4),
        ("Friday", 5),
        ("Saturday", 6),
    ]

    def __init__(
        self,
        api_client,
        profile,
    ):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.lessons = []
        self.selected_weekday = None

        self.model = (
            ScheduleTableModel()
        )

        self.setObjectName(
            "schedulePage"
        )

        self._build_ui()
        self.refresh()

    # =====================================================
    # UI
    # =====================================================

    def _build_ui(self):
        root = QVBoxLayout(self)

        root.setContentsMargins(
            30,
            26,
            30,
            30,
        )

        root.setSpacing(18)

        # Header
        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(4)

        title = QLabel(
            "Weekly schedule"
        )

        title.setObjectName(
            "scheduleTitle"
        )

        subtitle = QLabel(
            self._get_subtitle()
        )

        subtitle.setObjectName(
            "scheduleSubtitle"
        )

        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        refresh_button = QPushButton(
            "↻ Refresh"
        )

        refresh_button.setObjectName(
            "scheduleRefreshButton"
        )

        refresh_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        refresh_button.clicked.connect(
            self.refresh
        )

        header.addLayout(
            title_area
        )

        header.addStretch()

        header.addWidget(
            refresh_button
        )

        root.addLayout(header)

        # Statistics
        statistics = QHBoxLayout()

        statistics.setSpacing(14)

        self.lessons_value = QLabel("0")
        self.days_value = QLabel("0")
        self.courses_value = QLabel("0")

        statistics.addWidget(
            self._create_stat_card(
                "LESSONS",
                self.lessons_value,
                "Active classes",
            )
        )

        statistics.addWidget(
            self._create_stat_card(
                "STUDY DAYS",
                self.days_value,
                "Days with classes",
            )
        )

        statistics.addWidget(
            self._create_stat_card(
                "COURSES",
                self.courses_value,
                "Different subjects",
            )
        )

        root.addLayout(
            statistics
        )

        # Day filters
        filters_card = QFrame()

        filters_card.setObjectName(
            "scheduleFiltersCard"
        )

        filters_layout = QHBoxLayout(
            filters_card
        )

        filters_layout.setContentsMargins(
            14,
            12,
            14,
            12,
        )

        filters_layout.setSpacing(8)

        filter_title = QLabel(
            "Day:"
        )

        filter_title.setObjectName(
            "scheduleFilterLabel"
        )

        filters_layout.addWidget(
            filter_title
        )

        self.day_button_group = (
            QButtonGroup(self)
        )

        self.day_button_group.setExclusive(
            True
        )

        for index, (
            title,
            weekday,
        ) in enumerate(self.WEEKDAYS):
            button = QPushButton(
                title
            )

            button.setObjectName(
                "dayFilterButton"
            )

            button.setCheckable(True)

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            if index == 0:
                button.setChecked(True)

            button.clicked.connect(
                lambda checked=False,
                value=weekday:
                self._filter_by_day(value)
            )

            self.day_button_group.addButton(
                button
            )

            filters_layout.addWidget(
                button
            )

        filters_layout.addStretch()

        root.addWidget(
            filters_card
        )

        # Table card
        table_card = QFrame()

        table_card.setObjectName(
            "scheduleTableCard"
        )

        table_layout = QVBoxLayout(
            table_card
        )

        table_layout.setContentsMargins(
            18,
            16,
            18,
            18,
        )

        table_layout.setSpacing(12)

        table_header = QHBoxLayout()

        table_title = QLabel(
            "Classes"
        )

        table_title.setObjectName(
            "scheduleSectionTitle"
        )

        self.result_label = QLabel(
            "0 lessons"
        )

        self.result_label.setObjectName(
            "scheduleResultLabel"
        )

        table_header.addWidget(
            table_title
        )

        table_header.addStretch()

        table_header.addWidget(
            self.result_label
        )

        table_layout.addLayout(
            table_header
        )

        self.error_label = QLabel()

        self.error_label.setObjectName(
            "scheduleErrorLabel"
        )

        self.error_label.setWordWrap(
            True
        )

        self.error_label.hide()

        table_layout.addWidget(
            self.error_label
        )

        self.table = QTableView()

        self.table.setObjectName(
            "scheduleTable"
        )

        self.table.setModel(
            self.model
        )

        self.table.setSelectionBehavior(
            QAbstractItemView
            .SelectionBehavior
            .SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView
            .SelectionMode
            .SingleSelection
        )

        self.table.setEditTriggers(
            QAbstractItemView
            .EditTrigger
            .NoEditTriggers
        )

        self.table.setAlternatingRowColors(
            True
        )

        self.table.setShowGrid(
            False
        )

        self.table.verticalHeader().setVisible(
            False
        )

        self.table.verticalHeader().setDefaultSectionSize(
            54
        )

        header_view = (
            self.table.horizontalHeader()
        )

        header_view.setSectionResizeMode(
            QHeaderView
            .ResizeMode
            .Stretch
        )

        header_view.setMinimumSectionSize(
            80
        )

        self.table.setMinimumHeight(
            330
        )

        table_layout.addWidget(
            self.table,
            1,
        )

        root.addWidget(
            table_card,
            1,
        )

    # =====================================================
    # STAT CARD
    # =====================================================

    def _create_stat_card(
        self,
        title,
        value_label,
        description,
    ):
        card = QFrame()

        card.setObjectName(
            "scheduleStatCard"
        )

        card.setMinimumHeight(
            100
        )

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            18,
            14,
            18,
            14,
        )

        title_label = QLabel(
            title
        )

        title_label.setObjectName(
            "scheduleStatTitle"
        )

        value_label.setObjectName(
            "scheduleStatValue"
        )

        description_label = QLabel(
            description
        )

        description_label.setObjectName(
            "scheduleStatDescription"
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
    # API
    # =====================================================

    def refresh(self):
        self.error_label.hide()

        try:
            data = self.api_client.get(
                "/schedule/lessons/",
                params={
                    "page_size": 100,
                },
            )

            if isinstance(
                data,
                dict,
            ):
                self.lessons = data.get(
                    "results",
                    [],
                )

            elif isinstance(
                data,
                list,
            ):
                self.lessons = data

            else:
                self.lessons = []

            self.lessons.sort(
                key=lambda lesson: (
                    lesson.get(
                        "weekday",
                        99,
                    ),
                    lesson.get(
                        "start_time",
                        "",
                    ),
                )
            )

            self._update_statistics()
            self._apply_filter()

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self.lessons = []

            self.model.set_lessons([])

            self.error_label.setText(
                str(error)
            )

            self.error_label.show()

            self._update_statistics()

    # =====================================================
    # FILTER
    # =====================================================

    def _filter_by_day(
        self,
        weekday,
    ):
        self.selected_weekday = weekday

        self._apply_filter()

    def _apply_filter(self):
        if self.selected_weekday is None:
            filtered = self.lessons

        else:
            filtered = [
                lesson
                for lesson in self.lessons
                if lesson.get(
                    "weekday"
                )
                == self.selected_weekday
            ]

        self.model.set_lessons(
            filtered
        )

        count = len(filtered)

        if count == 1:
            text = "1 lesson"
        else:
            text = f"{count} lessons"

        self.result_label.setText(
            text
        )

    # =====================================================
    # STATISTICS
    # =====================================================

    def _update_statistics(self):
        self.lessons_value.setText(
            str(len(self.lessons))
        )

        weekdays = {
            lesson.get(
                "weekday"
            )
            for lesson in self.lessons
            if lesson.get(
                "weekday"
            )
        }

        self.days_value.setText(
            str(len(weekdays))
        )

        courses = {
            lesson.get(
                "course_name"
            )
            for lesson in self.lessons
            if lesson.get(
                "course_name"
            )
        }

        self.courses_value.setText(
            str(len(courses))
        )

    # =====================================================
    # HELPERS
    # =====================================================

    def _get_subtitle(self):
        role = self.profile.get(
            "role"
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
                "your group",
            )

            return (
                f"Schedule for {group}"
            )

        if role == "teacher":
            return (
                "Your teaching schedule"
            )

        return (
            "University lesson schedule"
        )
from PySide6.QtCore import QTime, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class ManagerSchedulePage(QWidget):
    """CRUD schedule editor for academic managers."""

    WEEKDAYS = [
        (1, "Monday"),
        (2, "Tuesday"),
        (3, "Wednesday"),
        (4, "Thursday"),
        (5, "Friday"),
        (6, "Saturday"),
    ]

    LESSON_TYPES = [
        ("lecture", "Lecture"),
        ("practice", "Practice"),
        ("lab", "Laboratory"),
    ]

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.lessons = []
        self.offerings = []
        self.selected_lesson = None

        self.setObjectName("managerSchedulePage")

        self._build_ui()
        self.refresh()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 26, 30, 30)
        root.setSpacing(18)

        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(4)

        title = QLabel("Schedule management")
        title.setObjectName("managerPageTitle")

        subtitle = QLabel(
            "Create, edit and remove lessons for active course offerings."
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

        content = QHBoxLayout()
        content.setSpacing(16)

        panel = QFrame()
        panel.setObjectName("managerPanel")

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(18, 16, 18, 18)
        panel_layout.setSpacing(12)

        top = QHBoxLayout()

        title = QLabel("Lessons")
        title.setObjectName("managerSectionTitle")

        self.count_label = QLabel("0 lessons")
        self.count_label.setObjectName("managerCount")

        top.addWidget(title)
        top.addStretch()
        top.addWidget(self.count_label)

        panel_layout.addLayout(top)

        self.table = QTableWidget(0, 7)
        self.table.setObjectName("managerTable")
        self.table.setHorizontalHeaderLabels(
            [
                "Day",
                "Time",
                "Course",
                "Group",
                "Type",
                "Room",
                "Status",
            ]
        )
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.table.verticalHeader().setVisible(False)
        self.table.itemSelectionChanged.connect(
            self._lesson_selected
        )

        table_header = self.table.horizontalHeader()
        for column in (0, 1, 3, 4, 5, 6):
            table_header.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.ResizeToContents,
            )
        table_header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.Stretch,
        )

        panel_layout.addWidget(self.table)

        content.addWidget(panel, 7)

        scroll = QScrollArea()
        scroll.setObjectName("managerEditorScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        scroll.setWidget(self._build_form())

        content.addWidget(scroll, 4)

        root.addLayout(content, 1)

        self.error_label = QLabel()
        self.error_label.setObjectName("managerError")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        root.addWidget(self.error_label)

    def _build_form(self):
        panel = QFrame()
        panel.setObjectName("managerEditorPanel")
        panel.setMinimumWidth(330)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(11)

        self.mode_label = QLabel("NEW LESSON")
        self.mode_label.setObjectName("managerEditorMode")

        title = QLabel("Lesson editor")
        title.setObjectName("managerEditorTitle")

        subtitle = QLabel(
            "Choose an offering, day, time and room."
        )
        subtitle.setObjectName("managerEditorText")
        subtitle.setWordWrap(True)

        layout.addWidget(self.mode_label)
        layout.addWidget(title)
        layout.addWidget(subtitle)

        separator = QFrame()
        separator.setObjectName("managerSeparator")
        separator.setFixedHeight(1)
        layout.addWidget(separator)

        layout.addWidget(self._field_label("Course offering"))
        self.offering_combo = QComboBox()
        self.offering_combo.setObjectName("managerCombo")
        layout.addWidget(self.offering_combo)

        layout.addWidget(self._field_label("Day"))
        self.weekday_combo = QComboBox()
        self.weekday_combo.setObjectName("managerCombo")
        for value, label in self.WEEKDAYS:
            self.weekday_combo.addItem(label, value)
        layout.addWidget(self.weekday_combo)

        layout.addWidget(self._field_label("Start time"))

        self.start_time = QLineEdit()
        self.start_time.setObjectName("managerLineEdit")
        self.start_time.setInputMask("00:00;_")
        self.start_time.setText("09:00")

        layout.addWidget(self.start_time)

        layout.addWidget(self._field_label("End time"))

        self.end_time = QLineEdit()
        self.end_time.setObjectName("managerLineEdit")
        self.end_time.setInputMask("00:00;_")
        self.end_time.setText("10:20")

        layout.addWidget(self.end_time)

        layout.addWidget(self._field_label("Room"))
        self.room_input = QLineEdit()
        self.room_input.setObjectName("managerLineEdit")
        self.room_input.setPlaceholderText("e.g. 301 or Lab 2")
        layout.addWidget(self.room_input)

        layout.addWidget(self._field_label("Lesson type"))
        self.type_combo = QComboBox()
        self.type_combo.setObjectName("managerCombo")
        for value, label in self.LESSON_TYPES:
            self.type_combo.addItem(label, value)
        layout.addWidget(self.type_combo)

        self.active_check = QCheckBox("Active lesson")
        self.active_check.setObjectName("managerCheck")
        self.active_check.setChecked(True)
        layout.addWidget(self.active_check)

        self.form_error = QLabel()
        self.form_error.setObjectName("managerFormError")
        self.form_error.setWordWrap(True)
        self.form_error.hide()
        layout.addWidget(self.form_error)

        actions = QHBoxLayout()

        clear = QPushButton("Clear")
        clear.setObjectName("managerSecondaryButton")
        clear.clicked.connect(self._clear_form)

        self.delete_button = QPushButton("Delete")
        self.delete_button.setObjectName("managerDangerButton")
        self.delete_button.clicked.connect(self._delete_lesson)
        self.delete_button.hide()

        self.save_button = QPushButton("Create lesson")
        self.save_button.setObjectName("managerPrimaryButton")
        self.save_button.clicked.connect(self._save_lesson)

        actions.addWidget(clear)
        actions.addWidget(self.delete_button)
        actions.addStretch()
        actions.addWidget(self.save_button)

        layout.addLayout(actions)
        layout.addStretch()

        return panel

    def refresh(self):
        self.error_label.hide()
        errors = []

        self.offerings = self._load(
            "/course/offerings/",
            errors,
        )
        self.lessons = self._load(
            "/schedule/lessons/",
            errors,
        )

        self._populate_offerings()
        self._render_table()

        if errors:
            self.error_label.setText(" • ".join(errors))
            self.error_label.show()

    def _load(self, endpoint, errors):
        try:
            data = self.api_client.get(
                endpoint,
                params={"page_size": 200},
            )
            return self._results(data)
        except (ConnectionError, ValueError) as error:
            errors.append(str(error))
            return []

    def _populate_offerings(self):
        current = self.offering_combo.currentData()

        self.offering_combo.blockSignals(True)
        self.offering_combo.clear()

        for offering in self.offerings:
            offering_id = offering.get("id")
            if offering_id is None:
                continue

            self.offering_combo.addItem(
                self._offering_label(offering),
                offering_id,
            )

        index = self.offering_combo.findData(current)
        if index >= 0:
            self.offering_combo.setCurrentIndex(index)

        self.offering_combo.blockSignals(False)

    def _render_table(self):
        self.table.setRowCount(len(self.lessons))

        for row, lesson in enumerate(self.lessons):
            values = [
                self._weekday_label(lesson),
                self._time_label(lesson),
                self._course_name(lesson),
                self._group_name(lesson),
                self._lesson_type_label(lesson),
                lesson.get("room") or "—",
                "Active" if lesson.get("is_active", True) else "Inactive",
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setData(
                    Qt.ItemDataRole.UserRole,
                    lesson.get("id"),
                )

                if column != 2:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self.table.setItem(
                    row,
                    column,
                    item,
                )

        self.count_label.setText(
            f"{len(self.lessons)} lessons"
        )

    def _lesson_selected(self):
        row = self.table.currentRow()
        if row < 0:
            return

        item = self.table.item(row, 0)
        if item is None:
            return

        lesson_id = item.data(
            Qt.ItemDataRole.UserRole
        )

        lesson = next(
            (
                item
                for item in self.lessons
                if item.get("id") == lesson_id
            ),
            None,
        )

        if lesson is None:
            return

        self.selected_lesson = lesson
        self.mode_label.setText("EDIT LESSON")
        self.save_button.setText("Save changes")
        self.delete_button.show()

        offering_id = self._fk_id(
            lesson.get("course_offering")
        ) or lesson.get("course_offering_id")

        self._set_combo(
            self.offering_combo,
            offering_id,
        )
        self._set_combo(
            self.weekday_combo,
            lesson.get("weekday"),
        )

        self.start_time.setText(
            str(
                lesson.get(
                    "start_time",
                    "09:00",
                )
            )[:5]
        )

        self.end_time.setText(
            str(
                lesson.get(
                    "end_time",
                    "10:20",
                )
            )[:5]
        )

        self.room_input.setText(
            str(lesson.get("room") or "")
        )
        self._set_combo(
            self.type_combo,
            lesson.get("lesson_type"),
        )
        self.active_check.setChecked(
            bool(lesson.get("is_active", True))
        )

    def _save_lesson(self):
        self.form_error.hide()

        offering = self.offering_combo.currentData()
        room = self.room_input.text().strip()

        if offering is None or not room:
            self._show_form_error(
                "Course offering and room are required."
            )
            return

        start_time = QTime.fromString(
            self.start_time.text(),
            "HH:mm",
        )

        end_time = QTime.fromString(
            self.end_time.text(),
            "HH:mm",
        )

        if not start_time.isValid():
            self._show_form_error(
                "Start time must have format HH:mm."
            )
            return

        if not end_time.isValid():
            self._show_form_error(
                "End time must have format HH:mm."
            )
            return

        if end_time <= start_time:
            self._show_form_error(
                "End time must be later than start time."
            )
            return

        payload = {
            "course_offering": offering,
            "weekday": self.weekday_combo.currentData(),
            "start_time": start_time.toString("HH:mm:ss"),
            "end_time": end_time.toString("HH:mm:ss"),
            "room": room,
            "lesson_type": self.type_combo.currentData(),
            "is_active": self.active_check.isChecked(),
        }

        try:
            if self.selected_lesson:
                self.api_client.patch(
                    f"/schedule/lessons/{self.selected_lesson['id']}/",
                    payload,
                )
            else:
                self.api_client.post(
                    "/schedule/lessons/",
                    payload,
                )
        except (ConnectionError, ValueError) as error:
            self._show_form_error(str(error))
            return

        self._clear_form()
        self.refresh()

    def _delete_lesson(self):
        if not self.selected_lesson:
            return

        answer = QMessageBox.question(
            self,
            "Delete lesson",
            "Delete this lesson from the schedule?",
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.api_client.delete(
                f"/schedule/lessons/{self.selected_lesson['id']}/"
            )
        except (ConnectionError, ValueError) as error:
            self._show_form_error(str(error))
            return

        self._clear_form()
        self.refresh()

    def _clear_form(self):
        self.selected_lesson = None
        self.table.clearSelection()

        self.mode_label.setText("NEW LESSON")
        self.save_button.setText("Create lesson")
        self.delete_button.hide()
        self.form_error.hide()

        if self.offering_combo.count():
            self.offering_combo.setCurrentIndex(0)
        self.weekday_combo.setCurrentIndex(0)
        self.start_time.setText("09:00")
        self.end_time.setText("10:20")
        self.room_input.clear()
        self.type_combo.setCurrentIndex(0)
        self.active_check.setChecked(True)

    def _show_form_error(self, text):
        self.form_error.setText(text)
        self.form_error.show()

    @staticmethod
    def _field_label(text):
        label = QLabel(text)
        label.setObjectName("managerFieldLabel")
        return label

    @staticmethod
    def _results(data):
        if isinstance(data, dict):
            return data.get("results", [])
        if isinstance(data, list):
            return data
        return []

    @staticmethod
    def _fk_id(value):
        if isinstance(value, dict):
            return value.get("id")
        return value

    @staticmethod
    def _set_combo(combo, value):
        index = combo.findData(value)
        if index >= 0:
            combo.setCurrentIndex(index)

    @staticmethod
    def _parse_time(value, fallback):
        if not value:
            return fallback

        parts = str(value).split(":")
        try:
            return QTime(
                int(parts[0]),
                int(parts[1]),
            )
        except (IndexError, TypeError, ValueError):
            return fallback

    def _weekday_label(self, lesson):
        direct = lesson.get("weekday_display")
        if direct:
            return str(direct)

        value = lesson.get("weekday")
        for weekday, label in self.WEEKDAYS:
            if value == weekday:
                return label

        return str(value or "—")

    def _lesson_type_label(self, lesson):
        direct = lesson.get("lesson_type_display")
        if direct:
            return str(direct)

        value = lesson.get("lesson_type")
        for type_value, label in self.LESSON_TYPES:
            if value == type_value:
                return label

        return str(value or "—").title()

    @staticmethod
    def _time_label(lesson):
        start = str(lesson.get("start_time") or "—")[:5]
        end = str(lesson.get("end_time") or "—")[:5]
        return f"{start}–{end}"

    def _offering(self, lesson):
        value = lesson.get("course_offering")
        if isinstance(value, dict):
            return value

        offering_id = (
            lesson.get("course_offering_id")
            or value
        )
        return next(
            (
                offering
                for offering in self.offerings
                if offering.get("id") == offering_id
            ),
            {},
        )

    def _course_name(self, lesson):
        offering = self._offering(lesson)

        direct = (
            lesson.get("course_name")
            or offering.get("course_name")
        )
        if direct:
            return str(direct)

        course = offering.get("course")
        if isinstance(course, dict):
            return str(course.get("name") or "Course")

        return "Course"

    def _group_name(self, lesson):
        offering = self._offering(lesson)

        direct = (
            lesson.get("group_name")
            or offering.get("group_name")
        )
        if direct:
            return str(direct)

        group = offering.get("group")
        if isinstance(group, dict):
            return str(group.get("name") or "—")

        return "—"

    def _offering_label(self, offering):
        course = self._course_name(
            {"course_offering": offering}
        )
        group = self._group_name(
            {"course_offering": offering}
        )

        semester = offering.get("semester") or "—"
        year = offering.get("academic_year") or "—"

        return (
            f"{course} • {group} • "
            f"Sem {semester} • {year}"
        )

    def set_profile(self, profile):
        self.profile = profile

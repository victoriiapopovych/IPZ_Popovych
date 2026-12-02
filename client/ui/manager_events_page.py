from datetime import datetime

from PySide6.QtCore import QDate, QDateTime, QTime, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDateEdit,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class ManagerEventsPage(QWidget):
    """CRUD university event management for academic managers."""

    CATEGORIES = [
        ("education", "Education"),
        ("conference", "Conference"),
        ("deadline", "Deadline"),
        ("culture", "Culture"),
        ("sport", "Sport"),
        ("other", "Other"),
    ]

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.events = []
        self.selected_event = None

        self.setObjectName("managerEventsPage")

        self._build_ui()
        self.refresh()

    # =====================================================
    # UI
    # =====================================================

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 26, 30, 30)
        root.setSpacing(18)

        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(4)

        title = QLabel("Events management")
        title.setObjectName("managerPageTitle")

        subtitle = QLabel(
            "Create university events and mark priority announcements as important."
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

        # =================================================
        # EVENTS TABLE
        # =================================================

        panel = QFrame()
        panel.setObjectName("managerPanel")

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(18, 16, 18, 18)
        panel_layout.setSpacing(12)

        top = QHBoxLayout()

        title = QLabel("University events")
        title.setObjectName("managerSectionTitle")

        self.count_label = QLabel("0 events")
        self.count_label.setObjectName("managerCount")

        top.addWidget(title)
        top.addStretch()
        top.addWidget(self.count_label)

        panel_layout.addLayout(top)

        self.table = QTableWidget(0, 6)
        self.table.setObjectName("managerTable")
        self.table.setHorizontalHeaderLabels(
            [
                "Event",
                "Category",
                "Starts",
                "Location",
                "Priority",
                "Ends",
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
            self._event_selected
        )

        table_header = self.table.horizontalHeader()

        table_header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch,
        )
        table_header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        table_header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        table_header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.Stretch,
        )
        table_header.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        table_header.setSectionResizeMode(
            5,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        panel_layout.addWidget(self.table)

        content.addWidget(panel, 7)

        # =================================================
        # EDITOR
        # =================================================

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
        panel.setMinimumWidth(340)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(11)

        self.mode_label = QLabel("NEW EVENT")
        self.mode_label.setObjectName("managerEditorMode")

        title = QLabel("Event editor")
        title.setObjectName("managerEditorTitle")

        subtitle = QLabel(
            "Important events trigger notifications for relevant users."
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

        # =================================================
        # CATEGORY
        # =================================================

        layout.addWidget(
            self._field_label("Category")
        )

        self.category_combo = QComboBox()
        self.category_combo.setObjectName("managerCombo")

        for value, label in self.CATEGORIES:
            self.category_combo.addItem(
                label,
                value,
            )

        layout.addWidget(self.category_combo)

        # =================================================
        # TITLE
        # =================================================

        layout.addWidget(
            self._field_label("Title")
        )

        self.title_input = QLineEdit()
        self.title_input.setObjectName("managerLineEdit")
        self.title_input.setPlaceholderText(
            "University event title"
        )

        layout.addWidget(self.title_input)

        # =================================================
        # LOCATION
        # =================================================

        layout.addWidget(
            self._field_label("Location")
        )

        self.location_input = QLineEdit()
        self.location_input.setObjectName("managerLineEdit")
        self.location_input.setPlaceholderText(
            "Main Hall, Room 205..."
        )

        layout.addWidget(self.location_input)

        # =================================================
        # START DATE
        # =================================================

        layout.addWidget(
            self._field_label("Start date")
        )

        self.starts_date = QDateEdit()
        self.starts_date.setObjectName("managerDateEdit")
        self.starts_date.setCalendarPopup(True)
        self.starts_date.setDisplayFormat("dd.MM.yyyy")
        self.starts_date.setDate(
            QDate.currentDate().addDays(7)
        )

        layout.addWidget(self.starts_date)

        # =================================================
        # START TIME
        # =================================================

        layout.addWidget(
            self._field_label("Start time")
        )

        self.starts_time = QLineEdit()
        self.starts_time.setObjectName("managerLineEdit")
        self.starts_time.setInputMask("00:00;_")
        self.starts_time.setText("12:00")
        self.starts_time.setPlaceholderText("HH:mm")

        layout.addWidget(self.starts_time)

        # =================================================
        # END DATE
        # =================================================

        layout.addWidget(
            self._field_label("End date")
        )

        self.ends_date = QDateEdit()
        self.ends_date.setObjectName("managerDateEdit")
        self.ends_date.setCalendarPopup(True)
        self.ends_date.setDisplayFormat("dd.MM.yyyy")
        self.ends_date.setDate(
            QDate.currentDate().addDays(7)
        )

        layout.addWidget(self.ends_date)

        # =================================================
        # END TIME
        # =================================================

        layout.addWidget(
            self._field_label("End time")
        )

        self.ends_time = QLineEdit()
        self.ends_time.setObjectName("managerLineEdit")
        self.ends_time.setInputMask("00:00;_")
        self.ends_time.setText("14:00")
        self.ends_time.setPlaceholderText("HH:mm")

        layout.addWidget(self.ends_time)

        # =================================================
        # DESCRIPTION
        # =================================================

        layout.addWidget(
            self._field_label("Description")
        )

        self.description_input = QPlainTextEdit()
        self.description_input.setObjectName("managerTextEdit")
        self.description_input.setPlaceholderText(
            "Event description..."
        )
        self.description_input.setMinimumHeight(100)
        self.description_input.setMaximumHeight(150)

        layout.addWidget(self.description_input)

        # =================================================
        # IMPORTANT
        # =================================================

        self.important_check = QCheckBox(
            "Important event"
        )
        self.important_check.setObjectName("managerCheck")

        layout.addWidget(self.important_check)

        # =================================================
        # FORM ERROR
        # =================================================

        self.form_error = QLabel()
        self.form_error.setObjectName("managerFormError")
        self.form_error.setWordWrap(True)
        self.form_error.hide()

        layout.addWidget(self.form_error)

        # =================================================
        # ACTIONS
        # =================================================

        actions = QHBoxLayout()

        clear = QPushButton("Clear")
        clear.setObjectName("managerSecondaryButton")
        clear.setCursor(Qt.CursorShape.PointingHandCursor)
        clear.clicked.connect(
            self._clear_form
        )

        self.delete_button = QPushButton("Delete")
        self.delete_button.setObjectName("managerDangerButton")
        self.delete_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.delete_button.clicked.connect(
            self._delete_event
        )
        self.delete_button.hide()

        self.save_button = QPushButton("Create event")
        self.save_button.setObjectName("managerPrimaryButton")
        self.save_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.save_button.clicked.connect(
            self._save_event
        )

        actions.addWidget(clear)
        actions.addWidget(self.delete_button)
        actions.addStretch()
        actions.addWidget(self.save_button)

        layout.addLayout(actions)
        layout.addStretch()

        return panel

    # =====================================================
    # DATA
    # =====================================================

    def refresh(self):
        self.error_label.hide()

        try:
            data = self.api_client.get(
                "/events/events/",
                params={
                    "page_size": 200,
                },
            )

            self.events = self._results(data)

        except (ConnectionError, ValueError) as error:
            self.events = []

            self.error_label.setText(
                str(error)
            )
            self.error_label.show()

        self._render_table()

    def _render_table(self):
        self.table.setRowCount(
            len(self.events)
        )

        for row, event in enumerate(
            self.events
        ):
            values = [
                event.get("title")
                or "University event",

                self._category_label(
                    event.get("category")
                ),

                self._format_datetime(
                    event.get("starts_at")
                ),

                event.get("location")
                or "—",

                (
                    "IMPORTANT"
                    if event.get(
                        "important",
                        False,
                    )
                    else "Standard"
                ),

                self._format_datetime(
                    event.get("ends_at")
                ),
            ]

            for column, value in enumerate(
                values
            ):
                item = QTableWidgetItem(
                    str(value)
                )

                item.setData(
                    Qt.ItemDataRole.UserRole,
                    event.get("id"),
                )

                if column in (
                    1,
                    2,
                    4,
                    5,
                ):
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self.table.setItem(
                    row,
                    column,
                    item,
                )

        self.count_label.setText(
            f"{len(self.events)} events"
        )

    # =====================================================
    # SELECT EVENT
    # =====================================================

    def _event_selected(self):
        row = self.table.currentRow()

        if row < 0:
            return

        item = self.table.item(
            row,
            0,
        )

        if item is None:
            return

        event_id = item.data(
            Qt.ItemDataRole.UserRole
        )

        event = next(
            (
                event
                for event in self.events
                if event.get("id")
                == event_id
            ),
            None,
        )

        if event is None:
            return

        self.selected_event = event

        self.mode_label.setText(
            "EDIT EVENT"
        )

        self.save_button.setText(
            "Save changes"
        )

        self.delete_button.show()

        self._set_combo(
            self.category_combo,
            event.get("category"),
        )

        self.title_input.setText(
            str(
                event.get("title")
                or ""
            )
        )

        self.location_input.setText(
            str(
                event.get("location")
                or ""
            )
        )

        self.description_input.setPlainText(
            str(
                event.get("description")
                or ""
            )
        )

        self.important_check.setChecked(
            bool(
                event.get(
                    "important",
                    False,
                )
            )
        )

        starts = self._parse_datetime(
            event.get("starts_at")
        )

        if starts is not None:
            self.starts_date.setDate(
                QDate(
                    starts.year,
                    starts.month,
                    starts.day,
                )
            )

            self.starts_time.setText(
                starts.strftime(
                    "%H:%M"
                )
            )

        ends = self._parse_datetime(
            event.get("ends_at")
        )

        if ends is not None:
            self.ends_date.setDate(
                QDate(
                    ends.year,
                    ends.month,
                    ends.day,
                )
            )

            self.ends_time.setText(
                ends.strftime(
                    "%H:%M"
                )
            )

    # =====================================================
    # CREATE / UPDATE
    # =====================================================

    def _save_event(self):
        self.form_error.hide()

        title = (
            self.title_input
            .text()
            .strip()
        )

        location = (
            self.location_input
            .text()
            .strip()
        )

        description = (
            self.description_input
            .toPlainText()
            .strip()
        )

        if not title:
            self._show_form_error(
                "Title is required."
            )
            return

        if not location:
            self._show_form_error(
                "Location is required."
            )
            return

        start_time = QTime.fromString(
            self.starts_time.text(),
            "HH:mm",
        )

        end_time = QTime.fromString(
            self.ends_time.text(),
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

        starts_at = QDateTime(
            self.starts_date.date(),
            start_time,
        )

        ends_at = QDateTime(
            self.ends_date.date(),
            end_time,
        )

        if ends_at <= starts_at:
            self._show_form_error(
                "End date/time must be later than start date/time."
            )
            return

        payload = {
            "category":
                self.category_combo.currentData(),

            "title":
                title,

            "description":
                description,

            "location":
                location,

            "starts_at":
                starts_at.toString(
                    "yyyy-MM-ddTHH:mm:ss"
                ),

            "ends_at":
                ends_at.toString(
                    "yyyy-MM-ddTHH:mm:ss"
                ),

            "important":
                self.important_check.isChecked(),
        }

        try:
            if self.selected_event:
                self.api_client.patch(
                    (
                        "/events/events/"
                        f"{self.selected_event['id']}/"
                    ),
                    payload,
                )

            else:
                self.api_client.post(
                    "/events/events/",
                    payload,
                )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_form_error(
                str(error)
            )
            return

        self._clear_form()
        self.refresh()

    # =====================================================
    # DELETE
    # =====================================================

    def _delete_event(self):
        if not self.selected_event:
            return

        answer = QMessageBox.question(
            self,
            "Delete event",
            (
                "Delete "
                f"{self.selected_event.get('title', 'this event')}?"
            ),
        )

        if (
            answer
            != QMessageBox.StandardButton.Yes
        ):
            return

        try:
            self.api_client.delete(
                (
                    "/events/events/"
                    f"{self.selected_event['id']}/"
                )
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_form_error(
                str(error)
            )
            return

        self._clear_form()
        self.refresh()

    # =====================================================
    # CLEAR FORM
    # =====================================================

    def _clear_form(self):
        self.selected_event = None

        self.table.clearSelection()

        self.mode_label.setText(
            "NEW EVENT"
        )

        self.save_button.setText(
            "Create event"
        )

        self.delete_button.hide()

        self.form_error.hide()

        if self.category_combo.count():
            self.category_combo.setCurrentIndex(
                0
            )

        self.title_input.clear()
        self.location_input.clear()
        self.description_input.clear()

        self.important_check.setChecked(
            False
        )

        event_date = (
            QDate.currentDate()
            .addDays(7)
        )

        self.starts_date.setDate(
            event_date
        )

        self.starts_time.setText(
            "12:00"
        )

        self.ends_date.setDate(
            event_date
        )

        self.ends_time.setText(
            "14:00"
        )

    # =====================================================
    # HELPERS
    # =====================================================

    def _show_form_error(
        self,
        text,
    ):
        self.form_error.setText(
            text
        )
        self.form_error.show()

    @staticmethod
    def _field_label(
        text,
    ):
        label = QLabel(
            text
        )
        label.setObjectName(
            "managerFieldLabel"
        )
        return label

    @staticmethod
    def _results(
        data,
    ):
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

        return []

    def _category_label(
        self,
        value,
    ):
        for key, label in self.CATEGORIES:
            if key == value:
                return label

        return (
            str(
                value
                or "Other"
            )
            .replace(
                "_",
                " ",
            )
            .title()
        )

    @staticmethod
    def _set_combo(
        combo,
        value,
    ):
        index = combo.findData(
            value
        )

        if index >= 0:
            combo.setCurrentIndex(
                index
            )

    @staticmethod
    def _parse_datetime(
        value,
    ):
        if not value:
            return None

        try:
            return (
                datetime
                .fromisoformat(
                    str(value).replace(
                        "Z",
                        "+00:00",
                    )
                )
                .astimezone()
            )

        except (
            TypeError,
            ValueError,
        ):
            return None

    def _format_datetime(
        self,
        value,
    ):
        parsed = self._parse_datetime(
            value
        )

        if parsed is None:
            return "—"

        return parsed.strftime(
            "%d %b %Y • %H:%M"
        )

    def set_profile(
        self,
        profile,
    ):
        self.profile = profile

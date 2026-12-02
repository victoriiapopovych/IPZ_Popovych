from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class ManagerStudentsPage(QWidget):
    """
    Student directory + academic profile management.

    Academic manager can change only university-managed data:
    student number and academic group.
    """

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.students = []
        self.filtered_students = []
        self.groups = []

        self.selected_student = None

        self.setObjectName(
            "managerStudentsPage"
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

        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(4)

        title = QLabel("Students")
        title.setObjectName(
            "managerPageTitle"
        )

        subtitle = QLabel(
            "Review student profiles and manage university-assigned academic data."
        )
        subtitle.setObjectName(
            "managerPageSubtitle"
        )

        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        refresh = QPushButton(
            "↻  Refresh"
        )
        refresh.setObjectName(
            "managerSecondaryButton"
        )
        refresh.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        refresh.clicked.connect(
            self.refresh
        )

        header.addLayout(title_area)
        header.addStretch()
        header.addWidget(refresh)

        root.addLayout(header)

        # =================================================
        # FILTERS
        # =================================================

        filters = QFrame()
        filters.setObjectName(
            "managerFilterBar"
        )

        filters_layout = QHBoxLayout(
            filters
        )
        filters_layout.setContentsMargins(
            14,
            10,
            14,
            10,
        )
        filters_layout.setSpacing(10)

        search_label = QLabel("Search:")
        search_label.setObjectName(
            "managerFieldLabel"
        )

        self.search_input = QLineEdit()
        self.search_input.setObjectName(
            "managerLineEdit"
        )
        self.search_input.setPlaceholderText(
            "Name, email or student number..."
        )
        self.search_input.textChanged.connect(
            self._apply_filters
        )

        group_label = QLabel("Group:")
        group_label.setObjectName(
            "managerFieldLabel"
        )

        self.group_filter = QComboBox()
        self.group_filter.setObjectName(
            "managerCombo"
        )
        self.group_filter.currentIndexChanged.connect(
            self._apply_filters
        )

        self.count_label = QLabel(
            "0 students"
        )
        self.count_label.setObjectName(
            "managerCount"
        )

        filters_layout.addWidget(
            search_label
        )
        filters_layout.addWidget(
            self.search_input,
            1,
        )
        filters_layout.addSpacing(10)
        filters_layout.addWidget(
            group_label
        )
        filters_layout.addWidget(
            self.group_filter
        )
        filters_layout.addStretch()
        filters_layout.addWidget(
            self.count_label
        )

        root.addWidget(filters)

        # =================================================
        # CONTENT
        # =================================================

        content = QHBoxLayout()
        content.setSpacing(16)

        table_panel = QFrame()
        table_panel.setObjectName(
            "managerPanel"
        )

        table_layout = QVBoxLayout(
            table_panel
        )
        table_layout.setContentsMargins(
            18,
            16,
            18,
            18,
        )
        table_layout.setSpacing(12)

        table_title = QLabel(
            "Student directory"
        )
        table_title.setObjectName(
            "managerSectionTitle"
        )

        table_layout.addWidget(
            table_title
        )

        self.table = QTableWidget(
            0,
            4,
        )
        self.table.setObjectName(
            "managerTable"
        )
        self.table.setHorizontalHeaderLabels(
            [
                "Student",
                "Student No.",
                "Group",
                "Email",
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
        self.table.verticalHeader().setVisible(
            False
        )
        self.table.itemSelectionChanged.connect(
            self._student_selected
        )

        header_view = (
            self.table.horizontalHeader()
        )
        header_view.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch,
        )
        header_view.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        header_view.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        header_view.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.Stretch,
        )

        table_layout.addWidget(
            self.table
        )

        content.addWidget(
            table_panel,
            7,
        )

        editor_scroll = QScrollArea()
        editor_scroll.setObjectName(
            "managerEditorScroll"
        )
        editor_scroll.setWidgetResizable(
            True
        )
        editor_scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )
        editor_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        editor_scroll.setWidget(
            self._build_editor()
        )

        content.addWidget(
            editor_scroll,
            4,
        )

        root.addLayout(
            content,
            1,
        )

        self.error_label = QLabel()
        self.error_label.setObjectName(
            "managerError"
        )
        self.error_label.setWordWrap(
            True
        )
        self.error_label.hide()

        root.addWidget(
            self.error_label
        )

    def _build_editor(self):
        panel = QFrame()
        panel.setObjectName(
            "managerEditorPanel"
        )
        panel.setMinimumWidth(340)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(
            20,
            18,
            20,
            20,
        )
        layout.setSpacing(11)

        mode = QLabel(
            "STUDENT ACADEMIC PROFILE"
        )
        mode.setObjectName(
            "managerEditorMode"
        )

        self.student_name = QLabel(
            "Select a student"
        )
        self.student_name.setObjectName(
            "managerEditorTitle"
        )
        self.student_name.setWordWrap(
            True
        )

        self.student_meta = QLabel(
            "Choose a row from the student directory."
        )
        self.student_meta.setObjectName(
            "managerEditorText"
        )
        self.student_meta.setWordWrap(
            True
        )

        layout.addWidget(mode)
        layout.addWidget(
            self.student_name
        )
        layout.addWidget(
            self.student_meta
        )
        layout.addWidget(
            self._separator()
        )

        academic_caption = QLabel(
            "ACADEMIC DATA"
        )
        academic_caption.setObjectName(
            "managerEditorMode"
        )
        layout.addWidget(
            academic_caption
        )

        layout.addWidget(
            self._field_label(
                "Student number"
            )
        )

        self.student_number_input = QLineEdit()
        self.student_number_input.setObjectName(
            "managerLineEdit"
        )
        self.student_number_input.setPlaceholderText(
            "e.g. ST004"
        )
        self.student_number_input.setEnabled(
            False
        )
        layout.addWidget(
            self.student_number_input
        )

        layout.addWidget(
            self._field_label(
                "Academic group"
            )
        )

        self.group_combo = QComboBox()
        self.group_combo.setObjectName(
            "managerCombo"
        )
        self.group_combo.setEnabled(
            False
        )
        layout.addWidget(
            self.group_combo
        )

        layout.addWidget(
            self._separator()
        )

        personal_caption = QLabel(
            "PERSONAL INFORMATION"
        )
        personal_caption.setObjectName(
            "managerEditorMode"
        )
        layout.addWidget(
            personal_caption
        )

        self.email_value = self._readonly_row(
            layout,
            "University email",
        )
        self.birth_value = self._readonly_row(
            layout,
            "Date of birth",
        )
        self.phone_value = self._readonly_row(
            layout,
            "Phone number",
        )
        self.telegram_value = self._readonly_row(
            layout,
            "Telegram",
        )
        self.bio_value = self._readonly_row(
            layout,
            "Bio",
            wrap=True,
        )

        note = QLabel(
            "Personal information is managed by the student. "
            "The academic manager can change only the student number "
            "and academic group."
        )
        note.setObjectName(
            "managerAcademicNote"
        )
        note.setWordWrap(True)
        layout.addWidget(note)

        self.form_status = QLabel()
        self.form_status.setObjectName(
            "managerStatusMessage"
        )
        self.form_status.setWordWrap(
            True
        )
        self.form_status.hide()

        layout.addWidget(
            self.form_status
        )

        actions = QHBoxLayout()

        self.reset_button = QPushButton(
            "Reset"
        )
        self.reset_button.setObjectName(
            "managerSecondaryButton"
        )
        self.reset_button.setEnabled(
            False
        )
        self.reset_button.clicked.connect(
            self._restore_selected_student
        )

        self.save_button = QPushButton(
            "Save academic changes"
        )
        self.save_button.setObjectName(
            "managerPrimaryButton"
        )
        self.save_button.setEnabled(
            False
        )
        self.save_button.clicked.connect(
            self._save_academic_data
        )

        actions.addWidget(
            self.reset_button
        )
        actions.addStretch()
        actions.addWidget(
            self.save_button
        )

        layout.addLayout(actions)
        layout.addStretch()

        return panel

    # =====================================================
    # DATA
    # =====================================================

    def refresh(self):
        selected_user_id = (
            self.selected_student.get("id")
            if self.selected_student
            else None
        )

        self.error_label.hide()

        errors = []

        self.students = self._load(
            "/user/students/",
            errors,
            params={
                "page_size": 200,
            },
        )

        self.groups = self._load(
            "/academic/groups/",
            errors,
            params={
                "page_size": 200,
            },
        )

        self._populate_group_controls()
        self._apply_filters()

        if selected_user_id is not None:
            student = next(
                (
                    item
                    for item in self.students
                    if item.get("id")
                    == selected_user_id
                ),
                None,
            )

            if student is not None:
                self.selected_student = (
                    student
                )
                self._fill_editor(
                    student
                )
            else:
                self._clear_editor()

        if errors:
            self.error_label.setText(
                " • ".join(errors)
            )
            self.error_label.show()

    def _load(
        self,
        endpoint,
        errors,
        params=None,
    ):
        try:
            data = self.api_client.get(
                endpoint,
                params=params,
            )
            return self._results(
                data
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            errors.append(
                str(error)
            )
            return []

    # =====================================================
    # FILTERS
    # =====================================================

    def _populate_group_controls(self):
        current_filter = (
            self.group_filter.currentData()
        )
        current_editor = (
            self.group_combo.currentData()
        )

        self.group_filter.blockSignals(
            True
        )
        self.group_filter.clear()
        self.group_filter.addItem(
            "All groups",
            None,
        )

        self.group_combo.clear()
        self.group_combo.addItem(
            "Not assigned",
            None,
        )

        groups = sorted(
            self.groups,
            key=lambda item:
            str(
                item.get("name")
                or ""
            ).lower(),
        )

        for group in groups:
            group_id = group.get("id")

            if group_id is None:
                continue

            label = self._group_label(
                group
            )

            self.group_filter.addItem(
                label,
                group_id,
            )
            self.group_combo.addItem(
                label,
                group_id,
            )

        filter_index = (
            self.group_filter.findData(
                current_filter
            )
        )

        if filter_index >= 0:
            self.group_filter.setCurrentIndex(
                filter_index
            )

        editor_index = (
            self.group_combo.findData(
                current_editor
            )
        )

        if editor_index >= 0:
            self.group_combo.setCurrentIndex(
                editor_index
            )

        self.group_filter.blockSignals(
            False
        )

    def _apply_filters(self):
        query = (
            self.search_input
            .text()
            .strip()
            .lower()
        )

        group_id = (
            self.group_filter
            .currentData()
        )

        self.filtered_students = []

        for student in self.students:
            if query:
                haystack = " ".join(
                    [
                        self._student_name(
                            student
                        ),
                        str(
                            student.get(
                                "email"
                            )
                            or ""
                        ),
                        str(
                            student.get(
                                "student_number"
                            )
                            or ""
                        ),
                    ]
                ).lower()

                if query not in haystack:
                    continue

            if group_id is not None:
                if (
                    student.get(
                        "group_id"
                    )
                    != group_id
                ):
                    continue

            self.filtered_students.append(
                student
            )

        self._render_table()

    # =====================================================
    # TABLE
    # =====================================================

    def _render_table(self):
        self.table.setRowCount(
            len(
                self.filtered_students
            )
        )

        for row, student in enumerate(
            self.filtered_students
        ):
            values = [
                self._student_name(
                    student
                ),
                student.get(
                    "student_number"
                )
                or "—",
                student.get(
                    "group_name"
                )
                or "Not assigned",
                student.get(
                    "email"
                )
                or "—",
            ]

            for column, value in enumerate(
                values
            ):
                item = QTableWidgetItem(
                    str(value)
                )
                item.setData(
                    Qt.ItemDataRole.UserRole,
                    student.get("id"),
                )

                if column in (
                    1,
                    2,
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
            f"{len(self.filtered_students)} students"
        )

    def _student_selected(self):
        row = self.table.currentRow()

        if row < 0:
            return

        item = self.table.item(
            row,
            0,
        )

        if item is None:
            return

        user_id = item.data(
            Qt.ItemDataRole.UserRole
        )

        student = next(
            (
                item
                for item in self.students
                if item.get("id")
                == user_id
            ),
            None,
        )

        if student is None:
            return

        self.selected_student = student
        self._fill_editor(
            student
        )

    # =====================================================
    # EDITOR
    # =====================================================

    def _fill_editor(
        self,
        student,
    ):
        self.form_status.hide()

        self.student_name.setText(
            self._student_name(
                student
            )
        )

        number = (
            student.get(
                "student_number"
            )
            or "No student number"
        )

        group = (
            student.get(
                "group_name"
            )
            or "No academic group"
        )

        self.student_meta.setText(
            f"{number} • {group}"
        )

        self.student_number_input.setText(
            str(
                student.get(
                    "student_number"
                )
                or ""
            )
        )

        group_id = student.get(
            "group_id"
        )

        group_index = (
            self.group_combo
            .findData(
                group_id
            )
        )

        if group_index >= 0:
            self.group_combo.setCurrentIndex(
                group_index
            )
        else:
            self.group_combo.setCurrentIndex(
                0
            )

        self.email_value.setText(
            self._safe(
                student.get(
                    "email"
                )
            )
        )
        self.birth_value.setText(
            self._safe(
                student.get(
                    "date_of_birth"
                )
            )
        )
        self.phone_value.setText(
            self._safe(
                student.get(
                    "phone_number"
                )
            )
        )
        self.telegram_value.setText(
            self._safe(
                student.get(
                    "telegram"
                )
            )
        )
        self.bio_value.setText(
            self._safe(
                student.get(
                    "bio"
                )
            )
        )

        self.student_number_input.setEnabled(
            True
        )
        self.group_combo.setEnabled(
            True
        )
        self.reset_button.setEnabled(
            True
        )
        self.save_button.setEnabled(
            True
        )

    def _restore_selected_student(
        self,
    ):
        if self.selected_student is None:
            return

        self._fill_editor(
            self.selected_student
        )

    def _save_academic_data(
        self,
    ):
        if self.selected_student is None:
            return

        self.form_status.hide()

        student_number = (
            self.student_number_input
            .text()
            .strip()
        )

        if not student_number:
            self._show_status(
                "Student number is required.",
                error=True,
            )
            return

        payload = {
            "student_number":
                student_number,

            "group":
                self.group_combo
                .currentData(),
        }

        try:
            updated = (
                self.api_client.patch(
                    (
                        "/user/students/"
                        f"{self.selected_student['id']}/"
                        "academic/"
                    ),
                    payload,
                )
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_status(
                str(error),
                error=True,
            )
            return

        self.selected_student = (
            updated
            if isinstance(
                updated,
                dict,
            )
            else self.selected_student
        )

        self._show_status(
            "Academic data updated successfully.",
            error=False,
        )

        selected_id = (
            self.selected_student.get(
                "id"
            )
        )

        self.refresh()

        student = next(
            (
                item
                for item in self.students
                if item.get("id")
                == selected_id
            ),
            None,
        )

        if student is not None:
            self.selected_student = student
            self._fill_editor(
                student
            )
            self._show_status(
                "Academic data updated successfully.",
                error=False,
            )

    def _clear_editor(self):
        self.selected_student = None

        self.student_name.setText(
            "Select a student"
        )
        self.student_meta.setText(
            "Choose a row from the student directory."
        )

        self.student_number_input.clear()

        if self.group_combo.count():
            self.group_combo.setCurrentIndex(
                0
            )

        for label in (
            self.email_value,
            self.birth_value,
            self.phone_value,
            self.telegram_value,
            self.bio_value,
        ):
            label.setText("—")

        self.student_number_input.setEnabled(
            False
        )
        self.group_combo.setEnabled(
            False
        )
        self.reset_button.setEnabled(
            False
        )
        self.save_button.setEnabled(
            False
        )

        self.form_status.hide()

    # =====================================================
    # HELPERS
    # =====================================================

    @staticmethod
    def _readonly_row(
        layout,
        caption,
        wrap=False,
    ):
        frame = QFrame()
        frame.setObjectName(
            "managerReadonlyCard"
        )

        frame_layout = QVBoxLayout(
            frame
        )
        frame_layout.setContentsMargins(
            12,
            9,
            12,
            9,
        )
        frame_layout.setSpacing(3)

        caption_label = QLabel(
            caption
        )
        caption_label.setObjectName(
            "managerReadonlyCaption"
        )

        value_label = QLabel("—")
        value_label.setObjectName(
            "managerReadonlyValue"
        )
        value_label.setWordWrap(
            wrap
        )

        frame_layout.addWidget(
            caption_label
        )
        frame_layout.addWidget(
            value_label
        )

        layout.addWidget(
            frame
        )

        return value_label

    @staticmethod
    def _field_label(
        text,
    ):
        label = QLabel(text)
        label.setObjectName(
            "managerFieldLabel"
        )
        return label

    @staticmethod
    def _separator():
        line = QFrame()
        line.setObjectName(
            "managerSeparator"
        )
        line.setFixedHeight(1)
        return line

    def _show_status(
        self,
        text,
        error,
    ):
        self.form_status.setText(
            text
        )

        self.form_status.setProperty(
            "status",
            (
                "error"
                if error
                else "success"
            ),
        )

        self.form_status.style().unpolish(
            self.form_status
        )
        self.form_status.style().polish(
            self.form_status
        )

        self.form_status.show()

    @staticmethod
    def _student_name(
        student,
    ):
        first = str(
            student.get(
                "first_name"
            )
            or ""
        ).strip()

        last = str(
            student.get(
                "last_name"
            )
            or ""
        ).strip()

        return (
            f"{first} {last}"
            .strip()
            or "Student"
        )

    @staticmethod
    def _group_label(
        group,
    ):
        name = str(
            group.get("name")
            or "Group"
        )

        department = (
            group.get(
                "department_name"
            )
        )

        if not department:
            nested = group.get(
                "department"
            )

            if isinstance(
                nested,
                dict,
            ):
                department = nested.get(
                    "name"
                )

        if department:
            return (
                f"{name} • {department}"
            )

        return name

    @staticmethod
    def _safe(
        value,
    ):
        if value in (
            None,
            "",
        ):
            return "—"

        return str(value)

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

    def set_profile(
        self,
        profile,
    ):
        self.profile = profile

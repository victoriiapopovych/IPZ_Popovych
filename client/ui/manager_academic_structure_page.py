from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class ManagerAcademicStructurePage(QWidget):
    """CRUD for faculties, departments and student groups."""

    def __init__(
        self,
        api_client,
        profile,
    ):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.faculties = []
        self.departments = []
        self.groups = []

        self.selected_faculty = None
        self.selected_department = None
        self.selected_group = None

        self.setObjectName(
            "managerAcademicStructurePage"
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

        title = QLabel(
            "Academic structure"
        )
        title.setObjectName(
            "managerPageTitle"
        )

        subtitle = QLabel(
            "Manage faculties, departments and student groups used across StudentHub."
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

        self.tabs = QTabWidget()
        self.tabs.setObjectName(
            "managerTabs"
        )

        self.tabs.addTab(
            self._build_faculties_tab(),
            "Faculties",
        )
        self.tabs.addTab(
            self._build_departments_tab(),
            "Departments",
        )
        self.tabs.addTab(
            self._build_groups_tab(),
            "Student groups",
        )

        root.addWidget(
            self.tabs,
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

    # =====================================================
    # FACULTIES
    # =====================================================

    def _build_faculties_tab(self):
        page = QWidget()
        page.setObjectName(
            "managerTabPage"
        )

        layout = QHBoxLayout(page)
        layout.setContentsMargins(
            0,
            14,
            0,
            0,
        )
        layout.setSpacing(16)

        panel, self.faculty_table = (
            self._table_panel(
                "Faculties",
                [
                    "Faculty",
                    "Abbreviation",
                ],
            )
        )

        self.faculty_table.itemSelectionChanged.connect(
            self._faculty_selected
        )

        layout.addWidget(
            panel,
            7,
        )
        layout.addWidget(
            self._editor_scroll(
                self._build_faculty_editor()
            ),
            4,
        )

        return page

    def _build_faculty_editor(self):
        panel, layout = self._editor_base(
            "FACULTY",
            "Faculty editor",
            "Create a faculty or edit an existing academic unit.",
        )

        layout.addWidget(
            self._field_label("Name")
        )
        self.faculty_name = QLineEdit()
        self.faculty_name.setObjectName(
            "managerLineEdit"
        )
        self.faculty_name.setPlaceholderText(
            "Faculty name"
        )
        layout.addWidget(
            self.faculty_name
        )

        layout.addWidget(
            self._field_label(
                "Abbreviation"
            )
        )
        self.faculty_abbreviation = QLineEdit()
        self.faculty_abbreviation.setObjectName(
            "managerLineEdit"
        )
        self.faculty_abbreviation.setPlaceholderText(
            "e.g. CS"
        )
        layout.addWidget(
            self.faculty_abbreviation
        )

        self.faculty_status = self._status_label(
            layout
        )

        actions = QHBoxLayout()

        clear = QPushButton("Clear")
        clear.setObjectName(
            "managerSecondaryButton"
        )
        clear.clicked.connect(
            self._clear_faculty
        )

        self.faculty_delete = QPushButton(
            "Delete"
        )
        self.faculty_delete.setObjectName(
            "managerDangerButton"
        )
        self.faculty_delete.clicked.connect(
            self._delete_faculty
        )
        self.faculty_delete.hide()

        self.faculty_save = QPushButton(
            "Create faculty"
        )
        self.faculty_save.setObjectName(
            "managerPrimaryButton"
        )
        self.faculty_save.clicked.connect(
            self._save_faculty
        )

        actions.addWidget(clear)
        actions.addWidget(
            self.faculty_delete
        )
        actions.addStretch()
        actions.addWidget(
            self.faculty_save
        )

        layout.addLayout(actions)
        layout.addStretch()

        return panel

    # =====================================================
    # DEPARTMENTS
    # =====================================================

    def _build_departments_tab(self):
        page = QWidget()
        page.setObjectName(
            "managerTabPage"
        )

        layout = QHBoxLayout(page)
        layout.setContentsMargins(
            0,
            14,
            0,
            0,
        )
        layout.setSpacing(16)

        panel, self.department_table = (
            self._table_panel(
                "Departments",
                [
                    "Department",
                    "Abbreviation",
                    "Faculty",
                ],
            )
        )

        self.department_table.itemSelectionChanged.connect(
            self._department_selected
        )

        layout.addWidget(
            panel,
            7,
        )
        layout.addWidget(
            self._editor_scroll(
                self._build_department_editor()
            ),
            4,
        )

        return page

    def _build_department_editor(self):
        panel, layout = self._editor_base(
            "DEPARTMENT",
            "Department editor",
            "Connect a department to its faculty.",
        )

        layout.addWidget(
            self._field_label("Name")
        )
        self.department_name = QLineEdit()
        self.department_name.setObjectName(
            "managerLineEdit"
        )
        self.department_name.setPlaceholderText(
            "Department name"
        )
        layout.addWidget(
            self.department_name
        )

        layout.addWidget(
            self._field_label(
                "Abbreviation"
            )
        )
        self.department_abbreviation = QLineEdit()
        self.department_abbreviation.setObjectName(
            "managerLineEdit"
        )
        self.department_abbreviation.setPlaceholderText(
            "e.g. SE"
        )
        layout.addWidget(
            self.department_abbreviation
        )

        layout.addWidget(
            self._field_label("Faculty")
        )
        self.department_faculty = QComboBox()
        self.department_faculty.setObjectName(
            "managerCombo"
        )
        layout.addWidget(
            self.department_faculty
        )

        self.department_status = self._status_label(
            layout
        )

        actions = QHBoxLayout()

        clear = QPushButton("Clear")
        clear.setObjectName(
            "managerSecondaryButton"
        )
        clear.clicked.connect(
            self._clear_department
        )

        self.department_delete = QPushButton(
            "Delete"
        )
        self.department_delete.setObjectName(
            "managerDangerButton"
        )
        self.department_delete.clicked.connect(
            self._delete_department
        )
        self.department_delete.hide()

        self.department_save = QPushButton(
            "Create department"
        )
        self.department_save.setObjectName(
            "managerPrimaryButton"
        )
        self.department_save.clicked.connect(
            self._save_department
        )

        actions.addWidget(clear)
        actions.addWidget(
            self.department_delete
        )
        actions.addStretch()
        actions.addWidget(
            self.department_save
        )

        layout.addLayout(actions)
        layout.addStretch()

        return panel

    # =====================================================
    # GROUPS
    # =====================================================

    def _build_groups_tab(self):
        page = QWidget()
        page.setObjectName(
            "managerTabPage"
        )

        layout = QHBoxLayout(page)
        layout.setContentsMargins(
            0,
            14,
            0,
            0,
        )
        layout.setSpacing(16)

        panel, self.group_table = (
            self._table_panel(
                "Student groups",
                [
                    "Group",
                    "Department",
                    "Course",
                    "Admission year",
                ],
            )
        )

        self.group_table.itemSelectionChanged.connect(
            self._group_selected
        )

        layout.addWidget(
            panel,
            7,
        )
        layout.addWidget(
            self._editor_scroll(
                self._build_group_editor()
            ),
            4,
        )

        return page

    def _build_group_editor(self):
        panel, layout = self._editor_base(
            "STUDENT GROUP",
            "Group editor",
            "Create groups that can later be assigned to registered students.",
        )

        layout.addWidget(
            self._field_label(
                "Group name"
            )
        )
        self.group_name = QLineEdit()
        self.group_name.setObjectName(
            "managerLineEdit"
        )
        self.group_name.setPlaceholderText(
            "e.g. SE-32"
        )
        layout.addWidget(
            self.group_name
        )

        layout.addWidget(
            self._field_label(
                "Department"
            )
        )
        self.group_department = QComboBox()
        self.group_department.setObjectName(
            "managerCombo"
        )
        layout.addWidget(
            self.group_department
        )

        layout.addWidget(
            self._field_label(
                "Course"
            )
        )
        self.group_course = QSpinBox()
        self.group_course.setObjectName(
            "managerSpin"
        )
        self.group_course.setRange(
            1,
            6,
        )
        self.group_course.setValue(1)
        layout.addWidget(
            self.group_course
        )

        layout.addWidget(
            self._field_label(
                "Admission year"
            )
        )
        self.group_admission_year = QSpinBox()
        self.group_admission_year.setObjectName(
            "managerSpin"
        )
        self.group_admission_year.setRange(
            2000,
            2100,
        )
        self.group_admission_year.setValue(
            2026
        )
        layout.addWidget(
            self.group_admission_year
        )

        self.group_status = self._status_label(
            layout
        )

        actions = QHBoxLayout()

        clear = QPushButton("Clear")
        clear.setObjectName(
            "managerSecondaryButton"
        )
        clear.clicked.connect(
            self._clear_group
        )

        self.group_delete = QPushButton(
            "Delete"
        )
        self.group_delete.setObjectName(
            "managerDangerButton"
        )
        self.group_delete.clicked.connect(
            self._delete_group
        )
        self.group_delete.hide()

        self.group_save = QPushButton(
            "Create group"
        )
        self.group_save.setObjectName(
            "managerPrimaryButton"
        )
        self.group_save.clicked.connect(
            self._save_group
        )

        actions.addWidget(clear)
        actions.addWidget(
            self.group_delete
        )
        actions.addStretch()
        actions.addWidget(
            self.group_save
        )

        layout.addLayout(actions)
        layout.addStretch()

        return panel

    # =====================================================
    # REFRESH
    # =====================================================

    def refresh(self):
        self.error_label.hide()

        errors = []

        self.faculties = self._load(
            "/academic/faculties/",
            errors,
        )
        self.departments = self._load(
            "/academic/departments/",
            errors,
        )
        self.groups = self._load(
            "/academic/groups/",
            errors,
        )

        self._populate_reference_data()

        self._render_faculties()
        self._render_departments()
        self._render_groups()

        if errors:
            self.error_label.setText(
                " • ".join(errors)
            )
            self.error_label.show()

    def _load(
        self,
        endpoint,
        errors,
    ):
        try:
            data = self.api_client.get(
                endpoint,
                params={
                    "page_size": 200,
                },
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

    def _populate_reference_data(self):
        self._fill_combo(
            self.department_faculty,
            self.faculties,
            self._faculty_label,
        )

        self._fill_combo(
            self.group_department,
            self.departments,
            self._department_label,
        )

    # =====================================================
    # FACULTY CRUD
    # =====================================================

    def _render_faculties(self):
        self.faculty_table.setRowCount(
            len(self.faculties)
        )

        for row, faculty in enumerate(
            self.faculties
        ):
            values = [
                faculty.get("name")
                or "Faculty",
                faculty.get(
                    "abbreviation"
                )
                or "—",
            ]

            self._set_row(
                self.faculty_table,
                row,
                faculty.get("id"),
                values,
            )

    def _faculty_selected(self):
        faculty = self._selected_item(
            self.faculty_table,
            self.faculties,
        )

        if faculty is None:
            return

        self.selected_faculty = faculty

        self.faculty_name.setText(
            str(
                faculty.get("name")
                or ""
            )
        )
        self.faculty_abbreviation.setText(
            str(
                faculty.get(
                    "abbreviation"
                )
                or ""
            )
        )

        self.faculty_save.setText(
            "Save changes"
        )
        self.faculty_delete.show()
        self.faculty_status.hide()

    def _save_faculty(self):
        name = (
            self.faculty_name
            .text()
            .strip()
        )
        abbreviation = (
            self.faculty_abbreviation
            .text()
            .strip()
        )

        if not name or not abbreviation:
            self._show_status(
                self.faculty_status,
                "Name and abbreviation are required.",
                True,
            )
            return

        payload = {
            "name": name,
            "abbreviation": abbreviation,
        }

        try:
            if self.selected_faculty:
                self.api_client.patch(
                    (
                        "/academic/faculties/"
                        f"{self.selected_faculty['id']}/"
                    ),
                    payload,
                )
            else:
                self.api_client.post(
                    "/academic/faculties/",
                    payload,
                )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_status(
                self.faculty_status,
                str(error),
                True,
            )
            return

        self._clear_faculty()
        self.refresh()

    def _delete_faculty(self):
        self._delete_selected(
            self.selected_faculty,
            "faculty",
            "/academic/faculties/",
            self.faculty_status,
            self._clear_faculty,
        )

    def _clear_faculty(self):
        self.selected_faculty = None
        self.faculty_table.clearSelection()

        self.faculty_name.clear()
        self.faculty_abbreviation.clear()

        self.faculty_save.setText(
            "Create faculty"
        )
        self.faculty_delete.hide()
        self.faculty_status.hide()

    # =====================================================
    # DEPARTMENT CRUD
    # =====================================================

    def _render_departments(self):
        self.department_table.setRowCount(
            len(self.departments)
        )

        for row, department in enumerate(
            self.departments
        ):
            values = [
                department.get("name")
                or "Department",
                department.get(
                    "abbreviation"
                )
                or "—",
                self._department_faculty_name(
                    department
                ),
            ]

            self._set_row(
                self.department_table,
                row,
                department.get("id"),
                values,
            )

    def _department_selected(self):
        department = self._selected_item(
            self.department_table,
            self.departments,
        )

        if department is None:
            return

        self.selected_department = (
            department
        )

        self.department_name.setText(
            str(
                department.get("name")
                or ""
            )
        )
        self.department_abbreviation.setText(
            str(
                department.get(
                    "abbreviation"
                )
                or ""
            )
        )

        self._set_combo_by_data(
            self.department_faculty,
            self._fk_id(
                department.get("faculty")
            )
            or department.get(
                "faculty_id"
            ),
        )

        self.department_save.setText(
            "Save changes"
        )
        self.department_delete.show()
        self.department_status.hide()

    def _save_department(self):
        name = (
            self.department_name
            .text()
            .strip()
        )
        abbreviation = (
            self.department_abbreviation
            .text()
            .strip()
        )
        faculty = (
            self.department_faculty
            .currentData()
        )

        if (
            not name
            or not abbreviation
            or faculty is None
        ):
            self._show_status(
                self.department_status,
                "Name, abbreviation and faculty are required.",
                True,
            )
            return

        payload = {
            "name": name,
            "abbreviation": abbreviation,
            "faculty": faculty,
        }

        try:
            if self.selected_department:
                self.api_client.patch(
                    (
                        "/academic/departments/"
                        f"{self.selected_department['id']}/"
                    ),
                    payload,
                )
            else:
                self.api_client.post(
                    "/academic/departments/",
                    payload,
                )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_status(
                self.department_status,
                str(error),
                True,
            )
            return

        self._clear_department()
        self.refresh()

    def _delete_department(self):
        self._delete_selected(
            self.selected_department,
            "department",
            "/academic/departments/",
            self.department_status,
            self._clear_department,
        )

    def _clear_department(self):
        self.selected_department = None
        self.department_table.clearSelection()

        self.department_name.clear()
        self.department_abbreviation.clear()

        if self.department_faculty.count():
            self.department_faculty.setCurrentIndex(
                0
            )

        self.department_save.setText(
            "Create department"
        )
        self.department_delete.hide()
        self.department_status.hide()

    # =====================================================
    # GROUP CRUD
    # =====================================================

    def _render_groups(self):
        self.group_table.setRowCount(
            len(self.groups)
        )

        for row, group in enumerate(
            self.groups
        ):
            values = [
                group.get("name")
                or "Group",
                self._group_department_name(
                    group
                ),
                group.get("course")
                or "—",
                group.get(
                    "admission_year"
                )
                or "—",
            ]

            self._set_row(
                self.group_table,
                row,
                group.get("id"),
                values,
            )

    def _group_selected(self):
        group = self._selected_item(
            self.group_table,
            self.groups,
        )

        if group is None:
            return

        self.selected_group = group

        self.group_name.setText(
            str(
                group.get("name")
                or ""
            )
        )

        self._set_combo_by_data(
            self.group_department,
            self._fk_id(
                group.get("department")
            )
            or group.get(
                "department_id"
            ),
        )

        self.group_course.setValue(
            int(
                group.get("course")
                or 1
            )
        )

        self.group_admission_year.setValue(
            int(
                group.get(
                    "admission_year"
                )
                or 2026
            )
        )

        self.group_save.setText(
            "Save changes"
        )
        self.group_delete.show()
        self.group_status.hide()

    def _save_group(self):
        name = (
            self.group_name
            .text()
            .strip()
        )
        department = (
            self.group_department
            .currentData()
        )

        if not name or department is None:
            self._show_status(
                self.group_status,
                "Group name and department are required.",
                True,
            )
            return

        payload = {
            "name": name,
            "department": department,
            "course":
                self.group_course.value(),
            "admission_year":
                self.group_admission_year.value(),
        }

        try:
            if self.selected_group:
                self.api_client.patch(
                    (
                        "/academic/groups/"
                        f"{self.selected_group['id']}/"
                    ),
                    payload,
                )
            else:
                self.api_client.post(
                    "/academic/groups/",
                    payload,
                )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_status(
                self.group_status,
                str(error),
                True,
            )
            return

        self._clear_group()
        self.refresh()

    def _delete_group(self):
        self._delete_selected(
            self.selected_group,
            "student group",
            "/academic/groups/",
            self.group_status,
            self._clear_group,
        )

    def _clear_group(self):
        self.selected_group = None
        self.group_table.clearSelection()

        self.group_name.clear()

        if self.group_department.count():
            self.group_department.setCurrentIndex(
                0
            )

        self.group_course.setValue(1)
        self.group_admission_year.setValue(
            2026
        )

        self.group_save.setText(
            "Create group"
        )
        self.group_delete.hide()
        self.group_status.hide()

    # =====================================================
    # COMMON HELPERS
    # =====================================================

    @staticmethod
    def _table_panel(
        title_text,
        headers,
    ):
        panel = QFrame()
        panel.setObjectName(
            "managerPanel"
        )

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(
            18,
            16,
            18,
            18,
        )
        layout.setSpacing(12)

        title = QLabel(
            title_text
        )
        title.setObjectName(
            "managerSectionTitle"
        )
        layout.addWidget(title)

        table = QTableWidget(
            0,
            len(headers),
        )
        table.setObjectName(
            "managerTable"
        )
        table.setHorizontalHeaderLabels(
            headers
        )
        table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        table.verticalHeader().setVisible(
            False
        )

        header = table.horizontalHeader()

        for column in range(
            len(headers)
        ):
            header.setSectionResizeMode(
                column,
                (
                    QHeaderView.ResizeMode.Stretch
                    if column == 0
                    else QHeaderView.ResizeMode.ResizeToContents
                ),
            )

        layout.addWidget(table)

        return panel, table

    @staticmethod
    def _editor_base(
        mode_text,
        title_text,
        subtitle_text,
    ):
        panel = QFrame()
        panel.setObjectName(
            "managerEditorPanel"
        )
        panel.setMinimumWidth(330)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(
            20,
            18,
            20,
            20,
        )
        layout.setSpacing(11)

        mode = QLabel(
            f"NEW {mode_text}"
        )
        mode.setObjectName(
            "managerEditorMode"
        )

        title = QLabel(
            title_text
        )
        title.setObjectName(
            "managerEditorTitle"
        )

        subtitle = QLabel(
            subtitle_text
        )
        subtitle.setObjectName(
            "managerEditorText"
        )
        subtitle.setWordWrap(
            True
        )

        layout.addWidget(mode)
        layout.addWidget(title)
        layout.addWidget(subtitle)

        line = QFrame()
        line.setObjectName(
            "managerSeparator"
        )
        line.setFixedHeight(1)
        layout.addWidget(line)

        return panel, layout

    @staticmethod
    def _editor_scroll(
        widget,
    ):
        scroll = QScrollArea()
        scroll.setObjectName(
            "managerEditorScroll"
        )
        scroll.setWidgetResizable(
            True
        )
        scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        scroll.setWidget(widget)

        return scroll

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
    def _status_label(
        layout,
    ):
        label = QLabel()
        label.setObjectName(
            "managerStatusMessage"
        )
        label.setWordWrap(True)
        label.hide()
        layout.addWidget(label)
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

    @staticmethod
    def _set_row(
        table,
        row,
        item_id,
        values,
    ):
        for column, value in enumerate(
            values
        ):
            item = QTableWidgetItem(
                str(value)
            )
            item.setData(
                Qt.ItemDataRole.UserRole,
                item_id,
            )

            if column > 0:
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

            table.setItem(
                row,
                column,
                item,
            )

    @staticmethod
    def _selected_item(
        table,
        items,
    ):
        row = table.currentRow()

        if row < 0:
            return None

        cell = table.item(
            row,
            0,
        )

        if cell is None:
            return None

        item_id = cell.data(
            Qt.ItemDataRole.UserRole
        )

        return next(
            (
                item
                for item in items
                if item.get("id")
                == item_id
            ),
            None,
        )

    @staticmethod
    def _fill_combo(
        combo,
        items,
        label_getter,
    ):
        current = combo.currentData()

        combo.blockSignals(True)
        combo.clear()

        for item in items:
            item_id = item.get("id")

            if item_id is None:
                continue

            combo.addItem(
                label_getter(item),
                item_id,
            )

        index = combo.findData(
            current
        )

        if index >= 0:
            combo.setCurrentIndex(
                index
            )

        combo.blockSignals(False)

    @staticmethod
    def _set_combo_by_data(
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
    def _fk_id(
        value,
    ):
        if isinstance(
            value,
            dict,
        ):
            return value.get("id")

        return value

    def _delete_selected(
        self,
        selected,
        entity_name,
        endpoint,
        status_label,
        clear_callback,
    ):
        if not selected:
            return

        answer = QMessageBox.question(
            self,
            f"Delete {entity_name}",
            (
                f"Delete {selected.get('name', entity_name)}?\n\n"
                "Deletion may be rejected if other academic data depends on it."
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
                    endpoint
                    + str(
                        selected["id"]
                    )
                    + "/"
                )
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_status(
                status_label,
                str(error),
                True,
            )
            return

        clear_callback()
        self.refresh()

    @staticmethod
    def _show_status(
        label,
        text,
        error,
    ):
        label.setText(text)

        label.setProperty(
            "status",
            (
                "error"
                if error
                else "success"
            ),
        )

        label.style().unpolish(
            label
        )
        label.style().polish(
            label
        )
        label.show()

    @staticmethod
    def _faculty_label(
        faculty,
    ):
        abbreviation = (
            faculty.get(
                "abbreviation"
            )
        )
        name = (
            faculty.get("name")
            or "Faculty"
        )

        if abbreviation:
            return (
                f"{abbreviation} • {name}"
            )

        return str(name)

    @staticmethod
    def _department_label(
        department,
    ):
        abbreviation = (
            department.get(
                "abbreviation"
            )
        )
        name = (
            department.get("name")
            or "Department"
        )

        if abbreviation:
            return (
                f"{abbreviation} • {name}"
            )

        return str(name)

    @staticmethod
    def _department_faculty_name(
        department,
    ):
        direct = department.get(
            "faculty_name"
        )

        if direct:
            return str(direct)

        faculty = department.get(
            "faculty"
        )

        if isinstance(
            faculty,
            dict,
        ):
            return str(
                faculty.get("name")
                or "—"
            )

        return "—"

    @staticmethod
    def _group_department_name(
        group,
    ):
        direct = group.get(
            "department_name"
        )

        if direct:
            return str(direct)

        department = group.get(
            "department"
        )

        if isinstance(
            department,
            dict,
        ):
            return str(
                department.get("name")
                or "—"
            )

        return "—"

    def set_profile(
        self,
        profile,
    ):
        self.profile = profile

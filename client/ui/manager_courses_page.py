from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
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


class ManagerCoursesPage(QWidget):
    """CRUD for courses and course offerings."""

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.courses = []
        self.offerings = []
        self.departments = []
        self.groups = []
        self.teachers = []

        self.selected_course = None
        self.selected_offering = None

        self.setObjectName("managerCoursesPage")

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

        title = QLabel("Courses & offerings")
        title.setObjectName("managerPageTitle")

        subtitle = QLabel(
            "Manage academic courses and assign teachers to student groups."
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

        self.tabs = QTabWidget()
        self.tabs.setObjectName("managerTabs")

        self.tabs.addTab(
            self._build_courses_tab(),
            "Courses",
        )
        self.tabs.addTab(
            self._build_offerings_tab(),
            "Course offerings",
        )

        root.addWidget(self.tabs, 1)

        self.error_label = QLabel()
        self.error_label.setObjectName("managerError")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        root.addWidget(self.error_label)

    # =====================================================
    # COURSES TAB
    # =====================================================

    def _build_courses_tab(self):
        page = QWidget()
        page.setObjectName("managerTabPage")

        layout = QHBoxLayout(page)
        layout.setContentsMargins(0, 14, 0, 0)
        layout.setSpacing(16)

        panel = QFrame()
        panel.setObjectName("managerPanel")

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(18, 16, 18, 18)
        panel_layout.setSpacing(12)

        top = QHBoxLayout()

        title = QLabel("Course catalog")
        title.setObjectName("managerSectionTitle")

        self.course_count = QLabel("0 courses")
        self.course_count.setObjectName("managerCount")

        top.addWidget(title)
        top.addStretch()
        top.addWidget(self.course_count)

        panel_layout.addLayout(top)

        self.course_table = QTableWidget(0, 5)
        self.course_table.setObjectName("managerTable")
        self.course_table.setHorizontalHeaderLabels(
            ["Code", "Course", "Department", "Credits", "Status"]
        )
        self._configure_table(self.course_table)
        self.course_table.itemSelectionChanged.connect(
            self._course_selected
        )

        course_header = self.course_table.horizontalHeader()
        course_header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        course_header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch,
        )
        course_header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.Stretch,
        )
        course_header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        course_header.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        panel_layout.addWidget(self.course_table)

        layout.addWidget(panel, 7)
        layout.addWidget(
            self._scroll_form(
                self._build_course_form()
            ),
            4,
        )

        return page

    def _build_course_form(self):
        panel = QFrame()
        panel.setObjectName("managerEditorPanel")
        panel.setMinimumWidth(330)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(11)

        self.course_mode = QLabel("NEW COURSE")
        self.course_mode.setObjectName("managerEditorMode")

        title = QLabel("Course editor")
        title.setObjectName("managerEditorTitle")

        subtitle = QLabel(
            "Create a course or select an existing row to edit it."
        )
        subtitle.setObjectName("managerEditorText")
        subtitle.setWordWrap(True)

        layout.addWidget(self.course_mode)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self._separator())

        layout.addWidget(self._field_label("Code"))
        self.course_code = QLineEdit()
        self.course_code.setObjectName("managerLineEdit")
        self.course_code.setPlaceholderText("e.g. SE201")
        layout.addWidget(self.course_code)

        layout.addWidget(self._field_label("Name"))
        self.course_name = QLineEdit()
        self.course_name.setObjectName("managerLineEdit")
        self.course_name.setPlaceholderText("Course name")
        layout.addWidget(self.course_name)

        layout.addWidget(self._field_label("Department"))
        self.course_department = QComboBox()
        self.course_department.setObjectName("managerCombo")
        layout.addWidget(self.course_department)

        layout.addWidget(self._field_label("Credits"))
        self.course_credits = QDoubleSpinBox()
        self.course_credits.setObjectName("managerSpin")
        self.course_credits.setRange(0.5, 30.0)
        self.course_credits.setDecimals(1)
        self.course_credits.setSingleStep(0.5)
        self.course_credits.setValue(3.0)
        layout.addWidget(self.course_credits)

        self.course_active = QCheckBox("Active course")
        self.course_active.setObjectName("managerCheck")
        self.course_active.setChecked(True)
        layout.addWidget(self.course_active)

        self.course_form_error = QLabel()
        self.course_form_error.setObjectName("managerFormError")
        self.course_form_error.setWordWrap(True)
        self.course_form_error.hide()
        layout.addWidget(self.course_form_error)

        actions = QHBoxLayout()

        clear_button = QPushButton("Clear")
        clear_button.setObjectName("managerSecondaryButton")
        clear_button.clicked.connect(
            self._clear_course_form
        )

        self.course_delete = QPushButton("Delete")
        self.course_delete.setObjectName("managerDangerButton")
        self.course_delete.clicked.connect(
            self._delete_course
        )
        self.course_delete.hide()

        self.course_save = QPushButton("Create course")
        self.course_save.setObjectName("managerPrimaryButton")
        self.course_save.clicked.connect(
            self._save_course
        )

        actions.addWidget(clear_button)
        actions.addWidget(self.course_delete)
        actions.addStretch()
        actions.addWidget(self.course_save)

        layout.addLayout(actions)
        layout.addStretch()

        return panel

    # =====================================================
    # OFFERINGS TAB
    # =====================================================

    def _build_offerings_tab(self):
        page = QWidget()
        page.setObjectName("managerTabPage")

        layout = QHBoxLayout(page)
        layout.setContentsMargins(0, 14, 0, 0)
        layout.setSpacing(16)

        panel = QFrame()
        panel.setObjectName("managerPanel")

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(18, 16, 18, 18)
        panel_layout.setSpacing(12)

        top = QHBoxLayout()

        title = QLabel("Course offerings")
        title.setObjectName("managerSectionTitle")

        self.offering_count = QLabel("0 offerings")
        self.offering_count.setObjectName("managerCount")

        top.addWidget(title)
        top.addStretch()
        top.addWidget(self.offering_count)

        panel_layout.addLayout(top)

        self.offering_table = QTableWidget(0, 6)
        self.offering_table.setObjectName("managerTable")
        self.offering_table.setHorizontalHeaderLabels(
            [
                "Course",
                "Group",
                "Teacher",
                "Semester",
                "Academic year",
                "Status",
            ]
        )
        self._configure_table(self.offering_table)
        self.offering_table.itemSelectionChanged.connect(
            self._offering_selected
        )

        offering_header = self.offering_table.horizontalHeader()
        offering_header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch,
        )
        offering_header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        offering_header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.Stretch,
        )
        offering_header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        offering_header.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        offering_header.setSectionResizeMode(
            5,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        panel_layout.addWidget(self.offering_table)

        layout.addWidget(panel, 7)
        layout.addWidget(
            self._scroll_form(
                self._build_offering_form()
            ),
            4,
        )

        return page

    def _build_offering_form(self):
        panel = QFrame()
        panel.setObjectName("managerEditorPanel")
        panel.setMinimumWidth(330)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(11)

        self.offering_mode = QLabel("NEW OFFERING")
        self.offering_mode.setObjectName("managerEditorMode")

        title = QLabel("Offering editor")
        title.setObjectName("managerEditorTitle")

        subtitle = QLabel(
            "Connect a course, teacher and student group for an academic period."
        )
        subtitle.setObjectName("managerEditorText")
        subtitle.setWordWrap(True)

        layout.addWidget(self.offering_mode)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self._separator())

        layout.addWidget(self._field_label("Course"))
        self.offering_course = QComboBox()
        self.offering_course.setObjectName("managerCombo")
        layout.addWidget(self.offering_course)

        layout.addWidget(self._field_label("Teacher"))
        self.offering_teacher = QComboBox()
        self.offering_teacher.setObjectName("managerCombo")
        layout.addWidget(self.offering_teacher)

        layout.addWidget(self._field_label("Student group"))
        self.offering_group = QComboBox()
        self.offering_group.setObjectName("managerCombo")
        layout.addWidget(self.offering_group)

        layout.addWidget(self._field_label("Semester"))
        self.offering_semester = QSpinBox()
        self.offering_semester.setObjectName("managerSpin")
        self.offering_semester.setRange(1, 8)
        self.offering_semester.setValue(1)
        layout.addWidget(self.offering_semester)

        layout.addWidget(self._field_label("Academic year"))
        self.offering_year = QLineEdit()
        self.offering_year.setObjectName("managerLineEdit")
        self.offering_year.setPlaceholderText("2026/2027")
        layout.addWidget(self.offering_year)

        self.offering_active = QCheckBox("Active offering")
        self.offering_active.setObjectName("managerCheck")
        self.offering_active.setChecked(True)
        layout.addWidget(self.offering_active)

        self.offering_form_error = QLabel()
        self.offering_form_error.setObjectName("managerFormError")
        self.offering_form_error.setWordWrap(True)
        self.offering_form_error.hide()
        layout.addWidget(self.offering_form_error)

        actions = QHBoxLayout()

        clear_button = QPushButton("Clear")
        clear_button.setObjectName("managerSecondaryButton")
        clear_button.clicked.connect(
            self._clear_offering_form
        )

        self.offering_delete = QPushButton("Delete")
        self.offering_delete.setObjectName("managerDangerButton")
        self.offering_delete.clicked.connect(
            self._delete_offering
        )
        self.offering_delete.hide()

        self.offering_save = QPushButton("Create offering")
        self.offering_save.setObjectName("managerPrimaryButton")
        self.offering_save.clicked.connect(
            self._save_offering
        )

        actions.addWidget(clear_button)
        actions.addWidget(self.offering_delete)
        actions.addStretch()
        actions.addWidget(self.offering_save)

        layout.addLayout(actions)
        layout.addStretch()

        return panel

    # =====================================================
    # DATA
    # =====================================================

    def refresh(self):
        self.error_label.hide()

        errors = []

        self.courses = self._load(
            "/course/courses/",
            errors,
        )
        self.offerings = self._load(
            "/course/offerings/",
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
        self.teachers = self._load(
            "/user/users/",
            errors,
            params={
                "role": "teacher",
                "page_size": 100,
            },
        )

        self._populate_reference_data()
        self._render_courses()
        self._render_offerings()

        if errors:
            self.error_label.setText(" • ".join(errors))
            self.error_label.show()

    def _load(self, endpoint, errors, params=None):
        try:
            data = self.api_client.get(
                endpoint,
                params=params or {"page_size": 100},
            )
            return self._results(data)
        except (ConnectionError, ValueError) as error:
            errors.append(str(error))
            return []

    def _populate_reference_data(self):
        self._fill_combo(
            self.course_department,
            self.departments,
            self._department_label,
            lambda item: item.get("id"),
        )

        self._fill_combo(
            self.offering_course,
            self.courses,
            self._course_label,
            lambda item: item.get("id"),
        )

        self._fill_combo(
            self.offering_group,
            self.groups,
            self._group_label,
            lambda item: item.get("id"),
        )

        teacher_rows = [
            item
            for item in self.teachers
            if item.get("teacher_profile_id") is not None
        ]

        self._fill_combo(
            self.offering_teacher,
            teacher_rows,
            self._teacher_label,
            lambda item: item.get("teacher_profile_id"),
        )

    # =====================================================
    # COURSE CRUD
    # =====================================================

    def _render_courses(self):
        self.course_table.setRowCount(len(self.courses))

        for row, course in enumerate(self.courses):
            values = [
                course.get("code") or "—",
                course.get("name") or "Course",
                self._course_department_name(course),
                self._format_number(course.get("credits")),
                "Active" if course.get("is_active", True) else "Inactive",
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setData(
                    Qt.ItemDataRole.UserRole,
                    course.get("id"),
                )

                if column in (0, 3, 4):
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self.course_table.setItem(
                    row,
                    column,
                    item,
                )

        self.course_count.setText(
            f"{len(self.courses)} courses"
        )

    def _course_selected(self):
        row = self.course_table.currentRow()
        if row < 0:
            return

        course_id = self._row_id(
            self.course_table,
            row,
        )
        course = self._find_by_id(
            self.courses,
            course_id,
        )
        if course is None:
            return

        self.selected_course = course

        self.course_mode.setText("EDIT COURSE")
        self.course_save.setText("Save changes")
        self.course_delete.show()

        self.course_code.setText(
            str(course.get("code") or "")
        )
        self.course_name.setText(
            str(course.get("name") or "")
        )

        department_id = self._fk_id(
            course.get("department")
        )
        self._set_combo_by_data(
            self.course_department,
            department_id,
        )

        try:
            credits = float(course.get("credits") or 0)
        except (TypeError, ValueError):
            credits = 0

        self.course_credits.setValue(
            max(0.5, credits)
        )
        self.course_active.setChecked(
            bool(course.get("is_active", True))
        )

    def _save_course(self):
        self.course_form_error.hide()

        code = self.course_code.text().strip()
        name = self.course_name.text().strip()
        department = self.course_department.currentData()

        if not code or not name or department is None:
            self._form_error(
                self.course_form_error,
                "Code, name and department are required.",
            )
            return

        payload = {
            "code": code,
            "name": name,
            "department": department,
            "credits": self.course_credits.value(),
            "is_active": self.course_active.isChecked(),
        }

        try:
            if self.selected_course:
                self.api_client.patch(
                    f"/course/courses/{self.selected_course['id']}/",
                    payload,
                )
            else:
                self.api_client.post(
                    "/course/courses/",
                    payload,
                )
        except (ConnectionError, ValueError) as error:
            self._form_error(
                self.course_form_error,
                str(error),
            )
            return

        self._clear_course_form()
        self.refresh()

    def _delete_course(self):
        if not self.selected_course:
            return

        answer = QMessageBox.question(
            self,
            "Delete course",
            (
                f"Delete {self.selected_course.get('name', 'this course')}?\n\n"
                "The server may reject deletion if academic data depends on it."
            ),
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.api_client.delete(
                f"/course/courses/{self.selected_course['id']}/"
            )
        except (ConnectionError, ValueError) as error:
            self._form_error(
                self.course_form_error,
                str(error),
            )
            return

        self._clear_course_form()
        self.refresh()

    def _clear_course_form(self):
        self.selected_course = None
        self.course_table.clearSelection()

        self.course_mode.setText("NEW COURSE")
        self.course_save.setText("Create course")
        self.course_delete.hide()
        self.course_form_error.hide()

        self.course_code.clear()
        self.course_name.clear()
        if self.course_department.count():
            self.course_department.setCurrentIndex(0)

        self.course_credits.setValue(3.0)
        self.course_active.setChecked(True)

    # =====================================================
    # OFFERING CRUD
    # =====================================================

    def _render_offerings(self):
        self.offering_table.setRowCount(
            len(self.offerings)
        )

        for row, offering in enumerate(self.offerings):
            values = [
                self._offering_course_name(offering),
                self._offering_group_name(offering),
                self._offering_teacher_name(offering),
                offering.get("semester") or "—",
                offering.get("academic_year") or "—",
                "Active" if offering.get("is_active", True) else "Inactive",
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setData(
                    Qt.ItemDataRole.UserRole,
                    offering.get("id"),
                )

                if column in (1, 3, 4, 5):
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self.offering_table.setItem(
                    row,
                    column,
                    item,
                )

        self.offering_count.setText(
            f"{len(self.offerings)} offerings"
        )

    def _offering_selected(self):
        row = self.offering_table.currentRow()
        if row < 0:
            return

        offering_id = self._row_id(
            self.offering_table,
            row,
        )
        offering = self._find_by_id(
            self.offerings,
            offering_id,
        )
        if offering is None:
            return

        self.selected_offering = offering

        self.offering_mode.setText("EDIT OFFERING")
        self.offering_save.setText("Save changes")
        self.offering_delete.show()

        self._set_combo_by_data(
            self.offering_course,
            self._fk_id(
                offering.get("course")
            )
            or offering.get("course_id"),
        )
        self._set_combo_by_data(
            self.offering_teacher,
            self._fk_id(
                offering.get("teacher")
            )
            or offering.get("teacher_id"),
        )
        self._set_combo_by_data(
            self.offering_group,
            self._fk_id(
                offering.get("group")
            )
            or offering.get("group_id"),
        )

        self.offering_semester.setValue(
            int(offering.get("semester") or 1)
        )
        self.offering_year.setText(
            str(offering.get("academic_year") or "")
        )
        self.offering_active.setChecked(
            bool(offering.get("is_active", True))
        )

    def _save_offering(self):
        self.offering_form_error.hide()

        course = self.offering_course.currentData()
        teacher = self.offering_teacher.currentData()
        group = self.offering_group.currentData()
        year = self.offering_year.text().strip()

        if (
            course is None
            or teacher is None
            or group is None
            or not year
        ):
            self._form_error(
                self.offering_form_error,
                "Course, teacher, group and academic year are required.",
            )
            return

        payload = {
            "course": course,
            "teacher": teacher,
            "group": group,
            "semester": self.offering_semester.value(),
            "academic_year": year,
            "is_active": self.offering_active.isChecked(),
        }

        try:
            if self.selected_offering:
                self.api_client.patch(
                    f"/course/offerings/{self.selected_offering['id']}/",
                    payload,
                )
            else:
                self.api_client.post(
                    "/course/offerings/",
                    payload,
                )
        except (ConnectionError, ValueError) as error:
            self._form_error(
                self.offering_form_error,
                str(error),
            )
            return

        self._clear_offering_form()
        self.refresh()

    def _delete_offering(self):
        if not self.selected_offering:
            return

        answer = QMessageBox.question(
            self,
            "Delete course offering",
            "Delete this course offering?",
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.api_client.delete(
                f"/course/offerings/{self.selected_offering['id']}/"
            )
        except (ConnectionError, ValueError) as error:
            self._form_error(
                self.offering_form_error,
                str(error),
            )
            return

        self._clear_offering_form()
        self.refresh()

    def _clear_offering_form(self):
        self.selected_offering = None
        self.offering_table.clearSelection()

        self.offering_mode.setText("NEW OFFERING")
        self.offering_save.setText("Create offering")
        self.offering_delete.hide()
        self.offering_form_error.hide()

        for combo in (
            self.offering_course,
            self.offering_teacher,
            self.offering_group,
        ):
            if combo.count():
                combo.setCurrentIndex(0)

        self.offering_semester.setValue(1)
        self.offering_year.clear()
        self.offering_active.setChecked(True)

    # =====================================================
    # HELPERS
    # =====================================================

    def _configure_table(self, table):
        table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        table.verticalHeader().setVisible(False)

    @staticmethod
    def _scroll_form(widget):
        scroll = QScrollArea()
        scroll.setObjectName("managerEditorScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        scroll.setWidget(widget)
        return scroll

    @staticmethod
    def _field_label(text):
        label = QLabel(text)
        label.setObjectName("managerFieldLabel")
        return label

    @staticmethod
    def _separator():
        line = QFrame()
        line.setObjectName("managerSeparator")
        line.setFixedHeight(1)
        return line

    @staticmethod
    def _form_error(label, text):
        label.setText(text)
        label.show()

    @staticmethod
    def _results(data):
        if isinstance(data, dict):
            return data.get("results", [])
        if isinstance(data, list):
            return data
        return []

    @staticmethod
    def _fill_combo(combo, items, label_getter, id_getter):
        current = combo.currentData()

        combo.blockSignals(True)
        combo.clear()

        for item in items:
            item_id = id_getter(item)
            if item_id is None:
                continue
            combo.addItem(
                label_getter(item),
                item_id,
            )

        index = combo.findData(current)
        if index >= 0:
            combo.setCurrentIndex(index)

        combo.blockSignals(False)

    @staticmethod
    def _set_combo_by_data(combo, value):
        index = combo.findData(value)
        if index >= 0:
            combo.setCurrentIndex(index)

    @staticmethod
    def _row_id(table, row):
        item = table.item(row, 0)
        return (
            item.data(Qt.ItemDataRole.UserRole)
            if item is not None
            else None
        )

    @staticmethod
    def _find_by_id(items, item_id):
        for item in items:
            if item.get("id") == item_id:
                return item
        return None

    @staticmethod
    def _fk_id(value):
        if isinstance(value, dict):
            return value.get("id")
        return value

    @staticmethod
    def _format_number(value):
        try:
            number = float(value)
        except (TypeError, ValueError):
            return "—"

        if number.is_integer():
            return str(int(number))
        return f"{number:.1f}"

    @staticmethod
    def _department_label(item):
        abbreviation = item.get("abbreviation")
        name = item.get("name") or "Department"
        return (
            f"{abbreviation} • {name}"
            if abbreviation
            else str(name)
        )

    @staticmethod
    def _group_label(item):
        return str(item.get("name") or "Group")

    @staticmethod
    def _course_label(item):
        code = item.get("code")
        name = item.get("name") or "Course"
        return f"{code} • {name}" if code else str(name)

    @staticmethod
    def _teacher_label(item):
        name = (
            f"{item.get('first_name', '')} "
            f"{item.get('last_name', '')}"
        ).strip()
        title = item.get("teacher_academic_title")
        return f"{name} • {title}" if title else (name or item.get("email", "Teacher"))

    @staticmethod
    def _course_department_name(course):
        direct = course.get("department_name")
        if direct:
            return str(direct)

        department = course.get("department")
        if isinstance(department, dict):
            return str(department.get("name") or "—")

        return "—"

    @staticmethod
    def _offering_course_name(offering):
        direct = offering.get("course_name")
        if direct:
            return str(direct)

        course = offering.get("course")
        if isinstance(course, dict):
            return str(course.get("name") or "Course")

        return "Course"

    @staticmethod
    def _offering_group_name(offering):
        direct = offering.get("group_name")
        if direct:
            return str(direct)

        group = offering.get("group")
        if isinstance(group, dict):
            return str(group.get("name") or "—")

        return "—"

    @staticmethod
    def _offering_teacher_name(offering):
        direct = offering.get("teacher_name")
        if direct:
            return str(direct)

        teacher = offering.get("teacher")
        if isinstance(teacher, dict):
            user = teacher.get("user")
            if isinstance(user, dict):
                name = (
                    f"{user.get('first_name', '')} "
                    f"{user.get('last_name', '')}"
                ).strip()
                if name:
                    return name

            name = teacher.get("full_name")
            if name:
                return str(name)

        return "—"

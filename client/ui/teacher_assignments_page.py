from datetime import date, datetime

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QLayout,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class TeacherAssignmentsPage(QWidget):
    """Create, edit and delete assignments for the current teacher."""

    ASSIGNMENT_TYPES = [
        ("Laboratory", "lab"),
        ("Practice", "practice"),
        ("Test", "test"),
        ("Module", "module"),
        ("Exam", "exam"),
        ("Other", "other"),
    ]

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.assignments = []
        self.offerings = []
        self.editing_assignment_id = None

        self.setObjectName("teacherAssignmentsPage")

        self._build_ui()
        self.refresh()

    # =====================================================
    # UI
    # =====================================================

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 26, 30, 30)
        root.setSpacing(18)

        # Header
        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(4)

        title = QLabel("Assignments")
        title.setObjectName("teacherAssignmentsTitle")

        subtitle = QLabel(
            "Create and manage assignments for the courses and groups assigned to you."
        )
        subtitle.setObjectName("teacherAssignmentsSubtitle")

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
        self.upcoming_value = QLabel("0")
        self.courses_value = QLabel("0")

        stats.addWidget(
            self._stat_card(
                "ASSIGNMENTS",
                self.total_value,
                "Created assessments",
                accent=True,
            ),
            0,
            0,
        )
        stats.addWidget(
            self._stat_card(
                "UPCOMING",
                self.upcoming_value,
                "Deadlines ahead",
            ),
            0,
            1,
        )
        stats.addWidget(
            self._stat_card(
                "COURSES",
                self.courses_value,
                "Courses with assignments",
            ),
            0,
            2,
        )

        for column in range(3):
            stats.setColumnStretch(column, 1)

        root.addLayout(stats)

        # Main content
        content = QHBoxLayout()
        content.setSpacing(18)

        content.addWidget(self._create_list_panel(), 7)

        # The assignment form lives inside its own scroll area.
        # This prevents the fields from being vertically compressed
        # when the main window becomes shorter.
        form_scroll = QScrollArea()
        form_scroll.setObjectName("teacherAssignmentFormScroll")
        form_scroll.setWidgetResizable(True)
        form_scroll.setFrameShape(QFrame.Shape.NoFrame)
        form_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        form_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        form_scroll.setMinimumWidth(320)
        form_scroll.setMaximumWidth(500)
        form_scroll.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Expanding,
        )
        form_scroll.setWidget(self._create_form_panel())

        content.addWidget(form_scroll, 4)

        root.addLayout(content, 1)

        self.status_label = QLabel()
        self.status_label.setObjectName("teacherAssignmentsStatus")
        self.status_label.setWordWrap(True)
        self.status_label.hide()
        root.addWidget(self.status_label)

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

        description_label = QLabel(description)
        description_label.setObjectName("teacherStatDescription")

        layout.addWidget(caption)
        layout.addStretch()
        layout.addWidget(value_label)
        layout.addWidget(description_label)

        return card

    def _create_list_panel(self):
        panel = QFrame()
        panel.setObjectName("teacherAssignmentsListPanel")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(12)

        top = QHBoxLayout()

        title = QLabel("Assignment list")
        title.setObjectName("teacherAssignmentsSectionTitle")

        self.count_label = QLabel("0 assignments")
        self.count_label.setObjectName("teacherAssignmentsCount")

        top.addWidget(title)
        top.addStretch()
        top.addWidget(self.count_label)

        layout.addLayout(top)

        filters = QFrame()
        filters.setObjectName("teacherAssignmentsFilterBar")

        filter_layout = QHBoxLayout(filters)
        filter_layout.setContentsMargins(12, 9, 12, 9)
        filter_layout.setSpacing(10)

        filter_caption = QLabel("Course:")
        filter_caption.setObjectName("teacherAssignmentsFieldLabel")

        self.filter_combo = QComboBox()
        self.filter_combo.setObjectName("teacherAssignmentsCombo")
        self.filter_combo.setMinimumWidth(250)
        self.filter_combo.currentIndexChanged.connect(self._render_assignments)

        filter_layout.addWidget(filter_caption)
        filter_layout.addWidget(self.filter_combo)
        filter_layout.addStretch()

        layout.addWidget(filters)

        self.scroll = QScrollArea()
        self.scroll.setObjectName("teacherAssignmentsScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.list_content = QWidget()
        self.list_content.setObjectName("teacherAssignmentsContent")

        self.list_layout = QVBoxLayout(self.list_content)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(10)
        self.list_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll.setWidget(self.list_content)
        layout.addWidget(self.scroll, 1)

        return panel

    def _create_form_panel(self):
        panel = QFrame()
        panel.setObjectName("teacherAssignmentFormPanel")
        panel.setMinimumWidth(300)
        panel.setMaximumWidth(480)
        panel.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(12)
        layout.setSizeConstraint(
            QLayout.SizeConstraint.SetMinimumSize
        )

        self.form_mode_label = QLabel("NEW ASSIGNMENT")
        self.form_mode_label.setObjectName("teacherAssignmentFormMode")

        self.form_title_label = QLabel("Create assignment")
        self.form_title_label.setObjectName("teacherAssignmentFormTitle")

        form_description = QLabel(
            "Add an assessment to one of your course offerings."
        )
        form_description.setObjectName("teacherAssignmentFormDescription")
        form_description.setWordWrap(True)

        layout.addWidget(self.form_mode_label)
        layout.addWidget(self.form_title_label)
        layout.addWidget(form_description)

        separator = QFrame()
        separator.setObjectName("teacherAssignmentSeparator")
        separator.setFixedHeight(1)
        layout.addWidget(separator)

        # Course offering
        layout.addWidget(self._field_label("Course offering"))
        self.offering_combo = QComboBox()
        self.offering_combo.setObjectName("teacherAssignmentsCombo")
        layout.addWidget(self.offering_combo)

        # Title
        layout.addWidget(self._field_label("Title"))
        self.title_input = QLineEdit()
        self.title_input.setObjectName("teacherAssignmentInput")
        self.title_input.setPlaceholderText("e.g. Laboratory Work 2")
        layout.addWidget(self.title_input)

        # Type + max score
        row = QHBoxLayout()
        row.setSpacing(10)

        type_column = QVBoxLayout()
        type_column.setSpacing(6)
        type_column.addWidget(self._field_label("Type"))

        self.type_combo = QComboBox()
        self.type_combo.setObjectName("teacherAssignmentsCombo")
        for label, value in self.ASSIGNMENT_TYPES:
            self.type_combo.addItem(label, value)

        # Laboratory is the default assignment type for a new form.
        self.type_combo.setCurrentIndex(0)
        type_column.addWidget(self.type_combo)

        score_column = QVBoxLayout()
        score_column.setSpacing(6)
        score_column.addWidget(self._field_label("Max score"))

        self.max_score_input = QDoubleSpinBox()
        self.max_score_input.setObjectName("teacherAssignmentScore")
        self.max_score_input.setRange(1.0, 1000.0)
        self.max_score_input.setDecimals(1)
        self.max_score_input.setValue(30.0)
        self.max_score_input.setSingleStep(1.0)
        score_column.addWidget(self.max_score_input)

        row.addLayout(type_column, 1)
        row.addLayout(score_column, 1)
        layout.addLayout(row)

        # Deadline
        layout.addWidget(self._field_label("Deadline"))
        self.due_date_input = QDateEdit()
        self.due_date_input.setObjectName("teacherAssignmentDate")
        self.due_date_input.setCalendarPopup(True)
        self.due_date_input.setDisplayFormat("dd.MM.yyyy")
        self.due_date_input.setDate(QDate.currentDate().addDays(7))
        layout.addWidget(self.due_date_input)

        # Description
        layout.addWidget(self._field_label("Description"))
        self.description_input = QPlainTextEdit()
        self.description_input.setObjectName("teacherAssignmentDescription")
        self.description_input.setPlaceholderText(
            "Instructions or short description for students..."
        )
        self.description_input.setMinimumHeight(85)
        self.description_input.setMaximumHeight(120)
        layout.addWidget(self.description_input)

        # No stretch here: on small window heights it caused the form
        # to squeeze fields together. The enclosing scroll area now
        # handles any missing vertical space.
        self.form_error_label = QLabel()
        self.form_error_label.setObjectName("teacherAssignmentFormError")
        self.form_error_label.setWordWrap(True)
        self.form_error_label.hide()
        layout.addWidget(self.form_error_label)

        actions = QHBoxLayout()
        actions.setSpacing(9)

        self.cancel_button = QPushButton("Cancel edit")
        self.cancel_button.setObjectName("teacherAssignmentSecondaryButton")
        self.cancel_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cancel_button.clicked.connect(self._reset_form)
        self.cancel_button.hide()

        self.save_button = QPushButton("Create assignment")
        self.save_button.setObjectName("teacherAssignmentPrimaryButton")
        self.save_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_button.clicked.connect(self._save_assignment)

        actions.addWidget(self.cancel_button)
        actions.addStretch()
        actions.addWidget(self.save_button)

        layout.addLayout(actions)

        return panel

    @staticmethod
    def _field_label(text):
        label = QLabel(text)
        label.setObjectName("teacherAssignmentsFieldLabel")
        return label

    # =====================================================
    # DATA
    # =====================================================

    def refresh(self):
        self._hide_status()
        self.form_error_label.hide()
        self.refresh_button.setEnabled(False)

        try:
            offerings_data = self.api_client.get(
                "/course/offerings/",
                params={"page_size": 100},
            )
            assignments_data = self.api_client.get(
                "/grades/assignments/",
                params={"page_size": 100},
            )

            self.offerings = self._results(offerings_data)
            self.assignments = self._results(assignments_data)

        except (ConnectionError, ValueError) as error:
            self.offerings = []
            self.assignments = []
            self._show_status(str(error), error=True)

        finally:
            self.refresh_button.setEnabled(True)

        self._populate_offering_controls()
        self._update_statistics()
        self._render_assignments()

    def _populate_offering_controls(self):
        selected_filter = self.filter_combo.currentData()
        selected_form = self.offering_combo.currentData()

        self.filter_combo.blockSignals(True)
        self.offering_combo.blockSignals(True)

        self.filter_combo.clear()
        self.filter_combo.addItem("All course offerings", None)

        self.offering_combo.clear()

        for offering in self.offerings:
            offering_id = self._offering_id(offering)
            if offering_id is None:
                continue

            label = self._offering_label(offering)
            self.filter_combo.addItem(label, offering_id)
            self.offering_combo.addItem(label, offering_id)

        if selected_filter is not None:
            index = self.filter_combo.findData(selected_filter)
            if index >= 0:
                self.filter_combo.setCurrentIndex(index)

        if selected_form is not None:
            index = self.offering_combo.findData(selected_form)
            if index >= 0:
                self.offering_combo.setCurrentIndex(index)

        self.filter_combo.blockSignals(False)
        self.offering_combo.blockSignals(False)

    def _update_statistics(self):
        today = date.today()

        upcoming = 0
        course_ids = set()

        for assignment in self.assignments:
            due = self._parse_date(assignment.get("due_date"))
            if due is not None and due >= today:
                upcoming += 1

            offering_id = self._assignment_offering_id(assignment)
            if offering_id is not None:
                course_ids.add(offering_id)

        self.total_value.setText(str(len(self.assignments)))
        self.upcoming_value.setText(str(upcoming))
        self.courses_value.setText(str(len(course_ids)))

    # =====================================================
    # LIST
    # =====================================================

    def _filtered_assignments(self):
        offering_id = self.filter_combo.currentData()

        if offering_id is None:
            return list(self.assignments)

        return [
            item
            for item in self.assignments
            if self._assignment_offering_id(item) == offering_id
        ]

    def _render_assignments(self):
        self._clear_layout(self.list_layout)

        items = self._filtered_assignments()
        items.sort(
            key=lambda item: str(item.get("due_date") or "9999-99-99")
        )

        count = len(items)
        self.count_label.setText(
            "1 assignment" if count == 1 else f"{count} assignments"
        )

        if not items:
            empty = QFrame()
            empty.setObjectName("teacherAssignmentsEmptyCard")

            layout = QVBoxLayout(empty)
            layout.setContentsMargins(18, 45, 18, 45)
            layout.setSpacing(5)

            title = QLabel("No assignments found")
            title.setObjectName("teacherAssignmentsEmptyTitle")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)

            text = QLabel(
                "Create the first assignment using the form on the right."
            )
            text.setObjectName("teacherAssignmentsEmptyText")
            text.setAlignment(Qt.AlignmentFlag.AlignCenter)
            text.setWordWrap(True)

            layout.addWidget(title)
            layout.addWidget(text)

            self.list_layout.addWidget(empty)
            return

        for assignment in items:
            self.list_layout.addWidget(self._assignment_card(assignment))

    def _assignment_card(self, assignment):
        card = QFrame()
        card.setObjectName("teacherAssignmentCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        top = QHBoxLayout()

        type_badge = QLabel(self._assignment_type_label(assignment).upper())
        type_badge.setObjectName("teacherAssignmentTypeBadge")

        due_badge = QLabel(self._due_badge_text(assignment.get("due_date")))
        due_badge.setObjectName(
            "teacherAssignmentOverdueBadge"
            if self._is_overdue(assignment.get("due_date"))
            else "teacherAssignmentDueBadge"
        )

        top.addWidget(type_badge)
        top.addStretch()
        top.addWidget(due_badge)

        layout.addLayout(top)

        title = QLabel(
            self._text(
                assignment,
                "title",
                "assignment_title",
                default="Assignment",
            )
        )
        title.setObjectName("teacherAssignmentCardTitle")
        title.setWordWrap(True)
        layout.addWidget(title)

        course = QLabel(self._assignment_course_line(assignment))
        course.setObjectName("teacherAssignmentCardCourse")
        course.setWordWrap(True)
        layout.addWidget(course)

        details = QHBoxLayout()
        details.setSpacing(18)

        score = QLabel(
            f"Max score  •  {self._max_score_text(assignment)}"
        )
        score.setObjectName("teacherAssignmentCardMeta")

        deadline = QLabel(
            f"Deadline  •  {self._format_date(assignment.get('due_date'))}"
        )
        deadline.setObjectName("teacherAssignmentCardMeta")

        details.addWidget(score)
        details.addWidget(deadline)
        details.addStretch()

        layout.addLayout(details)

        description_text = self._text(
            assignment,
            "description",
            default="No description provided.",
        )
        if len(description_text) > 180:
            description_text = description_text[:177] + "..."

        description = QLabel(description_text)
        description.setObjectName("teacherAssignmentCardDescription")
        description.setWordWrap(True)
        layout.addWidget(description)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        actions.addStretch()

        edit_button = QPushButton("Edit")
        edit_button.setObjectName("teacherAssignmentSecondaryButton")
        edit_button.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_button.clicked.connect(
            lambda checked=False, item=assignment: self._start_edit(item)
        )

        delete_button = QPushButton("Delete")
        delete_button.setObjectName("teacherAssignmentDeleteButton")
        delete_button.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_button.clicked.connect(
            lambda checked=False, item=assignment: self._delete_assignment(item)
        )

        actions.addWidget(edit_button)
        actions.addWidget(delete_button)

        layout.addLayout(actions)

        return card

    # =====================================================
    # CREATE / EDIT
    # =====================================================

    def _save_assignment(self):
        self.form_error_label.hide()

        offering_id = self.offering_combo.currentData()
        title = self.title_input.text().strip()
        assignment_type = self.type_combo.currentData() or "other"
        max_score = float(self.max_score_input.value())
        selected_date = self.due_date_input.date()

        # Store the deadline at the end of the selected local day instead of
        # midnight. Sending 00:00 with a timezone-aware backend can shift the
        # database value to the previous UTC date (for example 18 Dec -> 17 Dec
        # 22:00). 23:59 keeps the intended calendar date and gives students the
        # whole selected day to submit the assignment.
        due_local = datetime(
            selected_date.year(),
            selected_date.month(),
            selected_date.day(),
            23,
            59,
            0,
        ).astimezone()
        due_date = due_local.isoformat()

        description = self.description_input.toPlainText().strip()

        if offering_id is None:
            self._form_error("Choose a course offering first.")
            return

        if not title:
            self._form_error("Assignment title is required.")
            return

        payload = {
            "course_offering": offering_id,
            "title": title,
            "type": assignment_type,
            "assignment_type": assignment_type,
            "max_score": max_score,
            "due_date": due_date,
            "description": description,
        }

        self.save_button.setEnabled(False)

        try:
            if self.editing_assignment_id is None:
                self.api_client.post(
                    "/grades/assignments/",
                    payload,
                )
                message = "Assignment created successfully."
            else:
                self.api_client.patch(
                    f"/grades/assignments/{self.editing_assignment_id}/",
                    payload,
                )
                message = "Assignment updated successfully."

            self._reset_form()
            self.refresh()
            self._show_status(message)

        except (ConnectionError, ValueError) as error:
            self._form_error(str(error))

        finally:
            self.save_button.setEnabled(True)

    def _start_edit(self, assignment):
        assignment_id = assignment.get("id")
        if assignment_id is None:
            self._show_status("This assignment cannot be edited.", error=True)
            return

        self.editing_assignment_id = assignment_id

        self.form_mode_label.setText("EDIT ASSIGNMENT")
        self.form_title_label.setText("Update assignment")
        self.save_button.setText("Save changes")
        self.cancel_button.show()

        offering_id = self._assignment_offering_id(assignment)
        if offering_id is not None:
            index = self.offering_combo.findData(offering_id)
            if index >= 0:
                self.offering_combo.setCurrentIndex(index)

        self.title_input.setText(
            self._text(
                assignment,
                "title",
                "assignment_title",
                default="",
            )
        )

        assignment_type = self._assignment_type_value(assignment)
        type_index = self.type_combo.findData(assignment_type)
        if type_index >= 0:
            self.type_combo.setCurrentIndex(type_index)

        try:
            self.max_score_input.setValue(float(assignment.get("max_score") or 30))
        except (TypeError, ValueError):
            self.max_score_input.setValue(30.0)

        due = self._parse_qdate(assignment.get("due_date"))
        if due is not None:
            self.due_date_input.setDate(due)

        self.description_input.setPlainText(
            self._text(assignment, "description", default="")
        )

        self.title_input.setFocus()

    def _reset_form(self):
        self.editing_assignment_id = None

        self.form_mode_label.setText("NEW ASSIGNMENT")
        self.form_title_label.setText("Create assignment")
        self.save_button.setText("Create assignment")
        self.cancel_button.hide()
        self.form_error_label.hide()

        self.title_input.clear()
        self.type_combo.setCurrentIndex(0)
        self.max_score_input.setValue(30.0)
        self.due_date_input.setDate(QDate.currentDate().addDays(7))
        self.description_input.clear()

    def _delete_assignment(self, assignment):
        assignment_id = assignment.get("id")
        if assignment_id is None:
            return

        title = self._text(
            assignment,
            "title",
            "assignment_title",
            default="this assignment",
        )

        answer = QMessageBox.question(
            self,
            "Delete assignment",
            f'Delete "{title}"?\n\nThis action cannot be undone.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.api_client.delete(
                f"/grades/assignments/{assignment_id}/"
            )

            if self.editing_assignment_id == assignment_id:
                self._reset_form()

            self.refresh()
            self._show_status("Assignment deleted successfully.")

        except (ConnectionError, ValueError) as error:
            self._show_status(str(error), error=True)

    # =====================================================
    # HELPERS
    # =====================================================

    def set_profile(self, profile):
        self.profile = profile

    def _form_error(self, message):
        self.form_error_label.setText(message)
        self.form_error_label.show()

    def _show_status(self, message, error=False):
        self.status_label.setText(message)
        self.status_label.setProperty("status", "error" if error else "success")
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
        self.status_label.show()

    def _hide_status(self):
        self.status_label.hide()

    @staticmethod
    def _clear_layout(layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child_layout = item.layout()

            if widget is not None:
                widget.deleteLater()
            elif child_layout is not None:
                TeacherAssignmentsPage._clear_layout(child_layout)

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

    @staticmethod
    def _offering_id(offering):
        value = offering.get("id")
        try:
            return int(value) if value is not None else None
        except (TypeError, ValueError):
            return value

    def _assignment_offering_id(self, assignment):
        value = assignment.get("course_offering")

        if isinstance(value, dict):
            value = value.get("id")

        if value is None:
            value = assignment.get("course_offering_id")

        try:
            return int(value) if value is not None else None
        except (TypeError, ValueError):
            return value

    def _offering_label(self, offering):
        course = self._course_name_from_offering(offering)
        group = self._group_name_from_offering(offering)
        year = self._text(offering, "academic_year", default="")
        semester = self._text(offering, "semester", default="")

        pieces = [course, group]
        if semester:
            pieces.append(f"Sem {semester}")
        if year:
            pieces.append(year)

        return " • ".join(piece for piece in pieces if piece)

    def _assignment_course_line(self, assignment):
        course = self._text(
            assignment,
            "course_name",
            "course_title",
            default="",
        )
        group = self._text(
            assignment,
            "group_name",
            "student_group_name",
            default="",
        )

        offering_id = self._assignment_offering_id(assignment)
        offering = next(
            (
                item
                for item in self.offerings
                if self._offering_id(item) == offering_id
            ),
            None,
        )

        if not course and offering:
            course = self._course_name_from_offering(offering)
        if not group and offering:
            group = self._group_name_from_offering(offering)

        course = course or "Course"
        group = group or "Group not set"
        return f"{course}  •  {group}"

    def _course_name_from_offering(self, offering):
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

    def _group_name_from_offering(self, offering):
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

    def _assignment_type_value(self, assignment):
        return str(
            assignment.get("type")
            or assignment.get("assignment_type")
            or "other"
        ).lower()

    def _assignment_type_label(self, assignment):
        value = self._assignment_type_value(assignment)

        for label, item_value in self.ASSIGNMENT_TYPES:
            if item_value == value:
                return label

        return value.replace("_", " ").title()

    @staticmethod
    def _max_score_text(assignment):
        value = assignment.get("max_score")
        if value in (None, ""):
            return "—"

        try:
            number = float(value)
            if number.is_integer():
                return str(int(number))
            return f"{number:g}"
        except (TypeError, ValueError):
            return str(value)

    @staticmethod
    def _parse_date(value):
        if not value:
            return None

        text = str(value)[:10]
        try:
            return datetime.strptime(text, "%Y-%m-%d").date()
        except ValueError:
            return None

    @staticmethod
    def _parse_qdate(value):
        if not value:
            return None

        qdate = QDate.fromString(str(value)[:10], "yyyy-MM-dd")
        return qdate if qdate.isValid() else None

    def _is_overdue(self, value):
        due = self._parse_date(value)
        return due is not None and due < date.today()

    def _due_badge_text(self, value):
        due = self._parse_date(value)
        if due is None:
            return "NO DEADLINE"

        delta = (due - date.today()).days
        if delta < 0:
            return "OVERDUE"
        if delta == 0:
            return "DUE TODAY"
        if delta == 1:
            return "DUE TOMORROW"
        return f"DUE IN {delta} DAYS"

    @staticmethod
    def _format_date(value):
        if not value:
            return "Not specified"

        try:
            parsed = datetime.strptime(str(value)[:10], "%Y-%m-%d")
            return parsed.strftime("%d %b %Y")
        except ValueError:
            return str(value)

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class TeacherGradebookPage(QWidget):
    """Gradebook for assignments owned by the current teacher."""

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.offerings = []
        self.assignments = []
        self.students = []
        self.grades = []

        self.visible_students = []
        self.selected_student = None
        self.selected_grade = None

        self.setObjectName("teacherGradebookPage")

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

        title = QLabel("Gradebook")
        title.setObjectName("teacherGradebookTitle")

        subtitle = QLabel(
            "Review students and submit grades for assignments in your courses."
        )
        subtitle.setObjectName("teacherGradebookSubtitle")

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

        # Statistics
        stats = QGridLayout()
        stats.setHorizontalSpacing(14)

        self.students_value = QLabel("0")
        self.graded_value = QLabel("0")
        self.pending_value = QLabel("0")
        self.average_value = QLabel("—")

        stats.addWidget(
            self._stat_card(
                "STUDENTS",
                self.students_value,
                "Students in selected group",
            ),
            0,
            0,
        )
        stats.addWidget(
            self._stat_card(
                "GRADED",
                self.graded_value,
                "Submitted grades",
                accent=True,
            ),
            0,
            1,
        )
        stats.addWidget(
            self._stat_card(
                "PENDING",
                self.pending_value,
                "Students without grade",
            ),
            0,
            2,
        )
        stats.addWidget(
            self._stat_card(
                "AVERAGE",
                self.average_value,
                "Average result",
            ),
            0,
            3,
        )

        for column in range(4):
            stats.setColumnStretch(column, 1)

        root.addLayout(stats)

        # Filters
        filters = QFrame()
        filters.setObjectName("teacherGradebookFilters")

        filters_layout = QHBoxLayout(filters)
        filters_layout.setContentsMargins(14, 11, 14, 11)
        filters_layout.setSpacing(10)

        course_label = QLabel("Course:")
        course_label.setObjectName("teacherGradebookFieldLabel")

        self.offering_combo = QComboBox()
        self.offering_combo.setObjectName("teacherGradebookCombo")
        self.offering_combo.setMinimumWidth(280)
        self.offering_combo.currentIndexChanged.connect(
            self._handle_offering_changed
        )

        assignment_label = QLabel("Assignment:")
        assignment_label.setObjectName("teacherGradebookFieldLabel")

        self.assignment_combo = QComboBox()
        self.assignment_combo.setObjectName("teacherGradebookCombo")
        self.assignment_combo.setMinimumWidth(280)
        self.assignment_combo.currentIndexChanged.connect(
            self._handle_assignment_changed
        )

        filters_layout.addWidget(course_label)
        filters_layout.addWidget(self.offering_combo, 1)
        filters_layout.addSpacing(8)
        filters_layout.addWidget(assignment_label)
        filters_layout.addWidget(self.assignment_combo, 1)

        root.addWidget(filters)

        # Main content
        content = QHBoxLayout()
        content.setSpacing(18)

        content.addWidget(self._create_table_panel(), 7)

        editor_scroll = QScrollArea()
        editor_scroll.setObjectName("teacherGradebookEditorScroll")
        editor_scroll.setWidgetResizable(True)
        editor_scroll.setFrameShape(QFrame.Shape.NoFrame)
        editor_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        editor_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        editor_scroll.setMinimumWidth(320)
        editor_scroll.setMaximumWidth(470)
        editor_scroll.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Expanding,
        )
        editor_scroll.setWidget(self._create_editor_panel())

        content.addWidget(editor_scroll, 4)

        root.addLayout(content, 1)

        self.status_label = QLabel()
        self.status_label.setObjectName("teacherGradebookStatus")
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

    def _create_table_panel(self):
        panel = QFrame()
        panel.setObjectName("teacherGradebookTablePanel")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(12)

        top = QHBoxLayout()

        title = QLabel("Students")
        title.setObjectName("teacherGradebookSectionTitle")

        self.table_count_label = QLabel("0 students")
        self.table_count_label.setObjectName("teacherGradebookCount")

        top.addWidget(title)
        top.addStretch()
        top.addWidget(self.table_count_label)

        layout.addLayout(top)

        self.table = QTableWidget(0, 4)
        self.table.setObjectName("teacherGradebookTable")
        self.table.setHorizontalHeaderLabels(
            ["Student", "Student No.", "Score", "Status"]
        )
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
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
        self.table.verticalHeader().setDefaultSectionSize(46)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)

        self.table.itemSelectionChanged.connect(
            self._handle_student_selection
        )

        layout.addWidget(self.table, 1)

        self.empty_label = QLabel(
            "Choose a course and assignment to load students."
        )
        self.empty_label.setObjectName("teacherGradebookEmptyText")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setWordWrap(True)
        self.empty_label.hide()

        layout.addWidget(self.empty_label)

        return panel

    def _create_editor_panel(self):
        panel = QFrame()
        panel.setObjectName("teacherGradebookEditorPanel")
        panel.setMinimumWidth(300)
        panel.setMaximumWidth(450)
        panel.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(12)

        mode = QLabel("GRADE EDITOR")
        mode.setObjectName("teacherGradebookEditorMode")
        layout.addWidget(mode)

        self.student_name_label = QLabel("Select a student")
        self.student_name_label.setObjectName("teacherGradebookEditorTitle")
        self.student_name_label.setWordWrap(True)
        layout.addWidget(self.student_name_label)

        self.student_meta_label = QLabel(
            "Choose a row from the table to create or update a grade."
        )
        self.student_meta_label.setObjectName("teacherGradebookEditorDescription")
        self.student_meta_label.setWordWrap(True)
        layout.addWidget(self.student_meta_label)

        separator = QFrame()
        separator.setObjectName("teacherGradebookSeparator")
        separator.setFixedHeight(1)
        layout.addWidget(separator)

        assignment_caption = QLabel("Assignment")
        assignment_caption.setObjectName("teacherGradebookFieldLabel")
        layout.addWidget(assignment_caption)

        self.assignment_info_label = QLabel("—")
        self.assignment_info_label.setObjectName("teacherGradebookInfoBox")
        self.assignment_info_label.setWordWrap(True)
        layout.addWidget(self.assignment_info_label)

        score_caption = QLabel("Score")
        score_caption.setObjectName("teacherGradebookFieldLabel")
        layout.addWidget(score_caption)

        self.score_input = QDoubleSpinBox()
        self.score_input.setObjectName("teacherGradebookScore")
        self.score_input.setRange(0.0, 1000.0)
        self.score_input.setDecimals(1)
        self.score_input.setSingleStep(1.0)
        self.score_input.setEnabled(False)
        layout.addWidget(self.score_input)

        self.score_hint = QLabel("Maximum: —")
        self.score_hint.setObjectName("teacherGradebookHint")
        layout.addWidget(self.score_hint)

        comment_caption = QLabel("Teacher comment")
        comment_caption.setObjectName("teacherGradebookFieldLabel")
        layout.addWidget(comment_caption)

        self.comment_input = QPlainTextEdit()
        self.comment_input.setObjectName("teacherGradebookComment")
        self.comment_input.setPlaceholderText(
            "Optional feedback for the student..."
        )
        self.comment_input.setMinimumHeight(95)
        self.comment_input.setMaximumHeight(135)
        self.comment_input.setEnabled(False)
        layout.addWidget(self.comment_input)

        self.form_error_label = QLabel()
        self.form_error_label.setObjectName("teacherGradebookFormError")
        self.form_error_label.setWordWrap(True)
        self.form_error_label.hide()
        layout.addWidget(self.form_error_label)

        self.save_button = QPushButton("Save grade")
        self.save_button.setObjectName("teacherGradebookPrimaryButton")
        self.save_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_button.setEnabled(False)
        self.save_button.clicked.connect(self._save_grade)
        layout.addWidget(self.save_button)

        return panel

    # =====================================================
    # DATA
    # =====================================================

    def refresh(self):
        self._hide_status()
        self.form_error_label.hide()
        self.refresh_button.setEnabled(False)

        selected_offering = self.offering_combo.currentData()
        selected_assignment = self.assignment_combo.currentData()

        try:
            offerings_data = self.api_client.get(
                "/course/offerings/",
                params={"page_size": 100},
            )
            assignments_data = self.api_client.get(
                "/grades/assignments/",
                params={"page_size": 100},
            )
            students_data = self.api_client.get(
                "/user/students/",
                params={"page_size": 100},
            )
            grades_data = self.api_client.get(
                "/grades/grades/",
                params={"page_size": 100},
            )

            self.offerings = self._results(offerings_data)
            self.assignments = self._results(assignments_data)
            self.students = self._results(students_data)
            self.grades = self._results(grades_data)

        except (ConnectionError, ValueError) as error:
            self.offerings = []
            self.assignments = []
            self.students = []
            self.grades = []
            self._show_status(str(error), error=True)

        finally:
            self.refresh_button.setEnabled(True)

        self._populate_offerings(selected_offering)
        self._populate_assignments(selected_assignment)
        self._render_gradebook()

    def _populate_offerings(self, selected=None):
        self.offering_combo.blockSignals(True)
        self.offering_combo.clear()

        for offering in self.offerings:
            offering_id = self._offering_id(offering)
            if offering_id is None:
                continue
            self.offering_combo.addItem(
                self._offering_label(offering),
                offering_id,
            )

        if selected is not None:
            index = self.offering_combo.findData(selected)
            if index >= 0:
                self.offering_combo.setCurrentIndex(index)

        self.offering_combo.blockSignals(False)

    def _populate_assignments(self, selected=None):
        offering_id = self.offering_combo.currentData()

        self.assignment_combo.blockSignals(True)
        self.assignment_combo.clear()

        filtered = [
            assignment
            for assignment in self.assignments
            if self._assignment_offering_id(assignment) == offering_id
        ]

        filtered.sort(
            key=lambda item: str(item.get("due_date") or "9999-99-99")
        )

        for assignment in filtered:
            assignment_id = self._assignment_id(assignment)
            if assignment_id is None:
                continue

            title = self._text(
                assignment,
                "title",
                "assignment_title",
                default="Assignment",
            )
            max_score = self._max_score(assignment)
            label = f"{title}  •  {self._number_text(max_score)} pts"

            self.assignment_combo.addItem(label, assignment_id)

        if selected is not None:
            index = self.assignment_combo.findData(selected)
            if index >= 0:
                self.assignment_combo.setCurrentIndex(index)

        self.assignment_combo.blockSignals(False)

    def _handle_offering_changed(self):
        self._populate_assignments()
        self._render_gradebook()

    def _handle_assignment_changed(self):
        self._render_gradebook()

    # =====================================================
    # TABLE
    # =====================================================

    def _render_gradebook(self):
        self.selected_student = None
        self.selected_grade = None
        self._clear_editor()

        offering = self._selected_offering()
        assignment = self._selected_assignment()

        if offering is None or assignment is None:
            self.visible_students = []
            self._fill_table([])
            self._update_statistics([], assignment)
            return

        self.visible_students = self._students_for_offering(offering)
        self.visible_students.sort(
            key=lambda item: self._student_name(item).lower()
        )

        self._fill_table(self.visible_students)
        self._update_statistics(self.visible_students, assignment)
        self._update_assignment_info(assignment)

        if self.visible_students:
            self.table.selectRow(0)

    def _fill_table(self, students):
        self.table.blockSignals(True)
        self.table.setRowCount(0)

        assignment_id = self.assignment_combo.currentData()

        for row, student in enumerate(students):
            self.table.insertRow(row)

            grade = self._grade_for(student, assignment_id)

            name_item = QTableWidgetItem(self._student_name(student))
            number_item = QTableWidgetItem(self._student_number(student))

            if grade is None:
                score_text = "—"
                status_text = "Pending"
            else:
                score_text = self._number_text(grade.get("score"))
                status_text = "Graded"

            score_item = QTableWidgetItem(score_text)
            status_item = QTableWidgetItem(status_text)

            student_id = self._student_id(student)
            name_item.setData(Qt.ItemDataRole.UserRole, student_id)

            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, number_item)
            self.table.setItem(row, 2, score_item)
            self.table.setItem(row, 3, status_item)

        self.table.blockSignals(False)

        count = len(students)
        self.table_count_label.setText(
            "1 student" if count == 1 else f"{count} students"
        )

        has_rows = bool(students)
        self.table.setVisible(has_rows)
        self.empty_label.setVisible(not has_rows)

        if not has_rows:
            if self.assignment_combo.count() == 0:
                self.empty_label.setText(
                    "No assignments are available for this course offering."
                )
            else:
                self.empty_label.setText(
                    "No students were found for the selected course group."
                )

    def _handle_student_selection(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self.visible_students):
            self._clear_editor()
            return

        self.selected_student = self.visible_students[row]

        assignment_id = self.assignment_combo.currentData()
        self.selected_grade = self._grade_for(
            self.selected_student,
            assignment_id,
        )

        self._load_editor()

    # =====================================================
    # EDITOR
    # =====================================================

    def _load_editor(self):
        student = self.selected_student
        assignment = self._selected_assignment()

        if student is None or assignment is None:
            self._clear_editor()
            return

        self.form_error_label.hide()

        name = self._student_name(student)
        number = self._student_number(student)
        group = self._student_group_name(student) or "Group"

        self.student_name_label.setText(name)
        self.student_meta_label.setText(
            f"{number}  •  {group}"
        )

        max_score = self._max_score(assignment)
        self.score_input.setMaximum(max_score if max_score > 0 else 1000.0)
        self.score_hint.setText(
            f"Maximum: {self._number_text(max_score)}"
        )

        if self.selected_grade is None:
            self.score_input.setValue(0.0)
            self.comment_input.clear()
            self.save_button.setText("Save grade")
        else:
            try:
                self.score_input.setValue(
                    float(self.selected_grade.get("score") or 0)
                )
            except (TypeError, ValueError):
                self.score_input.setValue(0.0)

            self.comment_input.setPlainText(
                str(self.selected_grade.get("comment") or "")
            )
            self.save_button.setText("Update grade")

        self.score_input.setEnabled(True)
        self.comment_input.setEnabled(True)
        self.save_button.setEnabled(True)

    def _clear_editor(self):
        self.student_name_label.setText("Select a student")
        self.student_meta_label.setText(
            "Choose a row from the table to create or update a grade."
        )
        self.assignment_info_label.setText("—")
        self.score_hint.setText("Maximum: —")
        self.score_input.setRange(0.0, 1000.0)
        self.score_input.setValue(0.0)
        self.score_input.setEnabled(False)
        self.comment_input.clear()
        self.comment_input.setEnabled(False)
        self.save_button.setText("Save grade")
        self.save_button.setEnabled(False)
        self.form_error_label.hide()

    def _update_assignment_info(self, assignment):
        title = self._text(
            assignment,
            "title",
            "assignment_title",
            default="Assignment",
        )
        due = self._format_date(assignment.get("due_date"))
        max_score = self._number_text(self._max_score(assignment))

        self.assignment_info_label.setText(
            f"{title}\nMax score: {max_score}  •  Deadline: {due}"
        )

    # =====================================================
    # SAVE GRADE
    # =====================================================

    def _save_grade(self):
        self.form_error_label.hide()

        assignment = self._selected_assignment()
        student = self.selected_student

        if assignment is None or student is None:
            self._form_error("Choose an assignment and student first.")
            return

        assignment_id = self._assignment_id(assignment)
        student_id = self._student_id(student)

        if assignment_id is None or student_id is None:
            self._form_error(
                "StudentProfile ID is missing from /api/user/students/. Restart the backend after updating user/serializers.py."
            )
            return

        score = float(self.score_input.value())
        max_score = self._max_score(assignment)

        if max_score > 0 and score > max_score:
            self._form_error(
                f"Score cannot exceed {self._number_text(max_score)}."
            )
            return

        payload = {
            "assignment": assignment_id,
            "student": student_id,
            "score": score,
            "comment": self.comment_input.toPlainText().strip(),
        }

        self.save_button.setEnabled(False)

        try:
            if self.selected_grade is None:
                self.api_client.post(
                    "/grades/grades/",
                    payload,
                )
                message = "Grade saved successfully."
            else:
                grade_id = self.selected_grade.get("id")
                if grade_id is None:
                    raise ValueError("Could not determine grade ID.")

                self.api_client.patch(
                    f"/grades/grades/{grade_id}/",
                    payload,
                )
                message = "Grade updated successfully."

            selected_student_id = student_id
            selected_assignment_id = assignment_id

            grades_data = self.api_client.get(
                "/grades/grades/",
                params={"page_size": 100},
            )
            self.grades = self._results(grades_data)

            self._fill_table(self.visible_students)
            self._update_statistics(self.visible_students, assignment)

            self._restore_student_selection(selected_student_id)
            self.selected_grade = self._grade_for(
                self.selected_student,
                selected_assignment_id,
            )
            self._load_editor()

            self._show_status(message)

        except (ConnectionError, ValueError) as error:
            self._form_error(str(error))

        finally:
            self.save_button.setEnabled(True)

    def _restore_student_selection(self, student_id):
        for row, student in enumerate(self.visible_students):
            if self._student_id(student) == student_id:
                self.table.selectRow(row)
                self.selected_student = student
                return

    # =====================================================
    # STATISTICS
    # =====================================================

    def _update_statistics(self, students, assignment):
        assignment_id = self._assignment_id(assignment) if assignment else None

        relevant_grades = []

        for grade in self.grades:
            if not self._grade_matches_assignment(
                grade,
                assignment,
                assignment_id,
            ):
                continue

            if not any(
                self._grade_matches_student(grade, student)
                for student in students
            ):
                continue

            relevant_grades.append(grade)

        total = len(students)
        graded = len(relevant_grades)
        pending = max(total - graded, 0)

        self.students_value.setText(str(total))
        self.graded_value.setText(str(graded))
        self.pending_value.setText(str(pending))

        max_score = self._max_score(assignment) if assignment else 0.0

        if relevant_grades and max_score > 0:
            values = []
            for grade in relevant_grades:
                try:
                    values.append(float(grade.get("score") or 0))
                except (TypeError, ValueError):
                    pass

            if values:
                average = sum(values) / len(values)
                percentage = average / max_score * 100
                self.average_value.setText(f"{percentage:.0f}%")
                return

        self.average_value.setText("—")

    # =====================================================
    # HELPERS
    # =====================================================

    def set_profile(self, profile):
        self.profile = profile

    def _selected_offering(self):
        offering_id = self.offering_combo.currentData()
        return next(
            (
                item
                for item in self.offerings
                if self._offering_id(item) == offering_id
            ),
            None,
        )

    def _selected_assignment(self):
        assignment_id = self.assignment_combo.currentData()
        return next(
            (
                item
                for item in self.assignments
                if self._assignment_id(item) == assignment_id
            ),
            None,
        )

    def _students_for_offering(self, offering):
        group_id = self._offering_group_id(offering)
        group_name = self._group_name_from_offering(offering)

        result = []

        for student in self.students:
            student_group_id = self._student_group_id(student)
            student_group_name = self._student_group_name(student)

            if group_id is not None and student_group_id is not None:
                if self._same_id(group_id, student_group_id):
                    result.append(student)
                continue

            if group_name and student_group_name:
                if group_name.strip().lower() == student_group_name.strip().lower():
                    result.append(student)

        return result

    def _grade_for(self, student, assignment_id):
        assignment = self._selected_assignment()

        for grade in self.grades:
            if not self._grade_matches_assignment(grade, assignment, assignment_id):
                continue

            if self._grade_matches_student(grade, student):
                return grade

        return None

    def _grade_matches_assignment(self, grade, assignment, assignment_id):
        """Match only by Assignment primary key.

        The grade API stores a foreign key to Assignment. Using titles as a
        fallback is unsafe because different course offerings may contain
        assignments with the same title.
        """
        grade_assignment_id = self._grade_assignment_id(grade)

        if grade_assignment_id is None or assignment_id is None:
            return False

        return self._same_id(grade_assignment_id, assignment_id)

    def _grade_matches_student(self, grade, student):
        """Match Grade.student only to StudentProfile.id.

        ``Grade.student`` points to StudentProfile, not User. These ID
        namespaces must never be mixed.
        """
        student_profile_id = self._student_id(student)
        grade_profile_id = self._grade_student_profile_id(grade)

        if student_profile_id is None or grade_profile_id is None:
            return False

        return self._same_id(grade_profile_id, student_profile_id)

    def _offering_label(self, offering):
        course = self._course_name_from_offering(offering)
        group = self._group_name_from_offering(offering)
        semester = self._text(offering, "semester", default="")
        year = self._text(offering, "academic_year", default="")

        pieces = [course, group]
        if semester:
            pieces.append(f"Sem {semester}")
        if year:
            pieces.append(year)

        return " • ".join(piece for piece in pieces if piece)

    def _course_name_from_offering(self, offering):
        direct = self._text(
            offering,
            "course_name",
            "course_title",
            default="",
        )
        if direct:
            return direct

        nested = self._dict_value(offering, "course")
        if nested:
            return self._text(nested, "name", "title", default="Course")

        return "Course"

    def _group_name_from_offering(self, offering):
        direct = self._text(
            offering,
            "group_name",
            "student_group_name",
            default="",
        )
        if direct:
            return direct

        nested = self._dict_value(offering, "group")
        if nested:
            return self._text(nested, "name", default="Group")

        return ""

    def _offering_group_id(self, offering):
        value = offering.get("group")
        if isinstance(value, dict):
            value = value.get("id")
        if value is None:
            value = offering.get("group_id")
        return self._normalize_id(value)

    def _student_id(self, student):
        """Return StudentProfile.id exposed explicitly by /user/students/."""
        if not isinstance(student, dict):
            return None

        value = student.get("student_profile_id")
        if value is not None:
            return self._normalize_id(value)

        profile = self._student_profile(student)
        if profile and profile.get("id") is not None:
            return self._normalize_id(profile.get("id"))

        return None

    @staticmethod
    def _student_profile(student):
        if not isinstance(student, dict):
            return None

        for key in (
            "student_profile",
            "profile",
            "student",
            "student_data",
        ):
            value = student.get(key)
            if isinstance(value, dict):
                return value

        return None

    def _student_name(self, student):
        for key in ("full_name", "student_name", "name"):
            value = student.get(key)
            if value:
                return str(value)

        user = self._dict_value(student, "user")
        if user:
            first = str(user.get("first_name") or "").strip()
            last = str(user.get("last_name") or "").strip()
            full = f"{first} {last}".strip()
            if full:
                return full
            if user.get("email"):
                return str(user["email"])

        first = str(student.get("first_name") or "").strip()
        last = str(student.get("last_name") or "").strip()
        full = f"{first} {last}".strip()
        if full:
            return full

        nested_profile = self._dict_value(student, "student_profile")
        if nested_profile:
            return self._student_name(nested_profile)

        return "Student"

    def _student_number(self, student):
        value = student.get("student_number")
        if value:
            return str(value)

        profile = self._student_profile(student)
        if profile and profile.get("student_number"):
            return str(profile["student_number"])

        return "—"

    def _student_group_id(self, student):
        value = student.get("group_id")
        if value is not None:
            return self._normalize_id(value)

        profile = self._student_profile(student)
        if profile:
            value = profile.get("group")
            if isinstance(value, dict):
                value = value.get("id")
            if value is not None:
                return self._normalize_id(value)

        return None

    def _student_group_name(self, student):
        value = student.get("group_name")
        if value:
            return str(value)

        profile = self._student_profile(student)
        if profile:
            value = profile.get("group_name")
            if value:
                return str(value)

            group = profile.get("group")
            if isinstance(group, dict) and group.get("name"):
                return str(group["name"])

        return ""

    def _grade_student_id(self, grade):
        return self._grade_student_profile_id(grade)

    def _grade_student_profile_id(self, grade):
        """Extract the StudentProfile id stored by Grade.student."""
        if not isinstance(grade, dict):
            return None

        student = grade.get("student")

        if isinstance(student, dict):
            # A nested Grade.student serializer represents StudentProfile.
            for key in ("id", "student_profile_id", "profile_id"):
                value = student.get(key)
                if value is not None:
                    return self._normalize_id(value)
        elif student is not None:
            # DRF PrimaryKeyRelatedField: this value is StudentProfile.id.
            return self._normalize_id(student)

        for key in ("student_profile_id", "profile_id", "student_id"):
            value = grade.get(key)
            if value is not None:
                return self._normalize_id(value)

        return None

    def _grade_assignment_id(self, grade):
        value = grade.get("assignment")
        if isinstance(value, dict):
            value = value.get("id")
        if value is None:
            value = grade.get("assignment_id")
        return self._normalize_id(value)

    def _assignment_id(self, assignment):
        if not isinstance(assignment, dict):
            return None
        return self._normalize_id(assignment.get("id"))

    def _assignment_offering_id(self, assignment):
        value = assignment.get("course_offering")
        if isinstance(value, dict):
            value = value.get("id")
        if value is None:
            value = assignment.get("course_offering_id")
        return self._normalize_id(value)

    def _offering_id(self, offering):
        return self._normalize_id(offering.get("id"))

    @staticmethod
    def _max_score(assignment):
        if not isinstance(assignment, dict):
            return 0.0
        try:
            return float(assignment.get("max_score") or 0)
        except (TypeError, ValueError):
            return 0.0

    @staticmethod
    def _results(data):
        if isinstance(data, dict):
            return data.get("results", [])
        if isinstance(data, list):
            return data
        return []

    @staticmethod
    def _dict_value(data, key):
        value = data.get(key)
        return value if isinstance(value, dict) else None

    @staticmethod
    def _text(data, *keys, default="—"):
        if not isinstance(data, dict):
            return default
        for key in keys:
            value = data.get(key)
            if value not in (None, ""):
                return str(value)
        return default

    @staticmethod
    def _normalize_id(value):
        if value is None:
            return None
        try:
            return int(value)
        except (TypeError, ValueError):
            return value

    @staticmethod
    def _same_id(left, right):
        if left is None or right is None:
            return False
        return str(left) == str(right)

    @staticmethod
    def _same_text(left, right):
        if left in (None, "") or right in (None, ""):
            return False

        left_text = " ".join(str(left).split()).casefold()
        right_text = " ".join(str(right).split()).casefold()
        return left_text == right_text

    @staticmethod
    def _number_text(value):
        try:
            number = float(value)
            if number.is_integer():
                return str(int(number))
            return f"{number:g}"
        except (TypeError, ValueError):
            return str(value or "—")

    @staticmethod
    def _format_date(value):
        if not value:
            return "Not specified"
        try:
            parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
            return parsed.astimezone().strftime("%d %b %Y")
        except (ValueError, TypeError):
            return str(value)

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

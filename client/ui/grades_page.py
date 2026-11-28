from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from models.grades_model import GradesTableModel


class GradesPage(QWidget):
    def __init__(
        self,
        api_client,
        profile,
    ):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.grades = []

        self.model = GradesTableModel()

        self.setObjectName(
            "gradesPage"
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

        # =================================================
        # HEADER
        # =================================================

        header = QHBoxLayout()

        header.setSpacing(12)

        title_area = QVBoxLayout()

        title_area.setSpacing(4)

        title = QLabel(
            "Academic results"
        )

        title.setObjectName(
            "gradesTitle"
        )

        subtitle = QLabel(
            "Track your assignments, scores "
            "and overall academic performance."
        )

        subtitle.setObjectName(
            "gradesSubtitle"
        )

        title_area.addWidget(
            title
        )

        title_area.addWidget(
            subtitle
        )

        self.refresh_button = QPushButton(
            "↻  Refresh"
        )

        self.refresh_button.setObjectName(
            "gradesRefreshButton"
        )

        self.refresh_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.refresh_button.clicked.connect(
            self.refresh
        )

        header.addLayout(
            title_area
        )

        header.addStretch()

        header.addWidget(
            self.refresh_button
        )

        root.addLayout(
            header
        )

        # =================================================
        # STATISTICS
        # =================================================

        statistics = QGridLayout()

        statistics.setHorizontalSpacing(
            14
        )

        statistics.setVerticalSpacing(
            14
        )

        self.average_value = QLabel(
            "—"
        )

        self.graded_value = QLabel(
            "0"
        )

        self.best_value = QLabel(
            "—"
        )

        self.points_value = QLabel(
            "0"
        )

        statistics.addWidget(
            self._create_stat_card(
                title="AVERAGE",
                value_label=self.average_value,
                description="Overall performance",
                accent=True,
            ),
            0,
            0,
        )

        statistics.addWidget(
            self._create_stat_card(
                title="GRADED WORKS",
                value_label=self.graded_value,
                description="Completed assessments",
            ),
            0,
            1,
        )

        statistics.addWidget(
            self._create_stat_card(
                title="BEST RESULT",
                value_label=self.best_value,
                description="Highest percentage",
            ),
            0,
            2,
        )

        statistics.addWidget(
            self._create_stat_card(
                title="TOTAL POINTS",
                value_label=self.points_value,
                description="Earned points",
            ),
            0,
            3,
        )

        for column in range(4):
            statistics.setColumnStretch(
                column,
                1,
            )

        root.addLayout(
            statistics
        )

        # =================================================
        # FILTER
        # =================================================

        filters_card = QFrame()

        filters_card.setObjectName(
            "gradesFiltersCard"
        )

        filters_layout = QHBoxLayout(
            filters_card
        )

        filters_layout.setContentsMargins(
            14,
            11,
            14,
            11,
        )

        filters_layout.setSpacing(10)

        course_label = QLabel(
            "Course:"
        )

        course_label.setObjectName(
            "gradesFilterLabel"
        )

        self.course_combo = QComboBox()

        self.course_combo.setObjectName(
            "gradesCourseCombo"
        )

        self.course_combo.setMinimumWidth(
            220
        )

        self.course_combo.currentIndexChanged.connect(
            self._apply_filter
        )

        self.result_label = QLabel(
            "0 grades"
        )

        self.result_label.setObjectName(
            "gradesResultLabel"
        )

        filters_layout.addWidget(
            course_label
        )

        filters_layout.addWidget(
            self.course_combo
        )

        filters_layout.addStretch()

        filters_layout.addWidget(
            self.result_label
        )

        root.addWidget(
            filters_card
        )

        # =================================================
        # MAIN CONTENT
        # =================================================

        content_layout = QHBoxLayout()

        content_layout.setSpacing(18)

        # IMPORTANT:
        # Details are created BEFORE the table.
        # Therefore self.detail_title and other fields
        # already exist before any table selection event.

        details_card = (
            self._create_details_card()
        )

        table_card = (
            self._create_table_card()
        )

        content_layout.addWidget(
            table_card,
            7,
        )

        content_layout.addWidget(
            details_card,
            3,
        )

        root.addLayout(
            content_layout,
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
        accent=False,
    ):
        card = QFrame()

        card.setObjectName(
            (
                "accentGradesStatCard"
                if accent
                else "gradesStatCard"
            )
        )

        card.setMinimumHeight(
            105
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            18,
            15,
            18,
            15,
        )

        layout.setSpacing(3)

        title_label = QLabel(
            title
        )

        title_label.setObjectName(
            "gradesStatTitle"
        )

        value_label.setObjectName(
            "gradesStatValue"
        )

        description_label = QLabel(
            description
        )

        description_label.setObjectName(
            "gradesStatDescription"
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
    # DETAILS CARD
    # =====================================================

    def _create_details_card(self):
        card = QFrame()

        card.setObjectName(
            "gradeDetailsCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            20,
            18,
            20,
            18,
        )

        layout.setSpacing(12)

        # -------------------------
        # Header
        # -------------------------

        small_title = QLabel(
            "SELECTED RESULT"
        )

        small_title.setObjectName(
            "gradeDetailsLabel"
        )

        self.detail_title = QLabel(
            "Select a grade"
        )

        self.detail_title.setObjectName(
            "gradeDetailsTitle"
        )

        self.detail_title.setWordWrap(
            True
        )

        self.detail_course = QLabel(
            "Choose a row from the table "
            "to view more information."
        )

        self.detail_course.setObjectName(
            "gradeDetailsCourse"
        )

        self.detail_course.setWordWrap(
            True
        )

        layout.addWidget(
            small_title
        )

        layout.addWidget(
            self.detail_title
        )

        layout.addWidget(
            self.detail_course
        )

        separator = QFrame()

        separator.setObjectName(
            "gradeDetailsSeparator"
        )

        separator.setFixedHeight(
            1
        )

        layout.addWidget(
            separator
        )

        # -------------------------
        # Score
        # -------------------------

        score_caption = QLabel(
            "SCORE"
        )

        score_caption.setObjectName(
            "gradeDetailCaption"
        )

        self.detail_score = QLabel(
            "—"
        )

        self.detail_score.setObjectName(
            "gradeDetailScore"
        )

        layout.addWidget(
            score_caption
        )

        layout.addWidget(
            self.detail_score
        )

        self.progress = QProgressBar()

        self.progress.setObjectName(
            "gradeProgress"
        )

        self.progress.setRange(
            0,
            100,
        )

        self.progress.setValue(
            0
        )

        self.progress.setTextVisible(
            True
        )

        self.progress.setFormat(
            "—"
        )

        layout.addWidget(
            self.progress
        )

        # -------------------------
        # Teacher
        # -------------------------

        teacher_caption = QLabel(
            "GRADED BY"
        )

        teacher_caption.setObjectName(
            "gradeDetailCaption"
        )

        self.detail_teacher = QLabel(
            "—"
        )

        self.detail_teacher.setObjectName(
            "gradeDetailValue"
        )

        layout.addWidget(
            teacher_caption
        )

        layout.addWidget(
            self.detail_teacher
        )

        # -------------------------
        # Updated
        # -------------------------

        date_caption = QLabel(
            "UPDATED"
        )

        date_caption.setObjectName(
            "gradeDetailCaption"
        )

        self.detail_date = QLabel(
            "—"
        )

        self.detail_date.setObjectName(
            "gradeDetailValue"
        )

        layout.addWidget(
            date_caption
        )

        layout.addWidget(
            self.detail_date
        )

        # -------------------------
        # Comment
        # -------------------------

        comment_caption = QLabel(
            "TEACHER COMMENT"
        )

        comment_caption.setObjectName(
            "gradeDetailCaption"
        )

        self.detail_comment = QLabel(
            "No comment."
        )

        self.detail_comment.setObjectName(
            "gradeComment"
        )

        self.detail_comment.setWordWrap(
            True
        )

        self.detail_comment.setAlignment(
            Qt.AlignmentFlag.AlignTop
            | Qt.AlignmentFlag.AlignLeft
        )

        self.detail_comment.setMinimumHeight(
            48
        )

        layout.addWidget(
            comment_caption
        )

        layout.addWidget(
            self.detail_comment
        )

        layout.addStretch()

        return card

    # =====================================================
    # TABLE CARD
    # =====================================================

    def _create_table_card(self):
        card = QFrame()

        card.setObjectName(
            "gradesTableCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            18,
            16,
            18,
            18,
        )

        layout.setSpacing(12)

        title = QLabel(
            "Grade history"
        )

        title.setObjectName(
            "gradesSectionTitle"
        )

        layout.addWidget(
            title
        )

        self.error_label = QLabel()

        self.error_label.setObjectName(
            "gradesErrorLabel"
        )

        self.error_label.setWordWrap(
            True
        )

        self.error_label.hide()

        layout.addWidget(
            self.error_label
        )

        self.table = QTableView()

        self.table.setObjectName(
            "gradesTable"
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

        horizontal_header = (
            self.table.horizontalHeader()
        )

        horizontal_header.setSectionResizeMode(
            QHeaderView
            .ResizeMode
            .Stretch
        )

        horizontal_header.setMinimumSectionSize(
            75
        )

        self.table.selectionModel().selectionChanged.connect(
            self._handle_selection_changed
        )

        layout.addWidget(
            self.table,
            1,
        )

        return card

    # =====================================================
    # API
    # =====================================================

    def refresh(self):
        self.error_label.hide()

        self.refresh_button.setEnabled(
            False
        )

        try:
            data = self.api_client.get(
                "/grades/grades/",
                params={
                    "page_size": 100,
                },
            )

            if isinstance(
                data,
                dict,
            ):
                self.grades = data.get(
                    "results",
                    [],
                )

            elif isinstance(
                data,
                list,
            ):
                self.grades = data

            else:
                self.grades = []

            self._populate_courses()

            self._update_statistics()

            self._apply_filter()

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self.grades = []

            self.model.set_grades(
                []
            )

            self._clear_details()

            self.error_label.setText(
                str(error)
            )

            self.error_label.show()

            self._update_statistics()

        finally:
            self.refresh_button.setEnabled(
                True
            )

    # =====================================================
    # COURSE FILTER
    # =====================================================

    def _populate_courses(self):
        selected_course = (
            self.course_combo.currentData()
        )

        self.course_combo.blockSignals(
            True
        )

        self.course_combo.clear()

        self.course_combo.addItem(
            "All courses",
            None,
        )

        courses = sorted({
            grade.get(
                "course_name"
            )
            for grade
            in self.grades
            if grade.get(
                "course_name"
            )
        })

        for course in courses:
            self.course_combo.addItem(
                course,
                course,
            )

        if selected_course:
            index = (
                self.course_combo
                .findData(
                    selected_course
                )
            )

            if index >= 0:
                self.course_combo.setCurrentIndex(
                    index
                )

        self.course_combo.blockSignals(
            False
        )

    def _apply_filter(self):
        selected_course = (
            self.course_combo.currentData()
        )

        if selected_course:
            filtered = [
                grade
                for grade
                in self.grades
                if grade.get(
                    "course_name"
                )
                == selected_course
            ]

        else:
            filtered = list(
                self.grades
            )

        self.model.set_grades(
            filtered
        )

        count = len(
            filtered
        )

        self.result_label.setText(
            (
                "1 grade"
                if count == 1
                else f"{count} grades"
            )
        )

        self.table.clearSelection()

        if filtered:
            self.table.selectRow(
                0
            )

            self._show_details(
                filtered[0]
            )

        else:
            self._clear_details()

    # =====================================================
    # STATISTICS
    # =====================================================

    def _update_statistics(self):
        grade_count = len(
            self.grades
        )

        self.graded_value.setText(
            str(grade_count)
        )

        percentages = []

        total_points = 0

        for grade in self.grades:
            score = grade.get(
                "score"
            )

            max_score = grade.get(
                "max_score"
            )

            if score is not None:
                total_points += score

            if (
                score is not None
                and max_score
            ):
                percentage = (
                    score
                    / max_score
                    * 100
                )

                percentages.append(
                    percentage
                )

        self.points_value.setText(
            str(total_points)
        )

        if not percentages:
            self.average_value.setText(
                "—"
            )

            self.best_value.setText(
                "—"
            )

            return

        average = (
            sum(percentages)
            / len(percentages)
        )

        best = max(
            percentages
        )

        self.average_value.setText(
            f"{average:.0f}%"
        )

        self.best_value.setText(
            f"{best:.0f}%"
        )

    # =====================================================
    # TABLE SELECTION
    # =====================================================

    def _handle_selection_changed(
        self,
        selected,
        deselected,
    ):
        selected_rows = (
            self.table
            .selectionModel()
            .selectedRows()
        )

        if not selected_rows:
            return

        row = (
            selected_rows[0].row()
        )

        if not (
            0
            <= row
            < len(self.model.grades)
        ):
            return

        grade = (
            self.model.grades[
                row
            ]
        )

        self._show_details(
            grade
        )

    # =====================================================
    # DETAILS
    # =====================================================

    def _show_details(
        self,
        grade,
    ):
        assignment = grade.get(
            "assignment_title",
            "Assignment",
        )

        course = grade.get(
            "course_name",
            "—",
        )

        score = grade.get(
            "score"
        )

        max_score = grade.get(
            "max_score"
        )

        teacher = (
            grade.get(
                "graded_by_name"
            )
            or "—"
        )

        comment = (
            grade.get(
                "comment"
            )
            or "No comment from the teacher."
        )

        updated = (
            self._format_datetime(
                grade.get(
                    "updated_at"
                )
            )
        )

        self.detail_title.setText(
            assignment
        )

        self.detail_course.setText(
            course
        )

        if (
            score is not None
            and max_score
        ):
            percentage = int(
                round(
                    score
                    / max_score
                    * 100
                )
            )

            percentage = max(
                0,
                min(
                    percentage,
                    100,
                ),
            )

            self.detail_score.setText(
                f"{score} / {max_score}"
            )

            self.progress.setValue(
                percentage
            )

            self.progress.setFormat(
                f"{percentage}%"
            )

        else:
            self.detail_score.setText(
                "—"
            )

            self.progress.setValue(
                0
            )

            self.progress.setFormat(
                "—"
            )

        self.detail_teacher.setText(
            teacher
        )

        self.detail_date.setText(
            updated
        )

        self.detail_comment.setText(
            comment
        )

    def _clear_details(self):
        self.detail_title.setText(
            "No grade selected"
        )

        self.detail_course.setText(
            "There are no academic results "
            "to display."
        )

        self.detail_score.setText(
            "—"
        )

        self.progress.setValue(
            0
        )

        self.progress.setFormat(
            "—"
        )

        self.detail_teacher.setText(
            "—"
        )

        self.detail_date.setText(
            "—"
        )

        self.detail_comment.setText(
            "No comment."
        )

    # =====================================================
    # DATE
    # =====================================================

    @staticmethod
    def _format_datetime(
        value,
    ):
        if not value:
            return "—"

        try:
            clean_value = value.replace(
                "Z",
                "+00:00",
            )

            parsed = datetime.fromisoformat(
                clean_value
            )

            return (
                parsed
                .astimezone()
                .strftime(
                    "%d %b %Y, %H:%M"
                )
            )

        except (
            ValueError,
            TypeError,
        ):
            return str(value)
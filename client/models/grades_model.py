from PySide6.QtCore import (
    QAbstractTableModel,
    QModelIndex,
    Qt,
)


class GradesTableModel(QAbstractTableModel):
    HEADERS = [
        "Assignment",
        "Course",
        "Score",
        "Result",
        "Teacher",
        "Updated",
    ]

    def __init__(self, grades=None):
        super().__init__()

        self._grades = grades or []

    @property
    def grades(self):
        return self._grades

    def set_grades(self, grades):
        self.beginResetModel()

        self._grades = grades or []

        self.endResetModel()

    def rowCount(
        self,
        parent=QModelIndex(),
    ):
        if parent.isValid():
            return 0

        return len(self._grades)

    def columnCount(
        self,
        parent=QModelIndex(),
    ):
        if parent.isValid():
            return 0

        return len(self.HEADERS)

    def headerData(
        self,
        section,
        orientation,
        role=Qt.ItemDataRole.DisplayRole,
    ):
        if (
            role
            != Qt.ItemDataRole.DisplayRole
        ):
            return None

        if (
            orientation
            == Qt.Orientation.Horizontal
        ):
            return self.HEADERS[section]

        return section + 1

    def data(
        self,
        index,
        role=Qt.ItemDataRole.DisplayRole,
    ):
        if not index.isValid():
            return None

        grade = self._grades[
            index.row()
        ]

        if (
            role
            == Qt.ItemDataRole.DisplayRole
        ):
            return self._display_value(
                grade,
                index.column(),
            )

        if (
            role
            == Qt.ItemDataRole.TextAlignmentRole
        ):
            if index.column() in [
                2,
                3,
                5,
            ]:
                return (
                    Qt.AlignmentFlag.AlignCenter
                )

            return (
                Qt.AlignmentFlag.AlignVCenter
                | Qt.AlignmentFlag.AlignLeft
            )

        return None

    @staticmethod
    def _display_value(
        grade,
        column,
    ):
        if column == 0:
            return grade.get(
                "assignment_title",
                "—",
            )

        if column == 1:
            return grade.get(
                "course_name",
                "—",
            )

        if column == 2:
            score = grade.get(
                "score",
                "—",
            )

            max_score = grade.get(
                "max_score",
                "—",
            )

            return f"{score}/{max_score}"

        if column == 3:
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
                return "—"

            percent = (
                score
                / max_score
                * 100
            )

            return f"{percent:.0f}%"

        if column == 4:
            return grade.get(
                "graded_by_name",
                "—",
            )

        if column == 5:
            value = grade.get(
                "updated_at",
                "",
            )

            if not value:
                return "—"

            try:
                date_part = (
                    value
                    .split("T")[0]
                )

                return date_part

            except Exception:
                return value

        return ""
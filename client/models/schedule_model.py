from PySide6.QtCore import (
    QAbstractTableModel,
    QModelIndex,
    Qt,
)


class ScheduleTableModel(QAbstractTableModel):
    HEADERS = [
        "Day",
        "Time",
        "Course",
        "Type",
        "Teacher",
        "Group",
        "Room",
    ]

    def __init__(self, lessons=None):
        super().__init__()

        self._lessons = lessons or []

    @property
    def lessons(self):
        return self._lessons

    def set_lessons(self, lessons):
        self.beginResetModel()

        self._lessons = lessons or []

        self.endResetModel()

    def rowCount(
        self,
        parent=QModelIndex(),
    ):
        if parent.isValid():
            return 0

        return len(self._lessons)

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

        lesson = self._lessons[
            index.row()
        ]

        if (
            role
            == Qt.ItemDataRole.DisplayRole
        ):
            return self._display_value(
                lesson,
                index.column(),
            )

        if (
            role
            == Qt.ItemDataRole.TextAlignmentRole
        ):
            if index.column() in [
                0,
                1,
                3,
                5,
                6,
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
        lesson,
        column,
    ):
        if column == 0:
            return lesson.get(
                "weekday_name",
                "—",
            )

        if column == 1:
            start = lesson.get(
                "start_time",
                "",
            )

            end = lesson.get(
                "end_time",
                "",
            )

            if start:
                start = start[:5]

            if end:
                end = end[:5]

            return f"{start} – {end}"

        if column == 2:
            return lesson.get(
                "course_name",
                "—",
            )

        if column == 3:
            return lesson.get(
                "lesson_type_name",
                "—",
            )

        if column == 4:
            return lesson.get(
                "teacher_name",
                "—",
            )

        if column == 5:
            return lesson.get(
                "group_name",
                "—",
            )

        if column == 6:
            return lesson.get(
                "room",
                "—",
            )

        return ""
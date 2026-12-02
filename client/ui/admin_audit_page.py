from datetime import datetime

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
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class AdminAuditPage(QWidget):
    """Security and business activity viewer."""

    ACTIONS = [
        (None, "All actions"),
        ("REGISTER", "Register"),
        ("LOGIN", "Login"),
        (
            "LOGIN_FAILED",
            "Login failed",
        ),
        ("LOGOUT", "Logout"),
        (
            "PROFILE_UPDATED",
            "Profile updated",
        ),
        (
            "GRADE_CREATED",
            "Grade created",
        ),
        (
            "GRADE_UPDATED",
            "Grade updated",
        ),
        (
            "EVENT_CREATED",
            "Event created",
        ),
        (
            "USER_BLOCKED",
            "User blocked",
        ),
        (
            "USER_UNBLOCKED",
            "User unblocked",
        ),
        (
            "ROLE_CHANGED",
            "Role changed",
        ),
    ]

    def __init__(
        self,
        api_client,
        profile,
    ):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.logs = []

        self.setObjectName(
            "adminAuditPage"
        )

        self._build_ui()
        self.refresh()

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
            "Audit log"
        )
        title.setObjectName(
            "adminPageTitle"
        )

        subtitle = QLabel(
            "Review authentication, role and security-sensitive activity."
        )
        subtitle.setObjectName(
            "adminPageSubtitle"
        )

        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        refresh = QPushButton(
            "↻  Refresh"
        )
        refresh.setObjectName(
            "adminSecondaryButton"
        )
        refresh.clicked.connect(
            self.refresh
        )

        header.addLayout(title_area)
        header.addStretch()
        header.addWidget(refresh)

        root.addLayout(header)

        filters = QFrame()
        filters.setObjectName(
            "adminFilterBar"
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

        search_label = QLabel(
            "Search:"
        )
        search_label.setObjectName(
            "adminFieldLabel"
        )

        self.search_input = QLineEdit()
        self.search_input.setObjectName(
            "adminLineEdit"
        )
        self.search_input.setPlaceholderText(
            "Email, name or description..."
        )

        action_label = QLabel(
            "Action:"
        )
        action_label.setObjectName(
            "adminFieldLabel"
        )

        self.action_combo = QComboBox()
        self.action_combo.setObjectName(
            "adminCombo"
        )

        for value, label in self.ACTIONS:
            self.action_combo.addItem(
                label,
                value,
            )

        apply_button = QPushButton(
            "Apply"
        )
        apply_button.setObjectName(
            "adminSecondaryButton"
        )
        apply_button.clicked.connect(
            self.refresh
        )

        self.count_label = QLabel(
            "0 records"
        )
        self.count_label.setObjectName(
            "adminCount"
        )

        filters_layout.addWidget(
            search_label
        )
        filters_layout.addWidget(
            self.search_input,
            1,
        )
        filters_layout.addWidget(
            action_label
        )
        filters_layout.addWidget(
            self.action_combo
        )
        filters_layout.addWidget(
            apply_button
        )
        filters_layout.addStretch()
        filters_layout.addWidget(
            self.count_label
        )

        root.addWidget(filters)

        panel = QFrame()
        panel.setObjectName(
            "adminPanel"
        )

        panel_layout = QVBoxLayout(
            panel
        )
        panel_layout.setContentsMargins(
            18,
            16,
            18,
            18,
        )

        self.table = QTableWidget(
            0,
            5,
        )
        self.table.setObjectName(
            "adminTable"
        )
        self.table.setHorizontalHeaderLabels(
            [
                "Time",
                "Action",
                "User",
                "Email",
                "Description",
            ]
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.table.verticalHeader().setVisible(
            False
        )

        header_view = (
            self.table.horizontalHeader()
        )

        for column in (
            0,
            1,
            2,
            3,
        ):
            header_view.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.ResizeToContents,
            )

        header_view.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.Stretch,
        )

        panel_layout.addWidget(
            self.table
        )

        root.addWidget(
            panel,
            1,
        )

        self.error_label = QLabel()
        self.error_label.setObjectName(
            "adminError"
        )
        self.error_label.setWordWrap(
            True
        )
        self.error_label.hide()

        root.addWidget(
            self.error_label
        )

    def refresh(self):
        self.error_label.hide()

        params = {
            "page_size": 500,
        }

        search = (
            self.search_input
            .text()
            .strip()
        )

        action = (
            self.action_combo
            .currentData()
        )

        if search:
            params["search"] = search

        if action:
            params["action"] = action

        try:
            data = self.api_client.get(
                "/user/users/audit-log/",
                params=params,
            )

            self.logs = (
                data.get(
                    "results",
                    [],
                )
                if isinstance(
                    data,
                    dict,
                )
                else []
            )

            total = (
                data.get(
                    "count",
                    len(self.logs),
                )
                if isinstance(
                    data,
                    dict,
                )
                else len(self.logs)
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self.logs = []
            total = 0

            self.error_label.setText(
                str(error)
            )
            self.error_label.show()

        self._render_table()

        self.count_label.setText(
            f"{total} records"
        )

    def _render_table(self):
        self.table.setRowCount(
            len(self.logs)
        )

        for row, log in enumerate(
            self.logs
        ):
            values = [
                self._format_datetime(
                    log.get(
                        "created_at"
                    )
                ),
                log.get(
                    "action_display"
                )
                or log.get("action")
                or "—",
                log.get(
                    "user_name"
                )
                or "System",
                log.get(
                    "user_email"
                )
                or "—",
                log.get(
                    "description"
                )
                or "—",
            ]

            for column, value in enumerate(
                values
            ):
                item = QTableWidgetItem(
                    str(value)
                )

                if column in (
                    0,
                    1,
                    2,
                    3,
                ):
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self.table.setItem(
                    row,
                    column,
                    item,
                )

    @staticmethod
    def _format_datetime(
        value,
    ):
        if not value:
            return "—"

        try:
            parsed = datetime.fromisoformat(
                str(value).replace(
                    "Z",
                    "+00:00",
                )
            ).astimezone()

            return parsed.strftime(
                "%d %b %Y • %H:%M:%S"
            )

        except (
            TypeError,
            ValueError,
        ):
            return str(value)

    def set_profile(
        self,
        profile,
    ):
        self.profile = profile

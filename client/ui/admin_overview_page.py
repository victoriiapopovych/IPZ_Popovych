from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class AdminOverviewPage(QWidget):
    """System administration dashboard."""

    navigate_requested = Signal(str)

    def __init__(
        self,
        api_client,
        profile,
    ):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.users = []
        self.audit_logs = []

        self.setObjectName(
            "adminOverviewPage"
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
            "System administration"
        )
        title.setObjectName(
            "adminPageTitle"
        )

        subtitle = QLabel(
            "Manage user access, staff accounts and security activity."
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

        stats = QGridLayout()
        stats.setHorizontalSpacing(14)

        self.total_value = QLabel("0")
        self.students_value = QLabel("0")
        self.staff_value = QLabel("0")
        self.blocked_value = QLabel("0")

        cards = [
            (
                "USERS",
                self.total_value,
                "Registered accounts",
                True,
            ),
            (
                "STUDENTS",
                self.students_value,
                "Student accounts",
                False,
            ),
            (
                "STAFF",
                self.staff_value,
                "Teachers and managers",
                False,
            ),
            (
                "BLOCKED",
                self.blocked_value,
                "Restricted accounts",
                False,
            ),
        ]

        for column, (
            caption,
            value,
            description,
            accent,
        ) in enumerate(cards):
            stats.addWidget(
                self._stat_card(
                    caption,
                    value,
                    description,
                    accent,
                ),
                0,
                column,
            )
            stats.setColumnStretch(
                column,
                1,
            )

        root.addLayout(stats)

        panels = QGridLayout()
        panels.setHorizontalSpacing(16)

        panels.addWidget(
            self._actions_panel(),
            0,
            0,
        )
        panels.addWidget(
            self._audit_panel(),
            0,
            1,
        )

        panels.setColumnStretch(
            0,
            1,
        )
        panels.setColumnStretch(
            1,
            1,
        )

        root.addLayout(
            panels,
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

    def _stat_card(
        self,
        caption,
        value_label,
        description,
        accent,
    ):
        card = QFrame()
        card.setObjectName(
            (
                "adminAccentStatCard"
                if accent
                else "adminStatCard"
            )
        )

        layout = QVBoxLayout(card)
        layout.setContentsMargins(
            18,
            14,
            18,
            14,
        )
        layout.setSpacing(3)

        title = QLabel(caption)
        title.setObjectName(
            "adminStatTitle"
        )

        value_label.setObjectName(
            "adminStatValue"
        )

        text = QLabel(description)
        text.setObjectName(
            "adminStatDescription"
        )

        layout.addWidget(title)
        layout.addStretch()
        layout.addWidget(value_label)
        layout.addWidget(text)

        return card

    def _actions_panel(self):
        panel = QFrame()
        panel.setObjectName(
            "adminPanel"
        )

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(
            20,
            18,
            20,
            20,
        )
        layout.setSpacing(12)

        title = QLabel(
            "Administration"
        )
        title.setObjectName(
            "adminSectionTitle"
        )
        layout.addWidget(title)

        rows = [
            (
                "Users & access",
                "Create staff accounts, change roles and control account access.",
                "users",
            ),
            (
                "Audit log",
                "Review authentication and security-sensitive activity.",
                "audit",
            ),
        ]

        for name, description, key in rows:
            row = QFrame()
            row.setObjectName(
                "adminActionRow"
            )

            row_layout = QHBoxLayout(
                row
            )
            row_layout.setContentsMargins(
                14,
                12,
                14,
                12,
            )

            text_layout = QVBoxLayout()
            text_layout.setSpacing(2)

            label = QLabel(name)
            label.setObjectName(
                "adminActionTitle"
            )

            text = QLabel(description)
            text.setObjectName(
                "adminActionText"
            )
            text.setWordWrap(True)

            text_layout.addWidget(label)
            text_layout.addWidget(text)

            button = QPushButton(
                "Open"
            )
            button.setObjectName(
                "adminGhostButton"
            )
            button.clicked.connect(
                lambda checked=False, page=key:
                self.navigate_requested.emit(
                    page
                )
            )

            row_layout.addLayout(
                text_layout,
                1,
            )
            row_layout.addWidget(
                button
            )

            layout.addWidget(row)

        layout.addStretch()

        return panel

    def _audit_panel(self):
        panel = QFrame()
        panel.setObjectName(
            "adminPanel"
        )

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(
            20,
            18,
            20,
            20,
        )
        layout.setSpacing(10)

        top = QHBoxLayout()

        title = QLabel(
            "Recent audit activity"
        )
        title.setObjectName(
            "adminSectionTitle"
        )

        open_button = QPushButton(
            "View audit log"
        )
        open_button.setObjectName(
            "adminGhostButton"
        )
        open_button.clicked.connect(
            lambda:
            self.navigate_requested.emit(
                "audit"
            )
        )

        top.addWidget(title)
        top.addStretch()
        top.addWidget(open_button)

        layout.addLayout(top)

        self.audit_container = QVBoxLayout()
        self.audit_container.setSpacing(8)

        layout.addLayout(
            self.audit_container
        )
        layout.addStretch()

        return panel

    def refresh(self):
        self.error_label.hide()

        errors = []

        self.users = self._load(
            "/user/users/",
            errors,
            params={
                "page_size": 300,
            },
        )

        self.audit_logs = self._load(
            "/user/users/audit-log/",
            errors,
            params={
                "page_size": 8,
            },
        )

        self.total_value.setText(
            str(
                len(
                    self.users
                )
            )
        )

        students = sum(
            1
            for user in self.users
            if user.get("role")
            == "student"
        )

        staff = sum(
            1
            for user in self.users
            if user.get("role")
            in (
                "teacher",
                "academic_manager",
            )
        )

        blocked = sum(
            1
            for user in self.users
            if user.get(
                "is_blocked",
                False,
            )
        )

        self.students_value.setText(
            str(students)
        )
        self.staff_value.setText(
            str(staff)
        )
        self.blocked_value.setText(
            str(blocked)
        )

        self._render_audit()

        if errors:
            self.error_label.setText(
                " • ".join(errors)
            )
            self.error_label.show()

    def _load(
        self,
        endpoint,
        errors,
        params,
    ):
        try:
            data = self.api_client.get(
                endpoint,
                params=params,
            )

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

        except (
            ConnectionError,
            ValueError,
        ) as error:
            errors.append(
                str(error)
            )
            return []

    def _render_audit(self):
        while self.audit_container.count():
            item = (
                self.audit_container
                .takeAt(0)
            )

            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

        if not self.audit_logs:
            empty = QLabel(
                "No audit activity."
            )
            empty.setObjectName(
                "adminEmptyText"
            )
            self.audit_container.addWidget(
                empty
            )
            return

        for log in self.audit_logs[:6]:
            row = QFrame()
            row.setObjectName(
                "adminAuditRow"
            )

            layout = QVBoxLayout(row)
            layout.setContentsMargins(
                12,
                9,
                12,
                9,
            )
            layout.setSpacing(2)

            action = QLabel(
                str(
                    log.get(
                        "action_display"
                    )
                    or log.get(
                        "action"
                    )
                    or "Activity"
                )
            )
            action.setObjectName(
                "adminActionTitle"
            )

            meta = QLabel(
                (
                    f"{log.get('user_email') or 'System'}"
                    f" • "
                    f"{self._format_datetime(log.get('created_at'))}"
                )
            )
            meta.setObjectName(
                "adminActionText"
            )

            description = QLabel(
                str(
                    log.get(
                        "description"
                    )
                    or ""
                )
            )
            description.setObjectName(
                "adminActionText"
            )
            description.setWordWrap(True)

            layout.addWidget(action)
            layout.addWidget(meta)
            layout.addWidget(description)

            self.audit_container.addWidget(
                row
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
                "%d %b %Y • %H:%M"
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

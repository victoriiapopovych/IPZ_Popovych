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
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class AdminUsersPage(QWidget):
    """User and access administration."""

    ROLE_LABELS = {
        "student": "Student",
        "teacher": "Teacher",
        "academic_manager": "Academic Manager",
        "admin": "Admin",
    }

    CREATE_ROLES = [
        ("teacher", "Teacher"),
        (
            "academic_manager",
            "Academic Manager",
        ),
        ("admin", "Admin"),
    ]

    CHANGE_ROLES = [
        ("student", "Student"),
        ("teacher", "Teacher"),
        (
            "academic_manager",
            "Academic Manager",
        ),
        ("admin", "Admin"),
    ]

    def __init__(
        self,
        api_client,
        profile,
    ):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.users = []
        self.departments = []
        self.filtered_users = []

        self.selected_user = None

        self.setObjectName(
            "adminUsersPage"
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
            "Users & access"
        )
        title.setObjectName(
            "adminPageTitle"
        )

        subtitle = QLabel(
            "Create staff accounts, manage roles and control access to StudentHub."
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

        filter_layout = QHBoxLayout(
            filters
        )
        filter_layout.setContentsMargins(
            14,
            10,
            14,
            10,
        )
        filter_layout.setSpacing(10)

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
            "Name or email..."
        )
        self.search_input.textChanged.connect(
            self._apply_filters
        )

        role_label = QLabel(
            "Role:"
        )
        role_label.setObjectName(
            "adminFieldLabel"
        )

        self.role_filter = QComboBox()
        self.role_filter.setObjectName(
            "adminCombo"
        )
        self.role_filter.addItem(
            "All roles",
            None,
        )

        for value, label in self.CHANGE_ROLES:
            self.role_filter.addItem(
                label,
                value,
            )

        self.role_filter.currentIndexChanged.connect(
            self._apply_filters
        )

        self.count_label = QLabel(
            "0 users"
        )
        self.count_label.setObjectName(
            "adminCount"
        )

        filter_layout.addWidget(
            search_label
        )
        filter_layout.addWidget(
            self.search_input,
            1,
        )
        filter_layout.addWidget(
            role_label
        )
        filter_layout.addWidget(
            self.role_filter
        )
        filter_layout.addStretch()
        filter_layout.addWidget(
            self.count_label
        )

        root.addWidget(filters)

        content = QHBoxLayout()
        content.setSpacing(16)

        # =================================================
        # TABLE
        # =================================================

        table_panel = QFrame()
        table_panel.setObjectName(
            "adminPanel"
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

        title = QLabel(
            "User accounts"
        )
        title.setObjectName(
            "adminSectionTitle"
        )

        table_layout.addWidget(title)

        self.table = QTableWidget(
            0,
            5,
        )
        self.table.setObjectName(
            "adminTable"
        )
        self.table.setHorizontalHeaderLabels(
            [
                "User",
                "Email",
                "Role",
                "Access",
                "Joined",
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
            self._user_selected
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
            QHeaderView.ResizeMode.Stretch,
        )

        for column in (
            2,
            3,
            4,
        ):
            header_view.setSectionResizeMode(
                column,
                QHeaderView.ResizeMode.ResizeToContents,
            )

        table_layout.addWidget(
            self.table
        )

        content.addWidget(
            table_panel,
            7,
        )

        # =================================================
        # EDITOR
        # =================================================

        scroll = QScrollArea()
        scroll.setObjectName(
            "adminEditorScroll"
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
        scroll.setWidget(
            self._build_editor()
        )

        content.addWidget(
            scroll,
            4,
        )

        root.addLayout(
            content,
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

    def _build_editor(self):
        panel = QFrame()
        panel.setObjectName(
            "adminEditorPanel"
        )
        panel.setMinimumWidth(350)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(
            20,
            18,
            20,
            20,
        )
        layout.setSpacing(11)

        self.mode_label = QLabel(
            "NEW STAFF ACCOUNT"
        )
        self.mode_label.setObjectName(
            "adminEditorMode"
        )

        self.editor_title = QLabel(
            "Create account"
        )
        self.editor_title.setObjectName(
            "adminEditorTitle"
        )

        self.editor_text = QLabel(
            "Create a teacher, academic manager or administrator account."
        )
        self.editor_text.setObjectName(
            "adminEditorText"
        )
        self.editor_text.setWordWrap(
            True
        )

        layout.addWidget(
            self.mode_label
        )
        layout.addWidget(
            self.editor_title
        )
        layout.addWidget(
            self.editor_text
        )
        layout.addWidget(
            self._separator()
        )

        self.create_fields = QFrame()
        self.create_fields.setObjectName(
            "adminTransparentFrame"
        )

        create_layout = QVBoxLayout(
            self.create_fields
        )
        create_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )
        create_layout.setSpacing(10)

        create_layout.addWidget(
            self._field_label(
                "Email"
            )
        )
        self.email_input = QLineEdit()
        self.email_input.setObjectName(
            "adminLineEdit"
        )
        self.email_input.setPlaceholderText(
            "staff@university.edu"
        )
        create_layout.addWidget(
            self.email_input
        )

        create_layout.addWidget(
            self._field_label(
                "First name"
            )
        )
        self.first_name_input = QLineEdit()
        self.first_name_input.setObjectName(
            "adminLineEdit"
        )
        create_layout.addWidget(
            self.first_name_input
        )

        create_layout.addWidget(
            self._field_label(
                "Last name"
            )
        )
        self.last_name_input = QLineEdit()
        self.last_name_input.setObjectName(
            "adminLineEdit"
        )
        create_layout.addWidget(
            self.last_name_input
        )

        create_layout.addWidget(
            self._field_label(
                "Initial role"
            )
        )
        self.create_role = QComboBox()
        self.create_role.setObjectName(
            "adminCombo"
        )

        for value, label in self.CREATE_ROLES:
            self.create_role.addItem(
                label,
                value,
            )

        self.create_role.currentIndexChanged.connect(
            self._toggle_teacher_fields
        )

        create_layout.addWidget(
            self.create_role
        )

        self.teacher_fields = QFrame()
        self.teacher_fields.setObjectName(
            "adminTransparentFrame"
        )

        teacher_layout = QVBoxLayout(
            self.teacher_fields
        )
        teacher_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )
        teacher_layout.setSpacing(10)

        teacher_layout.addWidget(
            self._field_label(
                "Department"
            )
        )
        self.teacher_department = QComboBox()
        self.teacher_department.setObjectName(
            "adminCombo"
        )
        teacher_layout.addWidget(
            self.teacher_department
        )

        teacher_layout.addWidget(
            self._field_label(
                "Academic title"
            )
        )
        self.academic_title_input = QLineEdit()
        self.academic_title_input.setObjectName(
            "adminLineEdit"
        )
        self.academic_title_input.setPlaceholderText(
            "e.g. Associate Professor"
        )
        teacher_layout.addWidget(
            self.academic_title_input
        )

        create_layout.addWidget(
            self.teacher_fields
        )

        create_layout.addWidget(
            self._field_label(
                "Temporary password"
            )
        )
        self.password_input = QLineEdit()
        self.password_input.setObjectName(
            "adminLineEdit"
        )
        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.password_input.setPlaceholderText(
            "Secure temporary password"
        )
        create_layout.addWidget(
            self.password_input
        )

        layout.addWidget(
            self.create_fields
        )

        self.manage_fields = QFrame()
        self.manage_fields.setObjectName(
            "adminTransparentFrame"
        )

        manage_layout = QVBoxLayout(
            self.manage_fields
        )
        manage_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )
        manage_layout.setSpacing(10)

        self.selected_meta = QLabel()
        self.selected_meta.setObjectName(
            "adminSelectedMeta"
        )
        self.selected_meta.setWordWrap(
            True
        )
        manage_layout.addWidget(
            self.selected_meta
        )

        manage_layout.addWidget(
            self._field_label(
                "Role"
            )
        )

        self.change_role = QComboBox()
        self.change_role.setObjectName(
            "adminCombo"
        )

        for value, label in self.CHANGE_ROLES:
            self.change_role.addItem(
                label,
                value,
            )

        manage_layout.addWidget(
            self.change_role
        )

        self.role_button = QPushButton(
            "Change role"
        )
        self.role_button.setObjectName(
            "adminSecondaryButton"
        )
        self.role_button.clicked.connect(
            self._change_role
        )
        manage_layout.addWidget(
            self.role_button
        )

        self.access_button = QPushButton(
            "Block account"
        )
        self.access_button.setObjectName(
            "adminDangerButton"
        )
        self.access_button.clicked.connect(
            self._toggle_access
        )
        manage_layout.addWidget(
            self.access_button
        )

        self.delete_button = QPushButton(
            "Delete account"
        )
        self.delete_button.setObjectName(
            "adminDangerButton"
        )
        self.delete_button.clicked.connect(
            self._delete_user
        )
        manage_layout.addWidget(
            self.delete_button
        )

        layout.addWidget(
            self.manage_fields
        )

        self.status_label = QLabel()
        self.status_label.setObjectName(
            "adminStatusMessage"
        )
        self.status_label.setWordWrap(
            True
        )
        self.status_label.hide()

        layout.addWidget(
            self.status_label
        )

        actions = QHBoxLayout()

        clear = QPushButton(
            "New account"
        )
        clear.setObjectName(
            "adminSecondaryButton"
        )
        clear.clicked.connect(
            self._clear_selection
        )

        self.create_button = QPushButton(
            "Create account"
        )
        self.create_button.setObjectName(
            "adminPrimaryButton"
        )
        self.create_button.clicked.connect(
            self._create_user
        )

        actions.addWidget(clear)
        actions.addStretch()
        actions.addWidget(
            self.create_button
        )

        layout.addLayout(actions)
        layout.addStretch()

        self.manage_fields.hide()

        self._toggle_teacher_fields()

        return panel

    # =====================================================
    # DATA
    # =====================================================

    def refresh(self):
        selected_id = (
            self.selected_user.get("id")
            if self.selected_user
            else None
        )

        self.error_label.hide()

        errors = []

        self.users = self._load(
            "/user/users/",
            errors,
        )

        self.departments = self._load(
            "/academic/departments/",
            errors,
        )

        self._populate_departments()
        self._apply_filters()

        if selected_id is not None:
            user = next(
                (
                    item
                    for item in self.users
                    if item.get("id")
                    == selected_id
                ),
                None,
            )

            if user is not None:
                self.selected_user = user
                self._show_selected_user(
                    user
                )
            else:
                self._clear_selection()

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
                    "page_size": 300,
                },
            )

            if isinstance(
                data,
                dict,
            ):
                return data.get(
                    "results",
                    [],
                )

            return (
                data
                if isinstance(
                    data,
                    list,
                )
                else []
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            errors.append(
                str(error)
            )
            return []

    def _populate_departments(self):
        current = (
            self.teacher_department
            .currentData()
        )

        self.teacher_department.clear()

        for department in self.departments:
            department_id = department.get(
                "id"
            )

            if department_id is None:
                continue

            abbreviation = (
                department.get(
                    "abbreviation"
                )
            )
            name = (
                department.get(
                    "name"
                )
                or "Department"
            )

            label = (
                f"{abbreviation} • {name}"
                if abbreviation
                else str(name)
            )

            self.teacher_department.addItem(
                label,
                department_id,
            )

        index = (
            self.teacher_department
            .findData(
                current
            )
        )

        if index >= 0:
            self.teacher_department.setCurrentIndex(
                index
            )

    # =====================================================
    # FILTER / TABLE
    # =====================================================

    def _apply_filters(self):
        query = (
            self.search_input
            .text()
            .strip()
            .lower()
        )

        role = (
            self.role_filter
            .currentData()
        )

        self.filtered_users = []

        for user in self.users:
            if query:
                haystack = " ".join(
                    [
                        str(
                            user.get(
                                "first_name"
                            )
                            or ""
                        ),
                        str(
                            user.get(
                                "last_name"
                            )
                            or ""
                        ),
                        str(
                            user.get(
                                "email"
                            )
                            or ""
                        ),
                    ]
                ).lower()

                if query not in haystack:
                    continue

            if (
                role is not None
                and user.get("role")
                != role
            ):
                continue

            self.filtered_users.append(
                user
            )

        self._render_table()

    def _render_table(self):
        self.table.setRowCount(
            len(
                self.filtered_users
            )
        )

        for row, user in enumerate(
            self.filtered_users
        ):
            full_name = (
                f"{user.get('first_name', '')} "
                f"{user.get('last_name', '')}"
            ).strip()

            if not full_name:
                full_name = "User"

            access = (
                "Blocked"
                if user.get(
                    "is_blocked",
                    False,
                )
                else "Active"
            )

            if user.get(
                "is_superuser",
                False,
            ):
                access = "Superuser"

            values = [
                full_name,
                user.get("email")
                or "—",
                self.ROLE_LABELS.get(
                    user.get("role"),
                    str(
                        user.get("role")
                        or "—"
                    ),
                ),
                access,
                self._date_only(
                    user.get(
                        "date_joined"
                    )
                ),
            ]

            for column, value in enumerate(
                values
            ):
                item = QTableWidgetItem(
                    str(value)
                )
                item.setData(
                    Qt.ItemDataRole.UserRole,
                    user.get("id"),
                )

                if column in (
                    2,
                    3,
                    4,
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
            f"{len(self.filtered_users)} users"
        )

    def _user_selected(self):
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

        user = next(
            (
                item
                for item in self.users
                if item.get("id")
                == user_id
            ),
            None,
        )

        if user is None:
            return

        self.selected_user = user
        self._show_selected_user(
            user
        )

    # =====================================================
    # CREATE
    # =====================================================

    def _create_user(self):
        self._hide_status()

        email = (
            self.email_input
            .text()
            .strip()
        )
        first_name = (
            self.first_name_input
            .text()
            .strip()
        )
        last_name = (
            self.last_name_input
            .text()
            .strip()
        )
        password = (
            self.password_input
            .text()
        )
        role = (
            self.create_role
            .currentData()
        )

        if (
            not email
            or not first_name
            or not last_name
            or not password
        ):
            self._show_status(
                "Email, first name, last name and password are required.",
                True,
            )
            return

        payload = {
            "email": email,
            "password": password,
            "first_name": first_name,
            "last_name": last_name,
            "role": role,
        }

        if role == "teacher":
            department = (
                self.teacher_department
                .currentData()
            )

            if department is None:
                self._show_status(
                    "Department is required for a teacher.",
                    True,
                )
                return

            payload[
                "teacher_department"
            ] = department

            payload[
                "academic_title"
            ] = (
                self.academic_title_input
                .text()
                .strip()
            )

        try:
            self.api_client.post(
                "/user/users/",
                payload,
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_status(
                str(error),
                True,
            )
            return

        self._clear_create_form()
        self.refresh()

        self._show_status(
            "Staff account created successfully.",
            False,
        )

    # =====================================================
    # ACCESS ACTIONS
    # =====================================================

    def _show_selected_user(
        self,
        user,
    ):
        self.create_fields.hide()
        self.manage_fields.show()
        self.create_button.hide()

        self.mode_label.setText(
            "ACCOUNT ACCESS"
        )

        name = (
            f"{user.get('first_name', '')} "
            f"{user.get('last_name', '')}"
        ).strip()

        self.editor_title.setText(
            name or "User"
        )

        role = self.ROLE_LABELS.get(
            user.get("role"),
            str(
                user.get("role")
                or "—"
            ),
        )

        self.editor_text.setText(
            "Manage the selected account. "
            "Changes are recorded in the audit log."
        )

        self.selected_meta.setText(
            (
                f"{user.get('email') or '—'}\n"
                f"Current role: {role}"
            )
        )

        index = (
            self.change_role
            .findData(
                user.get("role")
            )
        )

        if index >= 0:
            self.change_role.setCurrentIndex(
                index
            )

        blocked = bool(
            user.get(
                "is_blocked",
                False,
            )
        )

        self.access_button.setText(
            (
                "Unblock account"
                if blocked
                else "Block account"
            )
        )

        protected = (
            bool(
                user.get(
                    "is_superuser",
                    False,
                )
            )
            or user.get("id")
            == self.profile.get("id")
        )

        self.role_button.setEnabled(
            not protected
        )
        self.access_button.setEnabled(
            not protected
        )
        self.delete_button.setEnabled(
            not protected
        )

        if protected:
            self.selected_meta.setText(
                self.selected_meta.text()
                + "\nProtected account"
            )

        self._hide_status()

    def _change_role(self):
        if self.selected_user is None:
            return

        role = (
            self.change_role
            .currentData()
        )

        if (
            role
            == self.selected_user.get(
                "role"
            )
        ):
            self._show_status(
                "User already has this role.",
                True,
            )
            return

        try:
            self.api_client.patch(
                (
                    "/user/users/"
                    f"{self.selected_user['id']}/"
                    "change-role/"
                ),
                {
                    "role": role,
                },
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_status(
                str(error),
                True,
            )
            return

        self.refresh()

        self._show_status(
            "Role changed successfully.",
            False,
        )

    def _toggle_access(self):
        if self.selected_user is None:
            return

        blocked = bool(
            self.selected_user.get(
                "is_blocked",
                False,
            )
        )

        action = (
            "unblock"
            if blocked
            else "block"
        )

        try:
            self.api_client.patch(
                (
                    "/user/users/"
                    f"{self.selected_user['id']}/"
                    f"{action}/"
                ),
                {},
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_status(
                str(error),
                True,
            )
            return

        self.refresh()

        self._show_status(
            (
                "Account unblocked."
                if blocked
                else "Account blocked."
            ),
            False,
        )

    def _delete_user(self):
        if self.selected_user is None:
            return

        answer = QMessageBox.question(
            self,
            "Delete account",
            (
                "Delete "
                f"{self.selected_user.get('email', 'this account')}?\n\n"
                "This action cannot be undone."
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
                    "/user/users/"
                    f"{self.selected_user['id']}/"
                )
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_status(
                str(error),
                True,
            )
            return

        self.selected_user = None
        self._clear_selection()
        self.refresh()

        self._show_status(
            "Account deleted.",
            False,
        )

    # =====================================================
    # EDITOR MODE
    # =====================================================

    def _clear_selection(self):
        self.selected_user = None

        self.table.clearSelection()

        self.manage_fields.hide()
        self.create_fields.show()
        self.create_button.show()

        self.mode_label.setText(
            "NEW STAFF ACCOUNT"
        )
        self.editor_title.setText(
            "Create account"
        )
        self.editor_text.setText(
            "Create a teacher, academic manager or administrator account."
        )

        self._hide_status()

    def _clear_create_form(self):
        self.email_input.clear()
        self.first_name_input.clear()
        self.last_name_input.clear()
        self.password_input.clear()
        self.academic_title_input.clear()

        if self.create_role.count():
            self.create_role.setCurrentIndex(
                0
            )

        self._toggle_teacher_fields()

    def _toggle_teacher_fields(self):
        self.teacher_fields.setVisible(
            self.create_role.currentData()
            == "teacher"
        )

    # =====================================================
    # HELPERS
    # =====================================================

    @staticmethod
    def _field_label(
        text,
    ):
        label = QLabel(text)
        label.setObjectName(
            "adminFieldLabel"
        )
        return label

    @staticmethod
    def _separator():
        line = QFrame()
        line.setObjectName(
            "adminSeparator"
        )
        line.setFixedHeight(1)
        return line

    def _show_status(
        self,
        text,
        error,
    ):
        self.status_label.setText(
            text
        )

        self.status_label.setProperty(
            "status",
            (
                "error"
                if error
                else "success"
            ),
        )

        self.status_label.style().unpolish(
            self.status_label
        )
        self.status_label.style().polish(
            self.status_label
        )
        self.status_label.show()

    def _hide_status(self):
        self.status_label.hide()

    @staticmethod
    def _date_only(
        value,
    ):
        if not value:
            return "—"

        return str(value)[:10]

    def set_profile(
        self,
        profile,
    ):
        self.profile = profile

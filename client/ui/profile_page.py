from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class ProfilePage(QWidget):
    profile_updated = Signal(dict)

    def __init__(
        self,
        api_client,
        profile,
    ):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.setObjectName("profilePage")

        self._build_ui()
        self._fill_fields()

    # =====================================================
    # UI
    # =====================================================

    def _build_ui(self):
        root_layout = QVBoxLayout(self)

        root_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        self.scroll = QScrollArea()

        self.scroll.setObjectName(
            "profileScroll"
        )

        self.scroll.setWidgetResizable(
            True
        )

        self.scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        content = QWidget()

        content.setObjectName(
            "profileContent"
        )

        content_layout = QVBoxLayout(
            content
        )

        content_layout.setContentsMargins(
            30,
            26,
            30,
            32,
        )

        content_layout.setSpacing(
            18
        )

        # =================================================
        # PAGE HEADER
        # =================================================

        header_layout = QVBoxLayout()

        header_layout.setSpacing(
            5
        )

        title = QLabel(
            "Personal information"
        )

        title.setObjectName(
            "profilePageTitle"
        )

        subtitle = QLabel(
            "Manage your personal information "
            "and view your academic details."
        )

        subtitle.setObjectName(
            "profilePageSubtitle"
        )

        header_layout.addWidget(
            title
        )

        header_layout.addWidget(
            subtitle
        )

        content_layout.addLayout(
            header_layout
        )

        # =================================================
        # MAIN COLUMNS
        # =================================================

        columns_layout = QHBoxLayout()

        columns_layout.setSpacing(
            18
        )

        personal_card = (
            self._create_personal_card()
        )

        academic_card = (
            self._create_academic_card()
        )

        columns_layout.addWidget(
            personal_card,
            3,
        )

        columns_layout.addWidget(
            academic_card,
            2,
        )

        content_layout.addLayout(
            columns_layout
        )

        content_layout.addStretch()

        self.scroll.setWidget(
            content
        )

        root_layout.addWidget(
            self.scroll
        )

    # =====================================================
    # PERSONAL CARD
    # =====================================================

    def _create_personal_card(self):
        card = QFrame()

        card.setObjectName(
            "personalProfileCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            24,
            22,
            24,
            22,
        )

        layout.setSpacing(
            16
        )

        # Header
        card_label = QLabel(
            "PERSONAL DETAILS"
        )

        card_label.setObjectName(
            "profileCardLabel"
        )

        card_title = QLabel(
            "Your information"
        )

        card_title.setObjectName(
            "profileSectionTitle"
        )

        card_description = QLabel(
            "You can update these fields at any time."
        )

        card_description.setObjectName(
            "profileCardDescription"
        )

        layout.addWidget(
            card_label
        )

        layout.addWidget(
            card_title
        )

        layout.addWidget(
            card_description
        )

        layout.addSpacing(
            6
        )

        # Fields grid
        form = QGridLayout()

        form.setHorizontalSpacing(
            14
        )

        form.setVerticalSpacing(
            14
        )

        form.setColumnStretch(
            0,
            1,
        )

        form.setColumnStretch(
            1,
            1,
        )

        self.first_name_input = (
            self._editable_field()
        )

        self.last_name_input = (
            self._editable_field()
        )

        self._add_form_field(
            form,
            0,
            0,
            "First name",
            self.first_name_input,
        )

        self._add_form_field(
            form,
            0,
            1,
            "Last name",
            self.last_name_input,
        )

        role = self.profile.get(
            "role"
        )

        self.date_of_birth_input = None
        self.phone_input = None
        self.telegram_input = None
        self.academic_title_input = None

        if role == "student":
            self.date_of_birth_input = (
                self._editable_field()
            )

            self.date_of_birth_input.setPlaceholderText(
                "YYYY-MM-DD"
            )

            self.phone_input = (
                self._editable_field()
            )

            self.phone_input.setPlaceholderText(
                "+380..."
            )

            self.telegram_input = (
                self._editable_field()
            )

            self.telegram_input.setPlaceholderText(
                "@username"
            )

            self._add_form_field(
                form,
                1,
                0,
                "Date of birth",
                self.date_of_birth_input,
            )

            self._add_form_field(
                form,
                1,
                1,
                "Phone number",
                self.phone_input,
            )

            self._add_form_field(
                form,
                2,
                0,
                "Telegram",
                self.telegram_input,
            )

        elif role == "teacher":
            self.academic_title_input = (
                self._editable_field()
            )

            self.phone_input = (
                self._editable_field()
            )

            self._add_form_field(
                form,
                1,
                0,
                "Academic title",
                self.academic_title_input,
            )

            self._add_form_field(
                form,
                1,
                1,
                "Phone number",
                self.phone_input,
            )

        layout.addLayout(
            form
        )

        # Bio
        if role in [
            "student",
            "teacher",
        ]:
            bio_label = QLabel(
                "Bio"
            )

            bio_label.setObjectName(
                "profileFieldLabel"
            )

            self.bio_input = (
                QPlainTextEdit()
            )

            self.bio_input.setObjectName(
                "profileBio"
            )

            self.bio_input.setPlaceholderText(
                "Write a short description "
                "about yourself..."
            )

            self.bio_input.setMinimumHeight(
                120
            )

            self.bio_input.setMaximumHeight(
                150
            )

            layout.addWidget(
                bio_label
            )

            layout.addWidget(
                self.bio_input
            )

        else:
            self.bio_input = None

        # =================================================
        # STATUS AND SAVE ACTION
        # =================================================

        actions = QHBoxLayout()

        actions.setContentsMargins(
            0,
            4,
            0,
            0,
        )

        actions.setSpacing(
            12
        )

        self.status_label = QLabel()

        self.status_label.setObjectName(
            "profileStatusMessage"
        )

        self.status_label.hide()

        self.status_label.setAlignment(
            Qt.AlignmentFlag.AlignVCenter
        )

        actions.addWidget(
            self.status_label
        )

        actions.addStretch()

        self.save_button = QPushButton(
            "Save changes"
        )

        self.save_button.setObjectName(
            "saveProfileButton"
        )

        self.save_button.setFixedSize(
            170,
            42,
        )

        self.save_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.save_button.clicked.connect(
            self._save_profile
        )

        actions.addWidget(
            self.save_button
        )

        layout.addLayout(
            actions
        )

        return card

    # =====================================================
    # ACADEMIC CARD
    # =====================================================

    def _create_academic_card(self):
        card = QFrame()

        card.setObjectName(
            "academicProfileCard"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            24,
            22,
            24,
            22,
        )

        layout.setSpacing(
            15
        )

        card_label = QLabel(
            "ACADEMIC INFORMATION"
        )

        card_label.setObjectName(
            "profileCardLabel"
        )

        card_title = QLabel(
            "University details"
        )

        card_title.setObjectName(
            "profileSectionTitle"
        )

        card_description = QLabel(
            "These fields are managed "
            "by the university."
        )

        card_description.setObjectName(
            "profileCardDescription"
        )

        layout.addWidget(
            card_label
        )

        layout.addWidget(
            card_title
        )

        layout.addWidget(
            card_description
        )

        layout.addSpacing(
            8
        )

        self.email_input = (
            self._readonly_field()
        )

        self.role_input = (
            self._readonly_field()
        )

        layout.addWidget(
            self._field_container(
                "University email",
                self.email_input,
            )
        )

        layout.addWidget(
            self._field_container(
                "Role",
                self.role_input,
            )
        )

        role = self.profile.get(
            "role"
        )

        self.student_number_input = None
        self.group_input = None
        self.department_input = None

        if role == "student":
            self.student_number_input = (
                self._readonly_field()
            )

            self.group_input = (
                self._readonly_field()
            )

            layout.addWidget(
                self._field_container(
                    "Student number",
                    self.student_number_input,
                )
            )

            layout.addWidget(
                self._field_container(
                    "Academic group",
                    self.group_input,
                )
            )

        elif role == "teacher":
            self.department_input = (
                self._readonly_field()
            )

            layout.addWidget(
                self._field_container(
                    "Department",
                    self.department_input,
                )
            )

        # Info box
        info_box = QFrame()

        info_box.setObjectName(
            "academicInfoBox"
        )

        info_layout = QVBoxLayout(
            info_box
        )

        info_layout.setContentsMargins(
            14,
            12,
            14,
            12,
        )

        info_title = QLabel(
            "University managed"
        )

        info_title.setObjectName(
            "academicInfoTitle"
        )

        info_text = QLabel(
            "Academic information cannot be "
            "changed from your personal profile."
        )

        info_text.setObjectName(
            "academicInfoText"
        )

        info_text.setWordWrap(
            True
        )

        info_layout.addWidget(
            info_title
        )

        info_layout.addWidget(
            info_text
        )

        layout.addSpacing(
            5
        )

        layout.addWidget(
            info_box
        )

        layout.addStretch()

        return card

    # =====================================================
    # FIELD HELPERS
    # =====================================================

    def _add_form_field(
        self,
        layout,
        row,
        column,
        title,
        field,
    ):
        layout.addWidget(
            self._field_container(
                title,
                field,
            ),
            row,
            column,
        )

    def _field_container(
        self,
        title,
        field,
    ):
        container = QWidget()

        container_layout = QVBoxLayout(
            container
        )

        container_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        container_layout.setSpacing(
            6
        )

        label = QLabel(
            title
        )

        label.setObjectName(
            "profileFieldLabel"
        )

        container_layout.addWidget(
            label
        )

        container_layout.addWidget(
            field
        )

        return container

    @staticmethod
    def _editable_field():
        field = QLineEdit()

        field.setObjectName(
            "profileField"
        )

        field.setMinimumHeight(
            44
        )

        return field

    @staticmethod
    def _readonly_field():
        field = QLineEdit()

        field.setObjectName(
            "readOnlyField"
        )

        field.setMinimumHeight(
            44
        )

        field.setReadOnly(
            True
        )

        return field

    # =====================================================
    # LOAD
    # =====================================================

    def _fill_fields(self):
        self.first_name_input.setText(
            self.profile.get(
                "first_name",
                "",
            )
        )

        self.last_name_input.setText(
            self.profile.get(
                "last_name",
                "",
            )
        )

        self.email_input.setText(
            self.profile.get(
                "email",
                "",
            )
        )

        role = self.profile.get(
            "role",
            "",
        )

        self.role_input.setText(
            role
            .replace("_", " ")
            .title()
        )

        if role == "student":
            student = (
                self.profile.get(
                    "student_profile"
                )
                or {}
            )

            self.student_number_input.setText(
                student.get(
                    "student_number",
                    "",
                )
            )

            self.group_input.setText(
                student.get(
                    "group_name",
                    "",
                )
            )

            self.date_of_birth_input.setText(
                student.get(
                    "date_of_birth",
                    "",
                )
                or ""
            )

            self.phone_input.setText(
                student.get(
                    "phone_number",
                    "",
                )
            )

            self.telegram_input.setText(
                student.get(
                    "telegram",
                    "",
                )
            )

            self.bio_input.setPlainText(
                student.get(
                    "bio",
                    "",
                )
            )

        elif role == "teacher":
            teacher = (
                self.profile.get(
                    "teacher_profile"
                )
                or {}
            )

            self.department_input.setText(
                teacher.get(
                    "department_name",
                    "",
                )
            )

            self.academic_title_input.setText(
                teacher.get(
                    "academic_title",
                    "",
                )
            )

            self.phone_input.setText(
                teacher.get(
                    "phone_number",
                    "",
                )
            )

            self.bio_input.setPlainText(
                teacher.get(
                    "bio",
                    "",
                )
            )

    # =====================================================
    # PAYLOAD
    # =====================================================

    def _build_payload(self):
        payload = {
            "first_name":
                self.first_name_input
                .text()
                .strip(),

            "last_name":
                self.last_name_input
                .text()
                .strip(),
        }

        role = self.profile.get(
            "role"
        )

        if role == "student":
            payload[
                "student_profile"
            ] = {
                "date_of_birth":
                    self.date_of_birth_input
                    .text()
                    .strip()
                    or None,

                "phone_number":
                    self.phone_input
                    .text()
                    .strip(),

                "telegram":
                    self.telegram_input
                    .text()
                    .strip(),

                "bio":
                    self.bio_input
                    .toPlainText()
                    .strip(),
            }

        elif role == "teacher":
            payload[
                "teacher_profile"
            ] = {
                "academic_title":
                    self.academic_title_input
                    .text()
                    .strip(),

                "phone_number":
                    self.phone_input
                    .text()
                    .strip(),

                "bio":
                    self.bio_input
                    .toPlainText()
                    .strip(),
            }

        return payload

    # =====================================================
    # SAVE
    # =====================================================

    def _save_profile(self):
        self.status_label.hide()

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

        if not first_name:
            self._show_error(
                "First name cannot be empty."
            )
            return

        if not last_name:
            self._show_error(
                "Last name cannot be empty."
            )
            return

        self.save_button.setEnabled(
            False
        )

        self.save_button.setText(
            "Saving..."
        )

        try:
            updated = (
                self.api_client
                .update_profile(
                    self._build_payload()
                )
            )

            self.profile = updated

            self._fill_fields()

            self._show_success(
                "Profile updated successfully."
            )

            self.profile_updated.emit(
                updated
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_error(
                str(error)
            )

        finally:
            self.save_button.setEnabled(
                True
            )

            self.save_button.setText(
                "Save changes"
            )

    # =====================================================
    # STATUS
    # =====================================================

    def _show_success(
        self,
        message,
    ):
        self.status_label.setProperty(
            "status",
            "success",
        )

        self.status_label.setText(
            f"✓  {message}"
        )

        self._refresh_status_style()

        self.status_label.show()

    def _show_error(
        self,
        message,
    ):
        self.status_label.setProperty(
            "status",
            "error",
        )

        self.status_label.setText(
            f"×  {message}"
        )

        self._refresh_status_style()

        self.status_label.show()

    def _refresh_status_style(self):
        self.status_label.style().unpolish(
            self.status_label
        )

        self.status_label.style().polish(
            self.status_label
        )

        self.status_label.update()
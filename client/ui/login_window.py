from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ui.main_window import MainWindow


class LoginWindow(QWidget):
    def __init__(self, api_client):
        super().__init__()

        self.api_client = api_client
        self.main_window = None
        self.password_visible = False

        self.setObjectName("authRoot")
        self.setWindowTitle("StudentHub")

        self.setMinimumSize(560, 700)
        self.resize(560, 700)

        self._build_ui()
        self._connect_signals()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            40,
            35,
            40,
            30,
        )

        main_layout.setSpacing(0)

        main_layout.addStretch()

        card = QFrame()
        card.setObjectName("loginCard")

        card.setFixedWidth(455)

        card_layout = QVBoxLayout(card)

        card_layout.setContentsMargins(
            42,
            38,
            42,
            34,
        )

        card_layout.setSpacing(12)

        brand_label = QLabel("STUDENTHUB")
        brand_label.setObjectName("brandSmall")
        brand_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title_label = QLabel(
            "Welcome back"
        )
        title_label.setObjectName(
            "titleLabel"
        )

        title_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        subtitle_label = QLabel(
            "Sign in to continue to your academic space"
        )

        subtitle_label.setObjectName(
            "subtitleLabel"
        )

        subtitle_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        subtitle_label.setWordWrap(False)

        card_layout.addWidget(
            brand_label
        )

        card_layout.addSpacing(6)

        card_layout.addWidget(
            title_label
        )

        card_layout.addWidget(
            subtitle_label
        )

        card_layout.addSpacing(28)

        email_label = QLabel(
            "Email"
        )

        email_label.setObjectName(
            "fieldLabel"
        )

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("")

        self.email_input.setClearButtonEnabled(
            True
        )

        self.email_input.setMinimumHeight(
            48
        )

        card_layout.addWidget(
            email_label
        )

        card_layout.addWidget(
            self.email_input
        )

        card_layout.addSpacing(8)

        password_label = QLabel(
            "Password"
        )

        password_label.setObjectName(
            "fieldLabel"
        )

        card_layout.addWidget(
            password_label
        )

        password_layout = QHBoxLayout()
        password_layout.setSpacing(8)

        self.password_input = QLineEdit()

        self.password_input.setPlaceholderText(
            ""
        )

        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.password_input.setMinimumHeight(
            48
        )

        self.show_password_button = QPushButton(
            "👁"
        )

        self.show_password_button.setObjectName(
            "eyeButton"
        )

        self.show_password_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        password_layout.addWidget(
            self.password_input,
            1,
        )

        password_layout.addWidget(
            self.show_password_button
        )

        card_layout.addLayout(
            password_layout
        )

        self.error_label = QLabel()

        self.error_label.setObjectName(
            "errorLabel"
        )

        self.error_label.setWordWrap(True)
        self.error_label.hide()

        card_layout.addWidget(
            self.error_label
        )

        card_layout.addSpacing(12)

        self.login_button = QPushButton(
            "Sign In"
        )

        self.login_button.setObjectName(
            "primaryButton"
        )

        self.login_button.setMinimumHeight(
            50
        )

        self.login_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        card_layout.addWidget(
            self.login_button
        )

        card_layout.addSpacing(12)

        footer_label = QLabel(
            "Secure university access"
        )

        footer_label.setObjectName(
            "footerLabel"
        )

        footer_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        card_layout.addWidget(
            footer_label
        )

        main_layout.addWidget(
            card,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        main_layout.addStretch()

    def _connect_signals(self):
        self.login_button.clicked.connect(
            self._handle_login
        )

        self.password_input.returnPressed.connect(
            self._handle_login
        )

        self.email_input.returnPressed.connect(
            self.password_input.setFocus
        )

        self.show_password_button.clicked.connect(
            self._toggle_password
        )

    def _toggle_password(self):
        self.password_visible = (
            not self.password_visible
        )

        if self.password_visible:
            self.password_input.setEchoMode(
                QLineEdit.EchoMode.Normal
            )

            self.show_password_button.setText(
                "🙈"
            )

        else:
            self.password_input.setEchoMode(
                QLineEdit.EchoMode.Password
            )

            self.show_password_button.setText(
                "👁"
            )

    def _handle_login(self):
        email = self.email_input.text().strip()
        password = self.password_input.text()

        self.error_label.hide()

        if not email:
            self._show_error(
                "Enter your email."
            )

            self.email_input.setFocus()
            return

        if not password:
            self._show_error(
                "Enter your password."
            )

            self.password_input.setFocus()
            return

        self.login_button.setEnabled(False)
        self.login_button.setText(
            "Signing in..."
        )

        try:
            self.api_client.login(
                email=email,
                password=password,
            )

            profile = (
                self.api_client.get_profile()
            )

            self.main_window = MainWindow(
                api_client=self.api_client,
                profile=profile,
            )

            self.main_window.logout_requested.connect(
                self._handle_logout
            )

            self.main_window.show()
            self.hide()

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_error(
                str(error)
            )

        finally:
            self.login_button.setEnabled(True)
            self.login_button.setText(
                "Sign In"
            )

    def _handle_logout(self):
        self.api_client.logout()

        if self.main_window is not None:
            self.main_window.close()
            self.main_window = None

        self.password_input.clear()
        self.error_label.hide()

        self.show()

    def _show_error(self, message):
        self.error_label.setText(
            message
        )

        self.error_label.show()
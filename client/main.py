import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from api import ApiClient
from ui.login_window import LoginWindow


def load_styles(app):
    style_path = (
        Path(__file__).parent
        / "styles"
        / "styles.qss"
    )

    if style_path.exists():
        with open(
            style_path,
            "r",
            encoding="utf-8",
        ) as file:
            app.setStyleSheet(
                file.read()
            )


def main():
    app = QApplication(sys.argv)

    app.setStyle("Fusion")

    load_styles(app)

    api_client = ApiClient()

    login_window = LoginWindow(
        api_client=api_client
    )

    login_window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
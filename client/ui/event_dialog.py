from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)


class EventDetailsDialog(QDialog):
    """Reusable event details window.

    The dialog is intentionally kept alive and hidden instead of destroyed.
    This avoids Qt object-lifetime issues when opening/closing it repeatedly.
    """

    def __init__(self, parent=None):
        # Keep this dialog independent from MainWindow lifetime.
        super().__init__(None)

        self._owner = parent
        self.event = {}

        self.setObjectName("eventDialog")
        self.setWindowTitle("Event details")
        self.setWindowFlag(Qt.WindowType.Dialog, True)
        self.setWindowFlag(Qt.WindowType.WindowCloseButtonHint, True)
        self.setModal(False)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)

        self.setMinimumSize(620, 500)
        self.resize(660, 540)

        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 26, 28, 24)
        root.setSpacing(16)

        top = QHBoxLayout()

        self.category_label = QLabel("Other")
        self.category_label.setObjectName("eventDialogCategory")
        top.addWidget(self.category_label)

        top.addStretch()

        self.important_label = QLabel("IMPORTANT")
        self.important_label.setObjectName("eventDialogImportant")
        self.important_label.hide()
        top.addWidget(self.important_label)

        root.addLayout(top)

        self.title_label = QLabel("University event")
        self.title_label.setObjectName("eventDialogTitle")
        self.title_label.setWordWrap(True)
        root.addWidget(self.title_label)

        separator = QFrame()
        separator.setObjectName("eventDialogSeparator")
        separator.setFixedHeight(1)
        root.addWidget(separator)

        self.date_value = self._info_block(root, "DATE & TIME")
        self.end_frame, self.end_value = self._optional_info_block(root, "ENDS")
        self.location_value = self._info_block(root, "LOCATION")

        description_caption = QLabel("DESCRIPTION")
        description_caption.setObjectName("eventDialogCaption")
        root.addWidget(description_caption)

        self.description_label = QLabel("No description.")
        self.description_label.setObjectName("eventDialogDescription")
        self.description_label.setWordWrap(True)
        self.description_label.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft
        )
        self.description_label.setMinimumHeight(90)
        root.addWidget(self.description_label, 1)

        actions = QHBoxLayout()
        actions.addStretch()

        close_button = QPushButton("Close")
        close_button.setObjectName("dialogCloseButton")
        close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        close_button.clicked.connect(self.hide)
        actions.addWidget(close_button)

        root.addLayout(actions)

    def _info_block(self, root, caption):
        frame = QFrame()
        frame.setObjectName("eventDialogInfo")

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(4)

        caption_label = QLabel(caption)
        caption_label.setObjectName("eventDialogCaption")
        layout.addWidget(caption_label)

        value_label = QLabel("—")
        value_label.setObjectName("eventDialogValue")
        value_label.setWordWrap(True)
        layout.addWidget(value_label)

        root.addWidget(frame)
        return value_label

    def _optional_info_block(self, root, caption):
        frame = QFrame()
        frame.setObjectName("eventDialogInfo")

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(4)

        caption_label = QLabel(caption)
        caption_label.setObjectName("eventDialogCaption")
        layout.addWidget(caption_label)

        value_label = QLabel("—")
        value_label.setObjectName("eventDialogValue")
        value_label.setWordWrap(True)
        layout.addWidget(value_label)

        root.addWidget(frame)
        return frame, value_label

    def set_event(self, event):
        self.event = event if isinstance(event, dict) else {}

        self.category_label.setText(
            self._format_category(self.event.get("category"))
        )
        self.title_label.setText(
            self._safe_text(self.event.get("title"), "University event")
        )
        self.date_value.setText(
            self._format_datetime(self.event.get("starts_at"))
        )
        self.location_value.setText(
            self._safe_text(self.event.get("location"), "Not specified")
        )
        self.description_label.setText(
            self._safe_text(self.event.get("description"), "No description.")
        )

        ends_at = self.event.get("ends_at")
        if ends_at:
            self.end_value.setText(self._format_datetime(ends_at))
            self.end_frame.show()
        else:
            self.end_value.setText("—")
            self.end_frame.hide()

        self.important_label.setVisible(self._is_important(self.event))

        # Adjust title each time so the OS window is clearly identifiable.
        event_title = self._safe_text(self.event.get("title"), "Event")
        self.setWindowTitle(f"Event details — {event_title}")

    def show_event(self, event):
        self.set_event(event)
        self.show()

    def closeEvent(self, event):
        # Never destroy the window from the title-bar X either.
        event.ignore()
        self.hide()

    @staticmethod
    def _is_important(event):
        return bool(
            event.get(
                "important",
                event.get("is_important", False),
            )
        )

    @staticmethod
    def _safe_text(value, default):
        if value is None:
            return default
        text = str(value).strip()
        return text or default

    @staticmethod
    def _format_category(category):
        if not category:
            return "Other"
        return str(category).replace("_", " ").title()

    @staticmethod
    def _format_datetime(value):
        if not value:
            return "Not specified"

        try:
            parsed = datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            )
            return parsed.astimezone().strftime("%d %B %Y, %H:%M")
        except (ValueError, TypeError):
            return str(value)

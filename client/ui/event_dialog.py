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
    """Styled dialog for displaying university event details."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.event = {}

        self.setObjectName("eventDialog")
        self.setWindowTitle("Event details")

        self.setModal(True)

        self.setMinimumSize(650, 540)
        self.resize(680, 570)

        self.setWindowFlag(
            Qt.WindowType.WindowContextHelpButtonHint,
            False,
        )

        self._build_ui()

    # =====================================================
    # UI
    # =====================================================

    def _build_ui(self):
        root = QVBoxLayout(self)

        root.setContentsMargins(
            28,
            26,
            28,
            24,
        )

        root.setSpacing(16)

        # =================================================
        # HEADER
        # =================================================

        header = QFrame()

        header.setObjectName(
            "eventDialogHeader"
        )

        header_layout = QVBoxLayout(
            header
        )

        header_layout.setContentsMargins(
            20,
            18,
            20,
            18,
        )

        header_layout.setSpacing(
            10
        )

        badges = QHBoxLayout()

        self.category_label = QLabel(
            "Other"
        )

        self.category_label.setObjectName(
            "eventDialogCategory"
        )

        badges.addWidget(
            self.category_label
        )

        badges.addStretch()

        self.important_label = QLabel(
            "IMPORTANT"
        )

        self.important_label.setObjectName(
            "eventDialogImportant"
        )

        self.important_label.hide()

        badges.addWidget(
            self.important_label
        )

        header_layout.addLayout(
            badges
        )

        self.title_label = QLabel(
            "University event"
        )

        self.title_label.setObjectName(
            "eventDialogTitle"
        )

        self.title_label.setWordWrap(
            True
        )

        header_layout.addWidget(
            self.title_label
        )

        subtitle = QLabel(
            "University event information"
        )

        subtitle.setObjectName(
            "eventDialogSubtitle"
        )

        header_layout.addWidget(
            subtitle
        )

        root.addWidget(
            header
        )

        # =================================================
        # DATE AND END
        # =================================================

        time_row = QHBoxLayout()

        time_row.setSpacing(
            12
        )

        self.start_frame, self.date_value = (
            self._create_info_card(
                "STARTS"
            )
        )

        self.end_frame, self.end_value = (
            self._create_info_card(
                "ENDS"
            )
        )

        time_row.addWidget(
            self.start_frame,
            1,
        )

        time_row.addWidget(
            self.end_frame,
            1,
        )

        root.addLayout(
            time_row
        )

        # =================================================
        # LOCATION
        # =================================================

        (
            self.location_frame,
            self.location_value,
        ) = self._create_info_card(
            "LOCATION"
        )

        root.addWidget(
            self.location_frame
        )

        # =================================================
        # DESCRIPTION
        # =================================================

        description_card = QFrame()

        description_card.setObjectName(
            "eventDialogDescriptionCard"
        )

        description_layout = QVBoxLayout(
            description_card
        )

        description_layout.setContentsMargins(
            16,
            14,
            16,
            16,
        )

        description_layout.setSpacing(
            8
        )

        description_caption = QLabel(
            "DESCRIPTION"
        )

        description_caption.setObjectName(
            "eventDialogCaption"
        )

        self.description_label = QLabel(
            "No description."
        )

        self.description_label.setObjectName(
            "eventDialogDescription"
        )

        self.description_label.setWordWrap(
            True
        )

        self.description_label.setAlignment(
            Qt.AlignmentFlag.AlignTop
            | Qt.AlignmentFlag.AlignLeft
        )

        self.description_label.setMinimumHeight(
            90
        )

        description_layout.addWidget(
            description_caption
        )

        description_layout.addWidget(
            self.description_label,
            1,
        )

        root.addWidget(
            description_card,
            1,
        )

        # =================================================
        # FOOTER
        # =================================================

        footer_separator = QFrame()

        footer_separator.setObjectName(
            "eventDialogFooterSeparator"
        )

        footer_separator.setFixedHeight(
            1
        )

        root.addWidget(
            footer_separator
        )

        actions = QHBoxLayout()

        hint = QLabel(
            "StudentHub • University Events"
        )

        hint.setObjectName(
            "eventDialogFooterText"
        )

        actions.addWidget(
            hint
        )

        actions.addStretch()

        close_button = QPushButton(
            "Close"
        )

        close_button.setObjectName(
            "dialogCloseButton"
        )

        close_button.setFixedSize(
            120,
            40,
        )

        close_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        close_button.clicked.connect(
            self.accept
        )

        actions.addWidget(
            close_button
        )

        root.addLayout(
            actions
        )

    # =====================================================
    # INFO CARD
    # =====================================================

    @staticmethod
    def _create_info_card(
        caption,
    ):
        frame = QFrame()

        frame.setObjectName(
            "eventDialogInfo"
        )

        layout = QVBoxLayout(
            frame
        )

        layout.setContentsMargins(
            16,
            12,
            16,
            12,
        )

        layout.setSpacing(
            5
        )

        caption_label = QLabel(
            caption
        )

        caption_label.setObjectName(
            "eventDialogCaption"
        )

        value_label = QLabel(
            "—"
        )

        value_label.setObjectName(
            "eventDialogValue"
        )

        value_label.setWordWrap(
            True
        )

        layout.addWidget(
            caption_label
        )

        layout.addWidget(
            value_label
        )

        return frame, value_label

    # =====================================================
    # EVENT DATA
    # =====================================================

    def set_event(
        self,
        event,
    ):
        self.event = (
            event
            if isinstance(
                event,
                dict,
            )
            else {}
        )

        self.category_label.setText(
            self._format_category(
                self.event.get(
                    "category"
                )
            )
        )

        event_title = self._safe_text(
            self.event.get(
                "title"
            ),
            "University event",
        )

        self.title_label.setText(
            event_title
        )

        self.date_value.setText(
            self._format_datetime(
                self.event.get(
                    "starts_at"
                )
            )
        )

        ends_at = self.event.get(
            "ends_at"
        )

        if ends_at:
            self.end_value.setText(
                self._format_datetime(
                    ends_at
                )
            )

            self.end_frame.show()

        else:
            self.end_value.setText(
                "Not specified"
            )

            self.end_frame.show()

        self.location_value.setText(
            self._safe_text(
                self.event.get(
                    "location"
                ),
                "Not specified",
            )
        )

        self.description_label.setText(
            self._safe_text(
                self.event.get(
                    "description"
                ),
                "No description.",
            )
        )

        self.important_label.setVisible(
            self._is_important(
                self.event
            )
        )

        self.setWindowTitle(
            f"Event details — {event_title}"
        )

    def show_event(
        self,
        event,
    ):
        self.set_event(
            event
        )

        return self.exec()

    # =====================================================
    # HELPERS
    # =====================================================

    @staticmethod
    def _is_important(
        event,
    ):
        return bool(
            event.get(
                "important",
                event.get(
                    "is_important",
                    False,
                ),
            )
        )

    @staticmethod
    def _safe_text(
        value,
        default,
    ):
        if value is None:
            return default

        text = str(
            value
        ).strip()

        return (
            text
            or default
        )

    @staticmethod
    def _format_category(
        category,
    ):
        if not category:
            return "Other"

        return (
            str(category)
            .replace(
                "_",
                " ",
            )
            .title()
        )

    @staticmethod
    def _format_datetime(
        value,
    ):
        if not value:
            return "Not specified"

        try:
            parsed = datetime.fromisoformat(
                str(value).replace(
                    "Z",
                    "+00:00",
                )
            )

            return (
                parsed
                .astimezone()
                .strftime(
                    "%d %b %Y • %H:%M"
                )
            )

        except (
            ValueError,
            TypeError,
        ):
            return str(value)
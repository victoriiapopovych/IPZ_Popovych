from html import escape
from datetime import datetime, timezone

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class EventsPage(QWidget):
    FILTERS = [
        ("All", None),
        ("Important", "important"),
        ("Education", "education"),
        ("Conference", "conference"),
        ("Deadline", "deadline"),
        ("Culture", "culture"),
        ("Sport", "sport"),
    ]

    def __init__(
        self,
        api_client,
        profile,
    ):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.events = []
        self.selected_filter = None

        self.setObjectName(
            "eventsPage"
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

        # Header
        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(4)

        title = QLabel(
            "University events"
        )

        title.setObjectName(
            "eventsTitle"
        )

        subtitle = QLabel(
            "Discover upcoming university "
            "events, deadlines and activities."
        )

        subtitle.setObjectName(
            "eventsSubtitle"
        )

        title_area.addWidget(
            title
        )

        title_area.addWidget(
            subtitle
        )

        self.refresh_button = QPushButton(
            "↻  Refresh"
        )

        self.refresh_button.setObjectName(
            "eventsRefreshButton"
        )

        self.refresh_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.refresh_button.clicked.connect(
            self.refresh
        )

        header.addLayout(
            title_area
        )

        header.addStretch()

        header.addWidget(
            self.refresh_button
        )

        root.addLayout(
            header
        )

        # Summary
        stats = QGridLayout()

        stats.setHorizontalSpacing(14)

        self.upcoming_value = QLabel("0")
        self.important_value = QLabel("0")
        self.categories_value = QLabel("0")

        stats.addWidget(
            self._stat_card(
                "UPCOMING",
                self.upcoming_value,
                "Future events",
            ),
            0,
            0,
        )

        stats.addWidget(
            self._stat_card(
                "IMPORTANT",
                self.important_value,
                "Priority events",
                accent=True,
            ),
            0,
            1,
        )

        stats.addWidget(
            self._stat_card(
                "CATEGORIES",
                self.categories_value,
                "Event types",
            ),
            0,
            2,
        )

        for column in range(3):
            stats.setColumnStretch(
                column,
                1,
            )

        root.addLayout(
            stats
        )

        # Filters
        filters_card = QFrame()

        filters_card.setObjectName(
            "eventsFiltersCard"
        )

        filters_layout = QHBoxLayout(
            filters_card
        )

        filters_layout.setContentsMargins(
            14,
            11,
            14,
            11,
        )

        filters_layout.setSpacing(8)

        filter_label = QLabel(
            "Filter:"
        )

        filter_label.setObjectName(
            "eventsFilterLabel"
        )

        filters_layout.addWidget(
            filter_label
        )

        self.filter_group = QButtonGroup(
            self
        )

        self.filter_group.setExclusive(
            True
        )

        for index, (
            text,
            value,
        ) in enumerate(self.FILTERS):
            button = QPushButton(
                text
            )

            button.setObjectName(
                "eventFilterButton"
            )

            button.setCheckable(True)

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            if index == 0:
                button.setChecked(True)

            button.clicked.connect(
                lambda checked=False,
                filter_value=value:
                self._change_filter(
                    filter_value
                )
            )

            self.filter_group.addButton(
                button
            )

            filters_layout.addWidget(
                button
            )

        filters_layout.addStretch()

        self.result_label = QLabel(
            "0 events"
        )

        self.result_label.setObjectName(
            "eventsResultLabel"
        )

        filters_layout.addWidget(
            self.result_label
        )

        root.addWidget(
            filters_card
        )

        # Scroll area
        self.scroll = QScrollArea()

        self.scroll.setObjectName(
            "eventsScroll"
        )

        self.scroll.setWidgetResizable(
            True
        )

        self.scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.events_content = QWidget()

        self.events_content.setObjectName(
            "eventsContent"
        )

        self.events_layout = QGridLayout(
            self.events_content
        )

        self.events_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        self.events_layout.setHorizontalSpacing(
            16
        )

        self.events_layout.setVerticalSpacing(
            16
        )

        self.events_layout.setAlignment(
            Qt.AlignmentFlag.AlignTop
        )

        self.scroll.setWidget(
            self.events_content
        )

        root.addWidget(
            self.scroll,
            1,
        )

    # =====================================================
    # STAT
    # =====================================================

    def _stat_card(
        self,
        title,
        value_label,
        description,
        accent=False,
    ):
        card = QFrame()

        card.setObjectName(
            (
                "accentEventsStatCard"
                if accent
                else "eventsStatCard"
            )
        )

        card.setMinimumHeight(
            100
        )

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            18,
            14,
            18,
            14,
        )

        title_label = QLabel(
            title
        )

        title_label.setObjectName(
            "eventsStatTitle"
        )

        value_label.setObjectName(
            "eventsStatValue"
        )

        description_label = QLabel(
            description
        )

        description_label.setObjectName(
            "eventsStatDescription"
        )

        layout.addWidget(
            title_label
        )

        layout.addStretch()

        layout.addWidget(
            value_label
        )

        layout.addWidget(
            description_label
        )

        return card

    # =====================================================
    # API
    # =====================================================

    def refresh(self):
        self.refresh_button.setEnabled(
            False
        )

        try:
            data = self.api_client.get(
                "/events/events/",
                params={
                    "page_size": 100,
                },
            )

            if isinstance(
                data,
                dict,
            ):
                self.events = data.get(
                    "results",
                    [],
                )

            elif isinstance(
                data,
                list,
            ):
                self.events = data

            else:
                self.events = []

            self.events.sort(
                key=lambda event:
                event.get(
                    "starts_at",
                    "",
                )
            )

            self._update_statistics()
            self._render_events()

        except (
            ConnectionError,
            ValueError,
        ):
            self.events = []

            self._update_statistics()
            self._render_events()

        finally:
            self.refresh_button.setEnabled(
                True
            )

    # =====================================================
    # FILTER
    # =====================================================

    def _change_filter(
        self,
        value,
    ):
        self.selected_filter = value

        self._render_events()

    def _filtered_events(self):
        future = [
            event
            for event in self.events
            if self._is_future(
                event.get(
                    "starts_at"
                )
            )
        ]

        if self.selected_filter is None:
            return future

        if (
            self.selected_filter
            == "important"
        ):
            return [
                event
                for event in future
                if self._is_important(
                    event
                )
            ]

        return [
            event
            for event in future
            if event.get(
                "category"
            )
            == self.selected_filter
        ]

    # =====================================================
    # RENDER
    # =====================================================

    def _render_events(self):
        self._clear_layout()

        events = self._filtered_events()

        count = len(events)

        self.result_label.setText(
            (
                "1 event"
                if count == 1
                else f"{count} events"
            )
        )

        if not events:
            empty = QLabel(
                "No events found for this filter."
            )

            empty.setObjectName(
                "eventsEmptyLabel"
            )

            empty.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.events_layout.addWidget(
                empty,
                0,
                0,
                1,
                2,
            )

            return

        for index, event in enumerate(
            events
        ):
            row = index // 2
            column = index % 2

            card = self._event_card(
                event
            )

            self.events_layout.addWidget(
                card,
                row,
                column,
            )

        self.events_layout.setColumnStretch(
            0,
            1,
        )

        self.events_layout.setColumnStretch(
            1,
            1,
        )

    def _event_card(
        self,
        event,
    ):
        card = QFrame()

        card.setObjectName(
            (
                "importantEventCard"
                if self._is_important(
                    event
                )
                else "eventCard"
            )
        )

        card.setMinimumHeight(
            210
        )

        card.setMaximumHeight(
            245
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            18,
            16,
            18,
            16,
        )

        layout.setSpacing(10)

        # Top
        top = QHBoxLayout()

        category = QLabel(
            self._format_category(
                event.get(
                    "category",
                    "other",
                )
            )
        )

        category.setObjectName(
            "eventCategoryBadge"
        )

        top.addWidget(
            category
        )

        top.addStretch()

        if self._is_important(
            event
        ):
            important = QLabel(
                "IMPORTANT"
            )

            important.setObjectName(
                "eventImportantBadge"
            )

            top.addWidget(
                important
            )

        layout.addLayout(
            top
        )

        # Title
        title = QLabel(
            event.get(
                "title",
                "University event",
            )
        )

        title.setObjectName(
            "eventCardTitle"
        )

        title.setWordWrap(True)

        layout.addWidget(
            title
        )

        # Date
        date = QLabel(
            self._format_datetime(
                event.get(
                    "starts_at"
                )
            )
        )

        date.setObjectName(
            "eventCardDate"
        )

        layout.addWidget(
            date
        )

        # Location
        location = QLabel(
            (
                "Location: "
                + (
                    event.get(
                        "location"
                    )
                    or "Not specified"
                )
            )
        )

        location.setObjectName(
            "eventCardLocation"
        )

        location.setWordWrap(True)

        layout.addWidget(
            location
        )

        # Description
        description_text = (
            event.get(
                "description"
            )
            or "No description."
        )

        if len(description_text) > 120:
            description_text = (
                description_text[:117]
                + "..."
            )

        description = QLabel(
            description_text
        )

        description.setObjectName(
            "eventCardDescription"
        )

        description.setWordWrap(True)

        layout.addWidget(
            description
        )

        layout.addStretch()

        details_button = QPushButton(
            "View details"
        )

        details_button.setObjectName(
            "eventDetailsButton"
        )

        details_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        details_button.clicked.connect(
            lambda checked=False,
            selected_event=event:
            self._open_details(
                selected_event
            )
        )

        actions = QHBoxLayout()

        actions.addStretch()

        details_button.setFixedWidth(
            118
        )

        actions.addWidget(
            details_button
        )

        layout.addLayout(
            actions
        )

        return card

    # =====================================================
    # DIALOG
    # =====================================================

    def _open_details(
        self,
        event,
    ):
        try:
            event = (
                event
                if isinstance(event, dict)
                else {}
            )

            title = str(
                event.get("title")
                or "University event"
            )

            category = self._format_category(
                event.get("category")
            )

            starts_at = self._format_datetime(
                event.get("starts_at")
            )

            ends_value = event.get(
                "ends_at"
            )

            ends_at = (
                self._format_datetime(
                    ends_value
                )
                if ends_value
                else "Not specified"
            )

            location = str(
                event.get("location")
                or "Not specified"
            )

            description = str(
                event.get("description")
                or "No description."
            )

            is_important = self._is_important(
                event
            )

            safe_title = escape(title)
            safe_category = escape(category)
            safe_starts = escape(starts_at)
            safe_ends = escape(ends_at)
            safe_location = escape(location)
            safe_description = escape(description).replace(
                "\n",
                "<br>",
            )

            priority_badge = (
                "<span style='color:#FFFFFF; "
                "background-color:#B8152E; "
                "font-size:9px; font-weight:700;'>"
                "&nbsp;&nbsp; IMPORTANT &nbsp;&nbsp;</span>"
                if is_important
                else
                "<span style='color:#CDB7BC; "
                "font-size:9px; font-weight:600;'>"
                "STANDARD EVENT</span>"
            )

            details_html = f"""
            <div style="font-family:'Segoe UI'; color:#FFFFFF;">
                <div style="margin-bottom:8px;">
                    <span style="color:#FF6677; font-size:10px; font-weight:700;">
                        {safe_category.upper()}
                    </span>
                    &nbsp;&nbsp;
                    {priority_badge}
                </div>

                <div style="font-size:24px; font-weight:700; color:#FFFFFF; margin-top:8px; margin-bottom:18px;">
                    {safe_title}
                </div>

                <table cellspacing="0" cellpadding="0" width="100%">
                    <tr>
                        <td width="50%" style="padding-right:24px; padding-bottom:16px;">
                            <div style="color:#FF596B; font-size:9px; font-weight:700;">STARTS</div>
                            <div style="color:#FFFFFF; font-size:12px; margin-top:4px;">{safe_starts}</div>
                        </td>
                        <td width="50%" style="padding-bottom:16px;">
                            <div style="color:#FF596B; font-size:9px; font-weight:700;">ENDS</div>
                            <div style="color:#FFFFFF; font-size:12px; margin-top:4px;">{safe_ends}</div>
                        </td>
                    </tr>
                </table>

                <div style="color:#FF596B; font-size:9px; font-weight:700; margin-top:2px;">LOCATION</div>
                <div style="color:#FFFFFF; font-size:12px; margin-top:4px; margin-bottom:18px;">
                    {safe_location}
                </div>

                <div style="color:#FF596B; font-size:9px; font-weight:700;">DESCRIPTION</div>
                <div style="color:#E7D4D8; font-size:11px; margin-top:6px;">
                    {safe_description}
                </div>
            </div>
            """

            dialog = QMessageBox(self)

            dialog.setObjectName(
                "eventMessageBox"
            )

            dialog.setIcon(
                QMessageBox.Icon.NoIcon
            )

            dialog.setWindowTitle(
                "Event details"
            )

            dialog.setTextFormat(
                Qt.TextFormat.RichText
            )

            dialog.setText(
                details_html
            )

            dialog.setStandardButtons(
                QMessageBox.StandardButton.Ok
            )

            close_button = dialog.button(
                QMessageBox.StandardButton.Ok
            )

            if close_button is not None:
                close_button.setText(
                    "Close"
                )

                close_button.setObjectName(
                    "eventMessageCloseButton"
                )

                close_button.setFixedSize(
                    120,
                    40,
                )

            for label in dialog.findChildren(
                QLabel
            ):
                label.setMinimumWidth(
                    560
                )

            dialog.exec()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Event details",
                (
                    "Could not open event details.\n\n"
                    f"{type(error).__name__}: {error}"
                ),
            )

    # =====================================================
    # STATISTICS
    # =====================================================

    def _update_statistics(self):
        upcoming = [
            event
            for event in self.events
            if self._is_future(
                event.get(
                    "starts_at"
                )
            )
        ]

        important = [
            event
            for event in upcoming
            if self._is_important(
                event
            )
        ]

        categories = {
            event.get(
                "category"
            )
            for event in upcoming
            if event.get(
                "category"
            )
        }

        self.upcoming_value.setText(
            str(len(upcoming))
        )

        self.important_value.setText(
            str(len(important))
        )

        self.categories_value.setText(
            str(len(categories))
        )

    # =====================================================
    # HELPERS
    # =====================================================

    def _clear_layout(self):
        while self.events_layout.count():
            item = (
                self.events_layout
                .takeAt(0)
            )

            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

    @staticmethod
    def _format_category(
        category,
    ):
        if not category:
            return "Other"

        return (
            str(category)
            .replace("_", " ")
            .title()
        )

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
    def _format_datetime(
        value,
    ):
        if not value:
            return "Date not specified"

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

    @staticmethod
    def _is_future(
        value,
    ):
        if not value:
            return False

        try:
            parsed = datetime.fromisoformat(
                str(value).replace(
                    "Z",
                    "+00:00",
                )
            )

            if parsed.tzinfo is None:
                parsed = parsed.replace(
                    tzinfo=timezone.utc
                )

            return (
                parsed
                >= datetime.now(
                    timezone.utc
                )
            )

        except (
            ValueError,
            TypeError,
        ):
            return False
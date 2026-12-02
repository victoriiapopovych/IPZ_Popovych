from datetime import datetime
from html import escape

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


class NotificationsPage(QWidget):
    """Personal notification inbox for the current user."""

    navigate_requested = Signal(str)

    VALID_TYPES = {
        "event",
        "grade",
        "schedule",
        "system",
    }

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.notifications = []
        self.show_unread_only = False

        self.setObjectName("notificationsPage")

        self._build_ui()
        self.refresh()

    # =====================================================
    # UI
    # =====================================================

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 26, 30, 30)
        root.setSpacing(18)

        # Header
        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(4)

        title = QLabel("Notifications")
        title.setObjectName("notificationsTitle")

        subtitle = QLabel(
            "Your personal inbox for events, grades, "
            "schedule changes and system updates."
        )
        subtitle.setObjectName("notificationsSubtitle")

        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        self.refresh_button = QPushButton("↻  Refresh")
        self.refresh_button.setObjectName("notificationsRefreshButton")
        self.refresh_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_button.clicked.connect(self.refresh)

        header.addLayout(title_area)
        header.addStretch()
        header.addWidget(self.refresh_button)

        root.addLayout(header)

        # Summary
        summary = QHBoxLayout()
        summary.setSpacing(14)

        self.total_value = QLabel("0")
        self.unread_value = QLabel("0")
        self.read_value = QLabel("0")

        summary.addWidget(
            self._create_stat_card(
                "TOTAL",
                self.total_value,
                "All notifications",
            )
        )
        summary.addWidget(
            self._create_stat_card(
                "UNREAD",
                self.unread_value,
                "Require attention",
                accent=True,
            )
        )
        summary.addWidget(
            self._create_stat_card(
                "READ",
                self.read_value,
                "Already viewed",
            )
        )

        root.addLayout(summary)

        # Toolbar
        toolbar = QFrame()
        toolbar.setObjectName("notificationsToolbar")

        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(14, 10, 14, 10)
        toolbar_layout.setSpacing(8)

        filter_label = QLabel("Show:")
        filter_label.setObjectName("notificationsFilterLabel")
        toolbar_layout.addWidget(filter_label)

        self.filter_group = QButtonGroup(self)
        self.filter_group.setExclusive(True)

        self.all_button = QPushButton("All")
        self.all_button.setObjectName("notificationFilterButton")
        self.all_button.setCheckable(True)
        self.all_button.setChecked(True)
        self.all_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.all_button.clicked.connect(
            lambda checked=False: self._set_filter(False)
        )

        self.unread_button = QPushButton("Unread")
        self.unread_button.setObjectName("notificationFilterButton")
        self.unread_button.setCheckable(True)
        self.unread_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.unread_button.clicked.connect(
            lambda checked=False: self._set_filter(True)
        )

        self.filter_group.addButton(self.all_button)
        self.filter_group.addButton(self.unread_button)

        toolbar_layout.addWidget(self.all_button)
        toolbar_layout.addWidget(self.unread_button)
        toolbar_layout.addStretch()

        self.result_label = QLabel("0 notifications")
        self.result_label.setObjectName("notificationsResultLabel")
        toolbar_layout.addWidget(self.result_label)

        self.mark_all_button = QPushButton("Mark all as read")
        self.mark_all_button.setObjectName("markAllReadButton")
        self.mark_all_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.mark_all_button.clicked.connect(self._mark_all_as_read)
        toolbar_layout.addWidget(self.mark_all_button)

        root.addWidget(toolbar)

        # Error
        self.error_label = QLabel()
        self.error_label.setObjectName("notificationsErrorLabel")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        root.addWidget(self.error_label)

        # Scroll area
        self.scroll = QScrollArea()
        self.scroll.setObjectName("notificationsScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.content = QWidget()
        self.content.setObjectName("notificationsContent")

        self.notifications_layout = QVBoxLayout(self.content)
        self.notifications_layout.setContentsMargins(0, 0, 0, 0)
        self.notifications_layout.setSpacing(10)
        self.notifications_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll.setWidget(self.content)
        root.addWidget(self.scroll, 1)

    def _create_stat_card(
        self,
        title,
        value_label,
        description,
        accent=False,
    ):
        card = QFrame()
        card.setObjectName(
            "accentNotificationStatCard"
            if accent
            else "notificationStatCard"
        )
        card.setMinimumHeight(100)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)

        title_label = QLabel(title)
        title_label.setObjectName("notificationStatTitle")

        value_label.setObjectName("notificationStatValue")

        description_label = QLabel(description)
        description_label.setObjectName("notificationStatDescription")

        layout.addWidget(title_label)
        layout.addStretch()
        layout.addWidget(value_label)
        layout.addWidget(description_label)

        return card

    # =====================================================
    # API
    # =====================================================

    def refresh(self):
        self.error_label.hide()
        self.refresh_button.setEnabled(False)

        try:
            data = self.api_client.get(
                "/notifications/notifications/",
                params={"page_size": 100},
            )

            if isinstance(data, dict):
                self.notifications = data.get("results", [])
            elif isinstance(data, list):
                self.notifications = data
            else:
                self.notifications = []

            self.notifications.sort(
                key=lambda item: item.get("created_at", ""),
                reverse=True,
            )

            self._update_statistics()
            self._render_notifications()

        except (ConnectionError, ValueError) as error:
            self.notifications = []
            self._update_statistics()
            self._render_notifications()

            self.error_label.setText(str(error))
            self.error_label.show()

        finally:
            self.refresh_button.setEnabled(True)

    # =====================================================
    # FILTER
    # =====================================================

    def _set_filter(self, unread_only):
        self.show_unread_only = unread_only
        self._render_notifications()

    def _filtered_notifications(self):
        if not self.show_unread_only:
            return self.notifications

        return [
            notification
            for notification in self.notifications
            if not notification.get("is_read", False)
        ]

    # =====================================================
    # RENDER
    # =====================================================

    def _render_notifications(self):
        self._clear_layout()

        notifications = self._filtered_notifications()
        count = len(notifications)

        self.result_label.setText(
            "1 notification"
            if count == 1
            else f"{count} notifications"
        )

        if not notifications:
            self._render_empty_state()
            return

        for notification in notifications:
            self.notifications_layout.addWidget(
                self._notification_card(notification)
            )

        self.notifications_layout.addStretch()

    def _render_empty_state(self):
        empty_card = QFrame()
        empty_card.setObjectName("notificationsEmptyCard")

        empty_layout = QVBoxLayout(empty_card)
        empty_layout.setContentsMargins(20, 55, 20, 55)

        empty_title = QLabel(
            "You're all caught up"
            if self.show_unread_only
            else "No notifications yet"
        )
        empty_title.setObjectName("notificationsEmptyTitle")
        empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        empty_text = QLabel(
            "There are no unread notifications."
            if self.show_unread_only
            else "University updates will appear here."
        )
        empty_text.setObjectName("notificationsEmptyText")
        empty_text.setAlignment(Qt.AlignmentFlag.AlignCenter)

        empty_layout.addWidget(empty_title)
        empty_layout.addWidget(empty_text)

        self.notifications_layout.addWidget(empty_card)
        self.notifications_layout.addStretch()

    def _notification_card(self, notification):
        is_read = notification.get("is_read", False)
        notification_type = self._get_notification_type(notification)

        card = QFrame()
        card.setObjectName(
            "readNotificationCard"
            if is_read
            else "unreadNotificationCard"
        )

        layout = QHBoxLayout(card)
        layout.setContentsMargins(18, 15, 18, 15)
        layout.setSpacing(15)

        # Read/unread mark
        status_mark = QFrame()
        status_mark.setObjectName(
            "readNotificationMark"
            if is_read
            else "unreadNotificationMark"
        )
        status_mark.setFixedWidth(4)
        layout.addWidget(status_mark)

        # Content
        content = QVBoxLayout()
        content.setSpacing(6)

        header = QHBoxLayout()

        title = QLabel(
            notification.get("title", "Notification")
        )
        title.setObjectName(
            "readNotificationTitle"
            if is_read
            else "unreadNotificationTitle"
        )
        title.setWordWrap(True)

        header.addWidget(title)
        header.addStretch()

        type_badge = QLabel(
            self._get_type_label(notification_type)
        )
        type_badge.setObjectName("notificationTypeBadge")
        type_badge.setProperty(
            "notificationType",
            notification_type,
        )
        header.addWidget(type_badge)

        if not is_read:
            new_badge = QLabel("NEW")
            new_badge.setObjectName("newNotificationBadge")
            header.addWidget(new_badge)

        content.addLayout(header)

        message = QLabel(
            notification.get("message", "")
        )
        message.setObjectName("notificationMessage")
        message.setWordWrap(True)
        content.addWidget(message)

        metadata = QHBoxLayout()

        if notification_type == "event":
            event_title = self._get_related_event_title(
                notification
            )

            if event_title:
                event_label = QLabel(event_title)
                event_label.setObjectName(
                    "notificationEventName"
                )
                metadata.addWidget(event_label)

        metadata.addStretch()

        date_label = QLabel(
            self._format_datetime(
                notification.get("created_at")
            )
        )
        date_label.setObjectName("notificationDate")
        metadata.addWidget(date_label)

        content.addLayout(metadata)
        layout.addLayout(content, 1)

        # Actions
        actions = QVBoxLayout()
        actions.setSpacing(7)

        has_action = self._add_context_action(
            actions,
            notification,
            notification_type,
        )

        if not is_read:
            read_button = QPushButton("Mark as read")
            read_button.setObjectName(
                "notificationReadButton"
            )
            read_button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )
            read_button.clicked.connect(
                lambda checked=False,
                notification_id=notification.get("id"):
                self._mark_as_read(notification_id)
            )
            actions.addWidget(read_button)
            has_action = True

        if has_action:
            actions.addStretch()
            layout.addLayout(actions)

        return card

    def _add_context_action(
        self,
        actions,
        notification,
        notification_type,
    ):
        if notification_type == "event":
            event_id = self._get_related_event_id(
                notification
            )

            if event_id:
                button = self._create_action_button(
                    "View event"
                )
                button.clicked.connect(
                    lambda checked=False,
                    related_event_id=event_id:
                    self._open_event(
                        related_event_id
                    )
                )
            else:
                button = self._create_action_button(
                    "Open events"
                )
                button.clicked.connect(
                    lambda checked=False:
                    self.navigate_requested.emit(
                        "events"
                    )
                )

            actions.addWidget(button)
            return True

        if notification_type == "grade":
            button = self._create_action_button(
                "Open grades"
            )
            button.clicked.connect(
                lambda checked=False:
                self.navigate_requested.emit(
                    "grades"
                )
            )
            actions.addWidget(button)
            return True

        if notification_type == "schedule":
            button = self._create_action_button(
                "Open schedule"
            )
            button.clicked.connect(
                lambda checked=False:
                self.navigate_requested.emit(
                    "schedule"
                )
            )
            actions.addWidget(button)
            return True

        # System notifications deliberately have no context button.
        return False

    @staticmethod
    def _create_action_button(text):
        button = QPushButton(text)
        button.setObjectName("notificationActionButton")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    # =====================================================
    # TYPE LOGIC
    # =====================================================

    def _get_notification_type(
        self,
        notification,
    ):
        explicit_type = (
            notification.get("notification_type")
            or notification.get("type")
            or ""
        )

        explicit_type = (
            str(explicit_type)
            .strip()
            .lower()
        )

        if explicit_type in self.VALID_TYPES:
            return explicit_type

        # Backward compatibility with the current API:
        # linked event notifications are always event notifications.
        if self._get_related_event_id(notification):
            return "event"

        text = (
            f"{notification.get('title', '')} "
            f"{notification.get('message', '')}"
        ).lower()

        grade_words = (
            "grade",
            "score",
            "graded",
            "assignment",
            "laboratory work",
            "lab work",
            "exam result",
        )

        if any(
            word in text
            for word in grade_words
        ):
            return "grade"

        schedule_words = (
            "schedule",
            "lesson",
            "room changed",
            "rescheduled",
            "timetable",
            "class moved",
        )

        if any(
            word in text
            for word in schedule_words
        ):
            return "schedule"

        event_words = (
            "event",
            "conference",
            "workshop",
            "career fair",
        )

        if any(
            word in text
            for word in event_words
        ):
            return "event"

        return "system"

    @staticmethod
    def _get_type_label(
        notification_type,
    ):
        labels = {
            "event": "EVENT",
            "grade": "GRADE",
            "schedule": "SCHEDULE",
            "system": "SYSTEM",
        }

        return labels.get(
            notification_type,
            "SYSTEM",
        )

    @staticmethod
    def _get_related_event_id(
        notification,
    ):
        related_event = notification.get(
            "related_event"
        )

        if isinstance(
            related_event,
            dict,
        ):
            return related_event.get("id")

        return (
            related_event
            or notification.get(
                "related_event_id"
            )
        )

    @staticmethod
    def _get_related_event_title(
        notification,
    ):
        event_title = notification.get(
            "event_title"
        )

        if event_title:
            return str(event_title)

        related_event = notification.get(
            "related_event"
        )

        if isinstance(
            related_event,
            dict,
        ):
            title = related_event.get("title")
            if title:
                return str(title)

        return ""

    # =====================================================
    # READ ACTIONS
    # =====================================================

    def _mark_as_read(
        self,
        notification_id,
    ):
        if not notification_id:
            return

        try:
            self.api_client.patch(
                (
                    "/notifications/"
                    "notifications/"
                    f"{notification_id}/read/"
                )
            )

            for notification in self.notifications:
                if (
                    notification.get("id")
                    == notification_id
                ):
                    notification["is_read"] = True
                    break

            self._update_statistics()
            self._render_notifications()

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_error(error)

    def _mark_all_as_read(self):
        unread_exists = any(
            not notification.get(
                "is_read",
                False,
            )
            for notification in self.notifications
        )

        if not unread_exists:
            return

        try:
            self.api_client.patch(
                (
                    "/notifications/"
                    "notifications/"
                    "read-all/"
                )
            )

            for notification in self.notifications:
                notification["is_read"] = True

            self._update_statistics()
            self._render_notifications()

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_error(error)

    # =====================================================
    # EVENT DETAILS
    # =====================================================

    def _open_event(
        self,
        event_id,
    ):
        if not event_id:
            return

        try:
            event = self.api_client.get(
                f"/events/events/{event_id}/"
            )

            event = (
                event
                if isinstance(event, dict)
                else {}
            )

            self._show_event_message(event)

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self._show_error(error)

        except Exception as error:
            self._show_error(
                (
                    "Could not open event details: "
                    f"{type(error).__name__}: {error}"
                )
            )

    def _show_event_message(
        self,
        event,
    ):
        title = str(
            event.get("title")
            or "University event"
        )

        category = self._format_category(
            event.get("category")
        )

        starts_at = self._format_event_datetime(
            event.get("starts_at")
        )

        ends_value = event.get("ends_at")

        ends_at = (
            self._format_event_datetime(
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

        is_important = self._is_important_event(
            event
        )

        safe_title = escape(title)
        safe_category = escape(category)
        safe_starts = escape(starts_at)
        safe_ends = escape(ends_at)
        safe_location = escape(location)
        safe_description = escape(
            description
        ).replace("\n", "<br>")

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

            <div style="font-size:24px; font-weight:700; color:#FFFFFF;
                        margin-top:8px; margin-bottom:18px;">
                {safe_title}
            </div>

            <table cellspacing="0" cellpadding="0" width="100%">
                <tr>
                    <td width="50%" style="padding-right:24px; padding-bottom:16px;">
                        <div style="color:#FF596B; font-size:9px; font-weight:700;">
                            STARTS
                        </div>
                        <div style="color:#FFFFFF; font-size:12px; margin-top:4px;">
                            {safe_starts}
                        </div>
                    </td>
                    <td width="50%" style="padding-bottom:16px;">
                        <div style="color:#FF596B; font-size:9px; font-weight:700;">
                            ENDS
                        </div>
                        <div style="color:#FFFFFF; font-size:12px; margin-top:4px;">
                            {safe_ends}
                        </div>
                    </td>
                </tr>
            </table>

            <div style="color:#FF596B; font-size:9px; font-weight:700;
                        margin-top:2px;">
                LOCATION
            </div>
            <div style="color:#FFFFFF; font-size:12px; margin-top:4px;
                        margin-bottom:18px;">
                {safe_location}
            </div>

            <div style="color:#FF596B; font-size:9px; font-weight:700;">
                DESCRIPTION
            </div>
            <div style="color:#E7D4D8; font-size:11px; margin-top:6px;">
                {safe_description}
            </div>
        </div>
        """

        dialog = QMessageBox(self)
        dialog.setObjectName("eventMessageBox")
        dialog.setIcon(QMessageBox.Icon.NoIcon)
        dialog.setWindowTitle("Event details")
        dialog.setTextFormat(Qt.TextFormat.RichText)
        dialog.setText(details_html)
        dialog.setStandardButtons(
            QMessageBox.StandardButton.Ok
        )

        close_button = dialog.button(
            QMessageBox.StandardButton.Ok
        )

        if close_button is not None:
            close_button.setText("Close")
            close_button.setObjectName(
                "eventMessageCloseButton"
            )
            close_button.setFixedSize(120, 40)

        for label in dialog.findChildren(QLabel):
            label.setMinimumWidth(560)

        dialog.exec()

    # =====================================================
    # STATISTICS / HELPERS
    # =====================================================

    def _update_statistics(self):
        total = len(self.notifications)

        unread = sum(
            1
            for notification in self.notifications
            if not notification.get(
                "is_read",
                False,
            )
        )

        read = total - unread

        self.total_value.setText(str(total))
        self.unread_value.setText(str(unread))
        self.read_value.setText(str(read))

        self.mark_all_button.setEnabled(
            unread > 0
        )

    def _clear_layout(self):
        while self.notifications_layout.count():
            item = (
                self.notifications_layout
                .takeAt(0)
            )

            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

    def _show_error(self, error):
        self.error_label.setText(str(error))
        self.error_label.show()

    @staticmethod
    def _format_category(category):
        if not category:
            return "Other"

        return (
            str(category)
            .replace("_", " ")
            .title()
        )

    @staticmethod
    def _is_important_event(event):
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
    def _format_event_datetime(value):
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

    @staticmethod
    def _format_datetime(value):
        if not value:
            return ""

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
                    "%d %b %Y, %H:%M"
                )
            )

        except (
            ValueError,
            TypeError,
        ):
            return str(value)

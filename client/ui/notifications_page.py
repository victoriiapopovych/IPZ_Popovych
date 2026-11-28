from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ui.event_dialog import (
    EventDetailsDialog,
)


class NotificationsPage(QWidget):
    def __init__(
        self,
        api_client,
        profile,
    ):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.notifications = []
        self.show_unread_only = False
        self._event_dialog = None

        self.setObjectName(
            "notificationsPage"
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

        # =================================================
        # HEADER
        # =================================================

        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(4)

        title = QLabel(
            "Notifications"
        )

        title.setObjectName(
            "notificationsTitle"
        )

        subtitle = QLabel(
            "Stay updated with university "
            "events and important information."
        )

        subtitle.setObjectName(
            "notificationsSubtitle"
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
            "notificationsRefreshButton"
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

        # =================================================
        # SUMMARY
        # =================================================

        summary = QHBoxLayout()

        summary.setSpacing(14)

        self.total_value = QLabel(
            "0"
        )

        self.unread_value = QLabel(
            "0"
        )

        self.read_value = QLabel(
            "0"
        )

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

        root.addLayout(
            summary
        )

        # =================================================
        # TOOLBAR
        # =================================================

        toolbar = QFrame()

        toolbar.setObjectName(
            "notificationsToolbar"
        )

        toolbar_layout = QHBoxLayout(
            toolbar
        )

        toolbar_layout.setContentsMargins(
            14,
            10,
            14,
            10,
        )

        toolbar_layout.setSpacing(
            8
        )

        filter_label = QLabel(
            "Show:"
        )

        filter_label.setObjectName(
            "notificationsFilterLabel"
        )

        toolbar_layout.addWidget(
            filter_label
        )

        self.filter_group = QButtonGroup(
            self
        )

        self.filter_group.setExclusive(
            True
        )

        self.all_button = QPushButton(
            "All"
        )

        self.all_button.setObjectName(
            "notificationFilterButton"
        )

        self.all_button.setCheckable(
            True
        )

        self.all_button.setChecked(
            True
        )

        self.all_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.all_button.clicked.connect(
            lambda:
            self._set_filter(False)
        )

        self.unread_button = QPushButton(
            "Unread"
        )

        self.unread_button.setObjectName(
            "notificationFilterButton"
        )

        self.unread_button.setCheckable(
            True
        )

        self.unread_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.unread_button.clicked.connect(
            lambda:
            self._set_filter(True)
        )

        self.filter_group.addButton(
            self.all_button
        )

        self.filter_group.addButton(
            self.unread_button
        )

        toolbar_layout.addWidget(
            self.all_button
        )

        toolbar_layout.addWidget(
            self.unread_button
        )

        toolbar_layout.addStretch()

        self.result_label = QLabel(
            "0 notifications"
        )

        self.result_label.setObjectName(
            "notificationsResultLabel"
        )

        toolbar_layout.addWidget(
            self.result_label
        )

        self.mark_all_button = QPushButton(
            "Mark all as read"
        )

        self.mark_all_button.setObjectName(
            "markAllReadButton"
        )

        self.mark_all_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.mark_all_button.clicked.connect(
            self._mark_all_as_read
        )

        toolbar_layout.addWidget(
            self.mark_all_button
        )

        root.addWidget(
            toolbar
        )

        # =================================================
        # ERROR
        # =================================================

        self.error_label = QLabel()

        self.error_label.setObjectName(
            "notificationsErrorLabel"
        )

        self.error_label.setWordWrap(
            True
        )

        self.error_label.hide()

        root.addWidget(
            self.error_label
        )

        # =================================================
        # SCROLL
        # =================================================

        self.scroll = QScrollArea()

        self.scroll.setObjectName(
            "notificationsScroll"
        )

        self.scroll.setWidgetResizable(
            True
        )

        self.scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.content = QWidget()

        self.content.setObjectName(
            "notificationsContent"
        )

        self.notifications_layout = (
            QVBoxLayout(
                self.content
            )
        )

        self.notifications_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        self.notifications_layout.setSpacing(
            10
        )

        self.notifications_layout.setAlignment(
            Qt.AlignmentFlag.AlignTop
        )

        self.scroll.setWidget(
            self.content
        )

        root.addWidget(
            self.scroll,
            1,
        )

    # =====================================================
    # STAT CARD
    # =====================================================

    def _create_stat_card(
        self,
        title,
        value_label,
        description,
        accent=False,
    ):
        card = QFrame()

        card.setObjectName(
            (
                "accentNotificationStatCard"
                if accent
                else "notificationStatCard"
            )
        )

        card.setMinimumHeight(
            100
        )

        layout = QVBoxLayout(
            card
        )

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
            "notificationStatTitle"
        )

        value_label.setObjectName(
            "notificationStatValue"
        )

        description_label = QLabel(
            description
        )

        description_label.setObjectName(
            "notificationStatDescription"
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
        self.error_label.hide()

        self.refresh_button.setEnabled(
            False
        )

        try:
            data = self.api_client.get(
                "/notifications/notifications/",
                params={
                    "page_size": 100,
                },
            )

            if isinstance(
                data,
                dict,
            ):
                self.notifications = (
                    data.get(
                        "results",
                        [],
                    )
                )

            elif isinstance(
                data,
                list,
            ):
                self.notifications = data

            else:
                self.notifications = []

            self.notifications.sort(
                key=lambda item:
                item.get(
                    "created_at",
                    "",
                ),
                reverse=True,
            )

            self._update_statistics()
            self._render_notifications()

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self.notifications = []

            self._update_statistics()
            self._render_notifications()

            self.error_label.setText(
                str(error)
            )

            self.error_label.show()

        finally:
            self.refresh_button.setEnabled(
                True
            )

    # =====================================================
    # FILTER
    # =====================================================

    def _set_filter(
        self,
        unread_only,
    ):
        self.show_unread_only = (
            unread_only
        )

        self._render_notifications()

    def _filtered_notifications(self):
        if not self.show_unread_only:
            return self.notifications

        return [
            notification
            for notification
            in self.notifications
            if not notification.get(
                "is_read",
                False,
            )
        ]

    # =====================================================
    # RENDER
    # =====================================================

    def _render_notifications(self):
        self._clear_layout()

        notifications = (
            self._filtered_notifications()
        )

        count = len(
            notifications
        )

        self.result_label.setText(
            (
                "1 notification"
                if count == 1
                else f"{count} notifications"
            )
        )

        if not notifications:
            empty_card = QFrame()

            empty_card.setObjectName(
                "notificationsEmptyCard"
            )

            empty_layout = QVBoxLayout(
                empty_card
            )

            empty_layout.setContentsMargins(
                20,
                55,
                20,
                55,
            )

            empty_title = QLabel(
                (
                    "You're all caught up"
                    if self.show_unread_only
                    else "No notifications yet"
                )
            )

            empty_title.setObjectName(
                "notificationsEmptyTitle"
            )

            empty_title.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            empty_text = QLabel(
                (
                    "There are no unread "
                    "notifications."
                    if self.show_unread_only
                    else
                    "University updates will "
                    "appear here."
                )
            )

            empty_text.setObjectName(
                "notificationsEmptyText"
            )

            empty_text.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            empty_layout.addWidget(
                empty_title
            )

            empty_layout.addWidget(
                empty_text
            )

            self.notifications_layout.addWidget(
                empty_card
            )

            self.notifications_layout.addStretch()

            return

        for notification in notifications:
            self.notifications_layout.addWidget(
                self._notification_card(
                    notification
                )
            )

        self.notifications_layout.addStretch()

    # =====================================================
    # CARD
    # =====================================================

    def _notification_card(
        self,
        notification,
    ):
        is_read = notification.get(
            "is_read",
            False,
        )

        card = QFrame()

        card.setObjectName(
            (
                "readNotificationCard"
                if is_read
                else "unreadNotificationCard"
            )
        )

        layout = QHBoxLayout(
            card
        )

        layout.setContentsMargins(
            18,
            15,
            18,
            15,
        )

        layout.setSpacing(
            15
        )

        # -------------------------
        # STATUS MARK
        # -------------------------

        status_mark = QFrame()

        status_mark.setObjectName(
            (
                "readNotificationMark"
                if is_read
                else "unreadNotificationMark"
            )
        )

        status_mark.setFixedWidth(
            4
        )

        layout.addWidget(
            status_mark
        )

        # -------------------------
        # CONTENT
        # -------------------------

        content = QVBoxLayout()

        content.setSpacing(
            5
        )

        header = QHBoxLayout()

        title = QLabel(
            notification.get(
                "title",
                "Notification",
            )
        )

        title.setObjectName(
            (
                "readNotificationTitle"
                if is_read
                else "unreadNotificationTitle"
            )
        )

        title.setWordWrap(
            True
        )

        header.addWidget(
            title
        )

        header.addStretch()

        if not is_read:
            new_badge = QLabel(
                "NEW"
            )

            new_badge.setObjectName(
                "newNotificationBadge"
            )

            header.addWidget(
                new_badge
            )

        content.addLayout(
            header
        )

        message = QLabel(
            notification.get(
                "message",
                "",
            )
        )

        message.setObjectName(
            "notificationMessage"
        )

        message.setWordWrap(
            True
        )

        content.addWidget(
            message
        )

        metadata = QHBoxLayout()

        event_title = (
            notification.get(
                "event_title"
            )
        )

        related_event_data = (
            notification.get(
                "related_event"
            )
        )

        if (
            not event_title
            and isinstance(
                related_event_data,
                dict,
            )
        ):
            event_title = (
                related_event_data.get(
                    "title"
                )
            )

        if event_title:
            event_label = QLabel(
                event_title
            )

            event_label.setObjectName(
                "notificationEventName"
            )

            metadata.addWidget(
                event_label
            )

        metadata.addStretch()

        date_label = QLabel(
            self._format_datetime(
                notification.get(
                    "created_at"
                )
            )
        )

        date_label.setObjectName(
            "notificationDate"
        )

        metadata.addWidget(
            date_label
        )

        content.addLayout(
            metadata
        )

        layout.addLayout(
            content,
            1,
        )

        # -------------------------
        # ACTIONS
        # -------------------------

        actions = QVBoxLayout()

        actions.setSpacing(
            7
        )

        related_event = (
            notification.get(
                "related_event"
            )
        )

        if isinstance(
            related_event,
            dict,
        ):
            related_event_id = (
                related_event.get(
                    "id"
                )
            )

        else:
            related_event_id = (
                related_event
                or notification.get(
                    "related_event_id"
                )
            )

        if related_event_id:
            event_button = QPushButton(
                "View event"
            )

            event_button.setObjectName(
                "notificationEventButton"
            )

            event_button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            event_button.clicked.connect(
                lambda checked=False,
                event_id=related_event_id:
                self._open_event(
                    event_id
                )
            )

            actions.addWidget(
                event_button
            )

        if not is_read:
            read_button = QPushButton(
                "Mark as read"
            )

            read_button.setObjectName(
                "notificationReadButton"
            )

            read_button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            read_button.clicked.connect(
                lambda checked=False,
                notification_id=notification.get(
                    "id"
                ):
                self._mark_as_read(
                    notification_id
                )
            )

            actions.addWidget(
                read_button
            )

        actions.addStretch()

        layout.addLayout(
            actions
        )

        return card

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
                    notification[
                        "is_read"
                    ] = True

                    break

            self._update_statistics()
            self._render_notifications()

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self.error_label.setText(
                str(error)
            )

            self.error_label.show()

    def _mark_all_as_read(self):
        unread_exists = any(
            not notification.get(
                "is_read",
                False,
            )
            for notification
            in self.notifications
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
                notification[
                    "is_read"
                ] = True

            self._update_statistics()
            self._render_notifications()

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self.error_label.setText(
                str(error)
            )

            self.error_label.show()

    # =====================================================
    # EVENT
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

            if self._event_dialog is None:
                self._event_dialog = EventDetailsDialog(
                    parent=self.window(),
                )

            self._event_dialog.show_event(
                event
            )

        except (
            ConnectionError,
            ValueError,
        ) as error:
            self.error_label.setText(
                str(error)
            )
            self.error_label.show()

        except Exception as error:
            self.error_label.setText(
                (
                    "Could not open event details: "
                    f"{error}"
                )
            )
            self.error_label.show()

    # =====================================================
    # STATISTICS
    # =====================================================

    def _update_statistics(self):
        total = len(
            self.notifications
        )

        unread = sum(
            1
            for notification
            in self.notifications
            if not notification.get(
                "is_read",
                False,
            )
        )

        read = total - unread

        self.total_value.setText(
            str(total)
        )

        self.unread_value.setText(
            str(unread)
        )

        self.read_value.setText(
            str(read)
        )

        self.mark_all_button.setEnabled(
            unread > 0
        )

    # =====================================================
    # HELPERS
    # =====================================================

    def _clear_layout(self):
        while (
            self.notifications_layout.count()
        ):
            item = (
                self.notifications_layout
                .takeAt(0)
            )

            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

    @staticmethod
    def _format_datetime(
        value,
    ):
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
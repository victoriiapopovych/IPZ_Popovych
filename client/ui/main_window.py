from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ui.overview_page import OverviewPage
from ui.profile_page import ProfilePage
from ui.schedule_page import SchedulePage
from ui.grades_page import GradesPage
from ui.events_page import EventsPage
from ui.notifications_page import NotificationsPage


class MainWindow(QMainWindow):
    logout_requested = Signal()

    PAGE_TITLES = [
        "Overview",
        "Profile",
        "Schedule",
        "Grades",
        "Events",
        "Notifications",
    ]

    def __init__(
        self,
        api_client,
        profile,
    ):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.nav_buttons = []

        self.setObjectName(
            "mainWindow"
        )

        self.setWindowTitle(
            "StudentHub"
        )

        self.resize(
            1360,
            820,
        )

        self.setMinimumSize(
            1100,
            700,
        )

        self._build_ui()

    # =====================================================
    # ROOT
    # =====================================================

    def _build_ui(self):
        root = QWidget()

        root.setObjectName(
            "mainRoot"
        )

        self.setCentralWidget(
            root
        )

        layout = QHBoxLayout(
            root
        )

        layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        layout.setSpacing(0)

        self.sidebar = (
            self._create_sidebar()
        )

        self.workspace = (
            self._create_workspace()
        )

        layout.addWidget(
            self.sidebar
        )

        layout.addWidget(
            self.workspace,
            1,
        )

    # =====================================================
    # SIDEBAR
    # =====================================================

    def _create_sidebar(self):
        sidebar = QFrame()

        sidebar.setObjectName(
            "sidebar"
        )

        sidebar.setFixedWidth(
            230
        )

        layout = QVBoxLayout(
            sidebar
        )

        layout.setContentsMargins(
            18,
            24,
            18,
            22,
        )

        layout.setSpacing(7)

        # Brand
        brand_row = QHBoxLayout()

        brand_row.setSpacing(10)

        brand_mark = QFrame()

        brand_mark.setObjectName(
            "brandMark"
        )

        brand_mark.setFixedSize(
            6,
            30,
        )

        logo = QLabel(
            "StudentHub"
        )

        logo.setObjectName(
            "sidebarLogo"
        )

        brand_row.addWidget(
            brand_mark
        )

        brand_row.addWidget(
            logo
        )

        brand_row.addStretch()

        layout.addLayout(
            brand_row
        )

        subtitle = QLabel(
            "ACADEMIC PLATFORM"
        )

        subtitle.setObjectName(
            "sidebarSubtitle"
        )

        layout.addWidget(
            subtitle
        )

        layout.addSpacing(24)

        # Navigation
        for index, title in enumerate(
            self.PAGE_TITLES
        ):
            button = QPushButton(
                title
            )

            button.setObjectName(
                "navButton"
            )

            button.setCheckable(
                True
            )

            button.setMinimumHeight(
                44
            )

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False,
                page=index:
                self._switch_page(
                    page
                )
            )

            if index == 0:
                button.setChecked(
                    True
                )

            self.nav_buttons.append(
                button
            )

            layout.addWidget(
                button
            )

        layout.addStretch()

        separator = QFrame()

        separator.setObjectName(
            "sidebarSeparator"
        )

        separator.setFixedHeight(1)

        layout.addWidget(
            separator
        )

        layout.addSpacing(12)

        self.sidebar_name = QLabel(
            self._get_full_name()
        )

        self.sidebar_name.setObjectName(
            "sidebarUserName"
        )

        self.sidebar_role = QLabel(
            self._get_readable_role()
        )

        self.sidebar_role.setObjectName(
            "sidebarUserRole"
        )

        layout.addWidget(
            self.sidebar_name
        )

        layout.addWidget(
            self.sidebar_role
        )

        return sidebar

    # =====================================================
    # WORKSPACE
    # =====================================================

    def _create_workspace(self):
        workspace = QFrame()

        workspace.setObjectName(
            "workspace"
        )

        layout = QVBoxLayout(
            workspace
        )

        layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        layout.setSpacing(0)

        layout.addWidget(
            self._create_topbar()
        )

        self.pages = QStackedWidget()

        self.pages.setObjectName(
            "pages"
        )

        self.overview_page = (
            OverviewPage(
                api_client=self.api_client,
                profile=self.profile,
            )
        )

        self.overview_page.open_page_requested.connect(
            self._switch_page
        )

        self.pages.addWidget(
            self.overview_page
        )

        self.profile_page = (
            ProfilePage(
                api_client=self.api_client,
                profile=self.profile,
            )
        )

        self.profile_page.profile_updated.connect(
            self._handle_profile_updated
        )

        self.pages.addWidget(
            self.profile_page
        )

        self.schedule_page = SchedulePage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.pages.addWidget(
            self.schedule_page
        )

        self.grades_page = GradesPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.pages.addWidget(
            self.grades_page
        )

        self.events_page = EventsPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.pages.addWidget(
            self.events_page
        )

        self.notifications_page = (
            NotificationsPage(
                api_client=self.api_client,
                profile=self.profile,
            )
        )

        self.pages.addWidget(
            self.notifications_page
        )

        layout.addWidget(
            self.pages,
            1,
        )

        return workspace

    # =====================================================
    # TOP BAR
    # =====================================================

    def _create_topbar(self):
        topbar = QFrame()

        topbar.setObjectName(
            "topbar"
        )

        topbar.setFixedHeight(
            70
        )

        layout = QHBoxLayout(
            topbar
        )

        layout.setContentsMargins(
            26,
            0,
            26,
            0,
        )

        self.page_title = QLabel(
            "Overview"
        )

        self.page_title.setObjectName(
            "pageTitle"
        )

        self.role_badge = QLabel(
            self._get_readable_role()
        )

        self.role_badge.setObjectName(
            "roleBadge"
        )

        logout = QPushButton(
            "Logout"
        )

        logout.setObjectName(
            "logoutButton"
        )

        logout.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        logout.clicked.connect(
            self.logout_requested.emit
        )

        layout.addWidget(
            self.page_title
        )

        layout.addStretch()

        layout.addWidget(
            self.role_badge
        )

        layout.addSpacing(10)

        layout.addWidget(
            logout
        )

        return topbar

    # =====================================================
    # NAVIGATION
    # =====================================================

    def _switch_page(
        self,
        index,
    ):
        if not (
            0
            <= index
            < len(self.PAGE_TITLES)
        ):
            return

        self.pages.setCurrentIndex(
            index
        )

        self.page_title.setText(
            self.PAGE_TITLES[index]
        )

        for button_index, button in enumerate(
            self.nav_buttons
        ):
            button.setChecked(
                button_index == index
            )

        if index == 0:
            self.overview_page.refresh()

        if index == 2:
            self.schedule_page.refresh()

        if index == 3:
            self.grades_page.refresh()

        if index == 4:
            self.events_page.refresh()

        if index == 5:
            self.notifications_page.refresh()

    # =====================================================
    # PROFILE
    # =====================================================

    def _handle_profile_updated(
        self,
        profile,
    ):
        self.profile = profile

        self.sidebar_name.setText(
            self._get_full_name()
        )

        self.sidebar_role.setText(
            self._get_readable_role()
        )

        self.role_badge.setText(
            self._get_readable_role()
        )

        self.overview_page.set_profile(
            profile
        )

        self.overview_page.refresh()

    # =====================================================
    # PLACEHOLDER
    # =====================================================

    def _placeholder(
        self,
        title,
        text,
    ):
        page = QWidget()

        page.setObjectName(
            "page"
        )

        layout = QVBoxLayout(
            page
        )

        layout.setContentsMargins(
            28,
            24,
            28,
            28,
        )

        card = QFrame()

        card.setObjectName(
            "placeholderCard"
        )

        card_layout = QVBoxLayout(
            card
        )

        card_layout.setContentsMargins(
            26,
            24,
            26,
            24,
        )

        title_label = QLabel(
            title
        )

        title_label.setObjectName(
            "placeholderTitle"
        )

        description = QLabel(
            text
        )

        description.setObjectName(
            "placeholderText"
        )

        card_layout.addWidget(
            title_label
        )

        card_layout.addSpacing(
            7
        )

        card_layout.addWidget(
            description
        )

        card_layout.addStretch()

        layout.addWidget(
            card
        )

        layout.addStretch()

        return page

    # =====================================================
    # HELPERS
    # =====================================================

    def _get_full_name(self):
        first_name = self.profile.get(
            "first_name",
            "",
        )

        last_name = self.profile.get(
            "last_name",
            "",
        )

        name = (
            f"{first_name} {last_name}"
        ).strip()

        return (
            name
            or self.profile.get(
                "email",
                "User",
            )
        )

    def _get_readable_role(self):
        return (
            self.profile.get(
                "role",
                "",
            )
            .replace("_", " ")
            .title()
        )
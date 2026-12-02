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

from ui.events_page import EventsPage
from ui.grades_page import GradesPage
from ui.admin_audit_page import AdminAuditPage
from ui.admin_overview_page import AdminOverviewPage
from ui.admin_users_page import AdminUsersPage
from ui.manager_academic_structure_page import ManagerAcademicStructurePage
from ui.manager_courses_page import ManagerCoursesPage
from ui.manager_events_page import ManagerEventsPage
from ui.manager_overview_page import ManagerOverviewPage
from ui.manager_schedule_page import ManagerSchedulePage
from ui.manager_students_page import ManagerStudentsPage
from ui.notifications_page import NotificationsPage
from ui.overview_page import OverviewPage
from ui.profile_page import ProfilePage
from ui.schedule_page import SchedulePage
from ui.teacher_assignments_page import TeacherAssignmentsPage
from ui.teacher_courses_page import TeacherCoursesPage
from ui.teacher_gradebook_page import TeacherGradebookPage
from ui.teacher_overview_page import TeacherOverviewPage


class MainWindow(QMainWindow):
    logout_requested = Signal()

    def __init__(self, api_client, profile):
        super().__init__()

        self.api_client = api_client
        self.profile = profile

        self.nav_buttons = []
        self.page_specs = []
        self.page_index_by_key = {}

        self.setObjectName("mainWindow")
        self.setWindowTitle("StudentHub")
        self.resize(1360, 820)
        self.setMinimumSize(1100, 700)

        self._prepare_pages()
        self._build_ui()

    # =====================================================
    # PAGE REGISTRY
    # =====================================================

    def _prepare_pages(self):
        role = self._role()

        if role == "teacher":
            self._prepare_teacher_pages()
        elif role == "academic_manager":
            self._prepare_manager_pages()
        elif role == "admin":
            self._prepare_admin_pages()
        else:
            self._prepare_student_pages()

        self.page_index_by_key = {
            spec["key"]: index
            for index, spec in enumerate(self.page_specs)
        }

    def _add_page(self, key, title, widget):
        self.page_specs.append(
            {
                "key": key,
                "title": title,
                "widget": widget,
            }
        )

    def _prepare_student_pages(self):
        self.overview_page = OverviewPage(
            api_client=self.api_client,
            profile=self.profile,
        )
        self.overview_page.open_page_requested.connect(
            self._switch_page
        )

        self.profile_page = ProfilePage(
            api_client=self.api_client,
            profile=self.profile,
        )
        self.profile_page.profile_updated.connect(
            self._handle_profile_updated
        )

        self.schedule_page = SchedulePage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.grades_page = GradesPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.events_page = EventsPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.notifications_page = NotificationsPage(
            api_client=self.api_client,
            profile=self.profile,
        )
        self.notifications_page.navigate_requested.connect(
            self._switch_page
        )

        self._add_page("overview", "Overview", self.overview_page)
        self._add_page("profile", "Profile", self.profile_page)
        self._add_page("schedule", "Schedule", self.schedule_page)
        self._add_page("grades", "Grades", self.grades_page)
        self._add_page("events", "Events", self.events_page)
        self._add_page(
            "notifications",
            "Notifications",
            self.notifications_page,
        )

    def _prepare_teacher_pages(self):
        self.overview_page = TeacherOverviewPage(
            api_client=self.api_client,
            profile=self.profile,
        )
        self.overview_page.open_page_requested.connect(
            self._switch_page
        )

        self.profile_page = ProfilePage(
            api_client=self.api_client,
            profile=self.profile,
        )
        self.profile_page.profile_updated.connect(
            self._handle_profile_updated
        )

        self.schedule_page = SchedulePage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.courses_page = TeacherCoursesPage(
            api_client=self.api_client,
            profile=self.profile,
        )
        self.courses_page.navigate_requested.connect(
            self._switch_page
        )

        self.assignments_page = TeacherAssignmentsPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.grades_page = TeacherGradebookPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.events_page = EventsPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.notifications_page = NotificationsPage(
            api_client=self.api_client,
            profile=self.profile,
        )
        self.notifications_page.navigate_requested.connect(
            self._switch_page
        )

        self._add_page("overview", "Overview", self.overview_page)
        self._add_page("profile", "Profile", self.profile_page)
        self._add_page("schedule", "Schedule", self.schedule_page)
        self._add_page("courses", "My Courses", self.courses_page)
        self._add_page("assignments", "Assignments", self.assignments_page)
        self._add_page("grades", "Gradebook", self.grades_page)
        self._add_page("events", "Events", self.events_page)
        self._add_page(
            "notifications",
            "Notifications",
            self.notifications_page,
        )

    def _prepare_manager_pages(self):
        self.overview_page = ManagerOverviewPage(
            api_client=self.api_client,
            profile=self.profile,
        )
        self.overview_page.navigate_requested.connect(
            self._switch_page
        )

        self.profile_page = ProfilePage(
            api_client=self.api_client,
            profile=self.profile,
        )
        self.profile_page.profile_updated.connect(
            self._handle_profile_updated
        )

        self.students_page = ManagerStudentsPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.academic_structure_page = (
            ManagerAcademicStructurePage(
                api_client=self.api_client,
                profile=self.profile,
            )
        )

        self.courses_page = ManagerCoursesPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.schedule_page = ManagerSchedulePage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.events_page = ManagerEventsPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self._add_page(
            "overview",
            "Overview",
            self.overview_page,
        )
        self._add_page(
            "profile",
            "Profile",
            self.profile_page,
        )
        self._add_page(
            "students",
            "Students",
            self.students_page,
        )
        self._add_page(
            "academic_structure",
            "Academic Structure",
            self.academic_structure_page,
        )
        self._add_page(
            "courses",
            "Courses",
            self.courses_page,
        )
        self._add_page(
            "schedule",
            "Schedule Management",
            self.schedule_page,
        )
        self._add_page(
            "events",
            "Events Management",
            self.events_page,
        )
    def _prepare_admin_pages(self):
        self.admin_overview_page = AdminOverviewPage(
            api_client=self.api_client,
            profile=self.profile,
        )
        self.admin_overview_page.navigate_requested.connect(
            self._switch_page
        )

        self.profile_page = ProfilePage(
            api_client=self.api_client,
            profile=self.profile,
        )
        self.profile_page.profile_updated.connect(
            self._handle_profile_updated
        )

        self.admin_users_page = AdminUsersPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self.admin_audit_page = AdminAuditPage(
            api_client=self.api_client,
            profile=self.profile,
        )

        self._add_page(
            "overview",
            "Overview",
            self.admin_overview_page,
        )
        self._add_page(
            "profile",
            "Profile",
            self.profile_page,
        )
        self._add_page(
            "users",
            "Users & Access",
            self.admin_users_page,
        )
        self._add_page(
            "audit",
            "Audit Log",
            self.admin_audit_page,
        )
    # =====================================================
    # ROOT
    # =====================================================

    def _build_ui(self):
        root = QWidget()
        root.setObjectName("mainRoot")
        self.setCentralWidget(root)

        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.sidebar = self._create_sidebar()
        self.workspace = self._create_workspace()

        layout.addWidget(self.sidebar)
        layout.addWidget(self.workspace, 1)

    # =====================================================
    # SIDEBAR
    # =====================================================

    def _create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(230)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(18, 24, 18, 22)
        layout.setSpacing(7)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)

        brand_mark = QFrame()
        brand_mark.setObjectName("brandMark")
        brand_mark.setFixedSize(6, 30)

        logo = QLabel("StudentHub")
        logo.setObjectName("sidebarLogo")

        brand_row.addWidget(brand_mark)
        brand_row.addWidget(logo)
        brand_row.addStretch()

        layout.addLayout(brand_row)

        subtitle = QLabel("ACADEMIC PLATFORM")
        subtitle.setObjectName("sidebarSubtitle")
        layout.addWidget(subtitle)

        layout.addSpacing(24)

        for index, spec in enumerate(self.page_specs):
            sidebar_title = spec["title"].replace("&", "&&")
            button = QPushButton(sidebar_title)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setMinimumHeight(44)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda checked=False, page=index:
                self._switch_page(page)
            )

            if index == 0:
                button.setChecked(True)

            self.nav_buttons.append(button)
            layout.addWidget(button)

        layout.addStretch()

        separator = QFrame()
        separator.setObjectName("sidebarSeparator")
        separator.setFixedHeight(1)
        layout.addWidget(separator)
        layout.addSpacing(12)

        self.sidebar_name = QLabel(self._get_full_name())
        self.sidebar_name.setObjectName("sidebarUserName")

        self.sidebar_role = QLabel(self._get_readable_role())
        self.sidebar_role.setObjectName("sidebarUserRole")

        layout.addWidget(self.sidebar_name)
        layout.addWidget(self.sidebar_role)

        return sidebar

    # =====================================================
    # WORKSPACE
    # =====================================================

    def _create_workspace(self):
        workspace = QFrame()
        workspace.setObjectName("workspace")

        layout = QVBoxLayout(workspace)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(self._create_topbar())

        self.pages = QStackedWidget()
        self.pages.setObjectName("pages")

        for spec in self.page_specs:
            self.pages.addWidget(spec["widget"])

        layout.addWidget(self.pages, 1)

        return workspace

    # =====================================================
    # TOP BAR
    # =====================================================

    def _create_topbar(self):
        topbar = QFrame()
        topbar.setObjectName("topbar")
        topbar.setFixedHeight(70)

        layout = QHBoxLayout(topbar)
        layout.setContentsMargins(26, 0, 26, 0)

        first_title = self.page_specs[0]["title"] if self.page_specs else "StudentHub"

        self.page_title = QLabel(first_title)
        self.page_title.setObjectName("pageTitle")

        self.role_badge = QLabel(self._get_readable_role())
        self.role_badge.setObjectName("roleBadge")

        logout = QPushButton("Logout")
        logout.setObjectName("logoutButton")
        logout.setCursor(Qt.CursorShape.PointingHandCursor)
        logout.clicked.connect(self.logout_requested.emit)

        layout.addWidget(self.page_title)
        layout.addStretch()
        layout.addWidget(self.role_badge)
        layout.addSpacing(10)
        layout.addWidget(logout)

        return topbar

    # =====================================================
    # NAVIGATION
    # =====================================================

    def _switch_page(self, page):
        if isinstance(page, str):
            index = self.page_index_by_key.get(page)
            if index is None:
                return
        else:
            try:
                index = int(page)
            except (TypeError, ValueError):
                return

        if not (0 <= index < len(self.page_specs)):
            return

        self.pages.setCurrentIndex(index)
        self.page_title.setText(self.page_specs[index]["title"])

        for button_index, button in enumerate(self.nav_buttons):
            button.setChecked(button_index == index)

        widget = self.page_specs[index]["widget"]
        refresh = getattr(widget, "refresh", None)
        if callable(refresh):
            refresh()

    # =====================================================
    # PROFILE
    # =====================================================

    def _handle_profile_updated(self, profile):
        self.profile = profile

        self.sidebar_name.setText(self._get_full_name())
        self.sidebar_role.setText(self._get_readable_role())
        self.role_badge.setText(self._get_readable_role())

        for spec in self.page_specs:
            widget = spec["widget"]
            set_profile = getattr(widget, "set_profile", None)
            if callable(set_profile):
                set_profile(profile)

        current_widget = self.pages.currentWidget()
        refresh = getattr(current_widget, "refresh", None)
        if callable(refresh):
            refresh()

    # =====================================================
    # PLACEHOLDER
    # =====================================================

    def _placeholder(self, title, text):
        page = QWidget()
        page.setObjectName("page")

        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 28)

        card = QFrame()
        card.setObjectName("placeholderCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(26, 24, 26, 24)

        title_label = QLabel(title)
        title_label.setObjectName("placeholderTitle")

        description = QLabel(text)
        description.setObjectName("placeholderText")
        description.setWordWrap(True)

        card_layout.addWidget(title_label)
        card_layout.addSpacing(7)
        card_layout.addWidget(description)
        card_layout.addStretch()

        layout.addWidget(card)
        layout.addStretch()

        return page

    # =====================================================
    # HELPERS
    # =====================================================

    def _role(self):
        return str(self.profile.get("role") or "student").strip().lower()

    def _get_full_name(self):
        first_name = self.profile.get("first_name", "")
        last_name = self.profile.get("last_name", "")

        name = f"{first_name} {last_name}".strip()

        return name or self.profile.get("email", "User")

    def _get_readable_role(self):
        return self._role().replace("_", " ").title()

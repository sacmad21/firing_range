import sys, os
sys.path.insert(0, os.path.abspath("/home/devzone/MyCenter/projects/firing_range_app"))

from PyQt5.QtWidgets import (
    QApplication, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QListWidget, QListWidgetItem,
    QStackedWidget
)
from PyQt5.QtCore import Qt

# Import Pages
from ui.home_page import HomePage
from ui.users_page import UsersPage
from ui.sessions_page import SessionManager
from ui.trainee_scoring_page import TraineeScoringPage


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Firing Range Training System")
        self.resize(1600, 900)

        # --- Main layouts ---
        main_layout = QVBoxLayout()          # Header + body
        body_layout = QHBoxLayout()          # Left-menu + page-area

        # === HEADER SECTION ===
        header_layout = QHBoxLayout()
        self.back_btn = QPushButton("← Back")
        self.back_btn.setFixedWidth(120)
        self.back_btn.clicked.connect(self.go_home)

        title = QLabel("Firing Range Training System")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")

        header_layout.addWidget(self.back_btn)
        header_layout.addStretch()
        header_layout.addWidget(title)
        header_layout.addStretch()

        main_layout.addLayout(header_layout)

        # === LEFT SIDEBAR ===
        self.menu = QListWidget()
        self.menu.setFixedWidth(250)
        self.menu.addItem("Home")
        self.menu.addItem("Users")
        self.menu.addItem("Sessions")
        self.menu.addItem("Trainee & Scoring")
        self.menu.addItem("Hits")
        self.menu.addItem("Reports")
        self.menu.addItem("Settings")

        self.menu.currentRowChanged.connect(self.menu_navigation)

        body_layout.addWidget(self.menu)

        # === RIGHT CONTENT AREA ===
        self.pages = QStackedWidget()

        # Register pages
        self.home_page = HomePage(self.switch_page)
        self.users_page = UsersPage(self.switch_page)
        self.sessions_page = SessionManager(self.switch_page)
        self.scoring_page = TraineeScoringPage(self.switch_page)

        self.pages.addWidget(self.home_page)        # row 0
        self.pages.addWidget(self.users_page)       # row 1
        self.pages.addWidget(self.sessions_page)    # row 2
        self.pages.addWidget(self.scoring_page)     # row 3

        body_layout.addWidget(self.pages)

        main_layout.addLayout(body_layout)
        self.setLayout(main_layout)

        # Show home by default
        self.pages.setCurrentIndex(0)

    # ===== Navigation Methods =====

    def menu_navigation(self, index):
        """Triggered when sidebar selection changes."""
        self.pages.setCurrentIndex(index)

    def switch_page(self, page_name):
        """Allow internal page navigation via callback."""
        mapping = {
            "home": 0,
            "users": 1,
            "sessions": 2,
            "trainee_scoring": 3
        }
        if page_name in mapping:
            self.pages.setCurrentIndex(mapping[page_name])
            self.menu.setCurrentRow(mapping[page_name])

    def go_home(self):
        """Back button always returns to Home page."""
        self.pages.setCurrentIndex(0)
        self.menu.setCurrentRow(0)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

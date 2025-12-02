from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QFrame, QSpacerItem, QSizePolicy
)
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtCore import Qt


class HomePage(QWidget):
    def __init__(self, switch_page_callback):
        super().__init__()

        self.switch_page_callback = switch_page_callback
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(10)

        # Header
        header = QLabel("Firing Range Training System")
        header.setFont(QFont("Arial", 20, QFont.Bold))
        header.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header)

        # Two-column content area
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)

        # Left column (Navigation buttons)
        left_col = QVBoxLayout()
        left_col.setSpacing(15)

        btn_users = QPushButton("👤 Manage Users")
        btn_users.clicked.connect(lambda: self.switch_page_callback("users"))

        btn_sessions = QPushButton("🎯 Shooting Sessions")
        btn_sessions.clicked.connect(lambda: self.switch_page_callback("sessions"))

        btn_scoring = QPushButton("🎯 Trainee / Scorings")
        btn_scoring.clicked.connect(lambda: self.switch_page_callback("trainee_scoring"))

        btn_reports = QPushButton("📑 Reports")
        btn_reports.clicked.connect(lambda: self.switch_page_callback("reports"))

        btn_archives = QPushButton("🗂 Archives")
        btn_archives.clicked.connect(lambda: self.switch_page_callback("archives"))

        btn_settings = QPushButton("⚙ Settings")
        btn_settings.clicked.connect(lambda: self.switch_page_callback("settings"))

        for btn in [btn_users, btn_sessions, btn_scoring, btn_reports, btn_archives, btn_settings]:
            btn.setMinimumHeight(40)
            left_col.addWidget(btn)

        # Spacer to push content to top
        left_col.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        # Right column (image or banner)
        right_col = QVBoxLayout()
        img_label = QLabel()
        pixmap = QPixmap("asset/home_banner2.jpg")  # placeholder image
        pixmap = pixmap.scaledToWidth(400, Qt.SmoothTransformation)
        img_label.setPixmap(pixmap)
        img_label.setAlignment(Qt.AlignCenter)
        right_col.addWidget(img_label)

        # Add columns
        content_layout.addLayout(left_col, 1)
        content_layout.addLayout(right_col, 1)
        main_layout.addLayout(content_layout)

        # Footer
        footer = QLabel("Status: Ready")
        footer.setFrameStyle(QFrame.Panel | QFrame.Sunken)
        footer.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(footer)

        self.setLayout(main_layout)

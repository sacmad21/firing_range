from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QHBoxLayout, QFormLayout, QListWidget, QFrame, QMessageBox
)
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtCore import Qt
from typing import Dict, Any
from core.trainee_manager import add_trainee   # corrected import
from core.database import get_db


class UsersPage(QWidget):
    def __init__(self, switch_page_callback):
        super().__init__()
        self.switch_page_callback = switch_page_callback
        self.db = get_db()
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(10)

        # Header
        header = QLabel("Manage Users")
        header.setFont(QFont("Arial", 18, QFont.Bold))
        header.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header)

        # Two-column layout
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)

        # Left column - Form + User List
        left_col = QVBoxLayout()
        form_layout = QFormLayout()

        self.id_input = QLineEdit()
        self.name_input = QLineEdit()
        self.rank_input = QLineEdit()
        self.unit_input = QLineEdit()
        self.phone_input = QLineEdit()

        form_layout.addRow("Trainee ID (opt):", self.id_input)
        form_layout.addRow("Name:", self.name_input)
        form_layout.addRow("Rank:", self.rank_input)
        form_layout.addRow("Unit:", self.unit_input)
        form_layout.addRow("Phone:", self.phone_input)

        add_btn = QPushButton("Add Trainee")
        add_btn.clicked.connect(self.handle_add_trainee)

        left_col.addLayout(form_layout)
        left_col.addWidget(add_btn)

        # User list
        self.user_list = QListWidget()
        left_col.addWidget(QLabel("Existing Trainees:"))
        left_col.addWidget(self.user_list)

        # Right column - image
        right_col = QVBoxLayout()
        img_label = QLabel()
        pixmap = QPixmap("assets/users_banner.jpg")  # placeholder image
        pixmap = pixmap.scaledToWidth(400, Qt.SmoothTransformation)
        img_label.setPixmap(pixmap)
        img_label.setAlignment(Qt.AlignCenter)
        right_col.addWidget(img_label)

        # Add columns to layout
        content_layout.addLayout(left_col, 1)
        content_layout.addLayout(right_col, 1)
        main_layout.addLayout(content_layout)

        # Footer
        self.footer = QLabel("Status: Ready")
        self.footer.setFrameStyle(QFrame.Panel | QFrame.Sunken)
        self.footer.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.footer)

        self.setLayout(main_layout)
        self.refresh_user_list()

    def handle_add_trainee(self):
        trainee_data: Dict[str, Any] = {
            "trainee_id": self.id_input.text().strip() or None,
            "trainee_name": self.name_input.text().strip(),
            "rank": self.rank_input.text().strip(),
            "unit": self.unit_input.text().strip(),
            "phone": self.phone_input.text().strip()
        }

        try:
            trainee_id, created = add_trainee(trainee_data)
            if created:
                msg = f"Trainee created: {trainee_id}"
            else:
                msg = f"Trainee already exists: {trainee_id}"
            self.footer.setText(msg)
            self.refresh_user_list()
        except ValueError as ve:
            QMessageBox.warning(self, "Validation Error", str(ve))
            self.footer.setText(f"Error: {str(ve)}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            self.footer.setText("Error: could not add trainee")

    def refresh_user_list(self):
        self.user_list.clear()
        for u in self.db["trainees"].find():
            self.user_list.addItem(f"{u['trainee_id']} - {u['trainee_name']} "
                                   f"({u.get('rank','')} {u.get('unit','')})")

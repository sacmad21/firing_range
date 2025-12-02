from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QHBoxLayout, QFormLayout, QComboBox, QListWidget, QFrame, QMessageBox, QSpinBox, QCheckBox
)
from PyQt5.QtGui import QPixmap, QFont
from PyQt5.QtCore import Qt
from core.session_manager import create_session

from core.database import get_db
import datetime


class SessionsPage(QWidget):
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
        header = QLabel("Shooting Sessions")
        header.setFont(QFont("Arial", 18, QFont.Bold))
        header.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header)

        # Two-column layout
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)

        # Left Column - Form
        left_col = QVBoxLayout()
        form_layout = QFormLayout()

        # Exercise type
        self.exercise_combo = QComboBox()
        self.exercise_combo.addItems(["Custom", "ARC"])
        form_layout.addRow("Exercise:", self.exercise_combo)

        # Weapon
        self.weapon_input = QLineEdit("5.56mm INSAS Rifle")
        form_layout.addRow("Weapon:", self.weapon_input)

        # Range
        self.range_combo = QComboBox()
        self.range_combo.addItems(["10", "25", "50", "100", "150", "200", "300"])
        form_layout.addRow("Range (m):", self.range_combo)

        # Type of fire
        self.type_of_fire = QLineEdit()
        form_layout.addRow("Type of Fire:", self.type_of_fire)

        # Type of practice
        self.practice_name = QLineEdit()
        self.practice_type = QComboBox()
        self.practice_type.addItems(["Grouping", "Zeroing", "Application", "Snap"])
        form_layout.addRow("Practice Name:", self.practice_name)
        form_layout.addRow("Practice Type:", self.practice_type)

        # Rounds allotted
        self.rounds_spin = QSpinBox()
        self.rounds_spin.setRange(0, 500)
        self.rounds_spin.setValue(5)
        form_layout.addRow("Rounds Allotted:", self.rounds_spin)

        # Firing position
        self.position_input = QLineEdit("Standing")
        form_layout.addRow("Firing Position:", self.position_input)

        # Timings
        self.time_sec = QSpinBox(); self.time_sec.setRange(0, 300); self.time_sec.setValue(10)
        self.exposures = QSpinBox(); self.exposures.setRange(0, 50); self.exposures.setValue(5)
        self.uptime = QSpinBox(); self.uptime.setRange(0, 60); self.uptime.setValue(5)
        self.downtime = QSpinBox(); self.downtime.setRange(0, 60); self.downtime.setValue(3)
        form_layout.addRow("Time (sec):", self.time_sec)
        form_layout.addRow("Exposures:", self.exposures)
        form_layout.addRow("Uptime (sec):", self.uptime)
        form_layout.addRow("Downtime (sec):", self.downtime)

        # Environment
        self.time_of_day = QComboBox()
        self.time_of_day.addItems(["Day", "Night"])
        self.only_static = QCheckBox("Only Static Target")
        self.terrain_spin = QSpinBox(); self.terrain_spin.setRange(0, 10); self.terrain_spin.setValue(1)
        form_layout.addRow("Time of Day:", self.time_of_day)
        form_layout.addRow(self.only_static)
        form_layout.addRow("Terrain:", self.terrain_spin)

        # Target
        self.target_type = QLineEdit("Fig11 Line")
        form_layout.addRow("Target Type:", self.target_type)

        # Submit button
        add_btn = QPushButton("Create Session")
        add_btn.clicked.connect(self.handle_create_session)

        left_col.addLayout(form_layout)
        left_col.addWidget(add_btn)

        # Right Column - Image + Session List
        right_col = QVBoxLayout()
        img_label = QLabel()
        pixmap = QPixmap("assets/sessions_banner.jpg")  # placeholder image
        pixmap = pixmap.scaledToWidth(400, Qt.SmoothTransformation)
        img_label.setPixmap(pixmap)
        img_label.setAlignment(Qt.AlignCenter)
        right_col.addWidget(img_label)

        self.session_list = QListWidget()
        right_col.addWidget(QLabel("Existing Sessions:"))
        right_col.addWidget(self.session_list)

        # Add both columns
        content_layout.addLayout(left_col, 1)
        content_layout.addLayout(right_col, 1)
        main_layout.addLayout(content_layout)

        # Footer
        self.footer = QLabel("Status: Ready")
        self.footer.setFrameStyle(QFrame.Panel | QFrame.Sunken)
        self.footer.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.footer)

        self.setLayout(main_layout)
        self.refresh_sessions()

    def handle_create_session(self):
        try:
            session_doc = {
                "sessionMeta": {
                    "session_id": f"S{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}",
                    "created_at": datetime.datetime.now().isoformat(),
                    "instructor": "Admin"
                },
                "exercise": self.exercise_combo.currentText(),
                "weapon": self.weapon_input.text(),
                "type_of_fire": self.type_of_fire.text(),
                "range_m": int(self.range_combo.currentText()),
                "practice": {
                    "name": self.practice_name.text(),
                    "type": self.practice_type.currentText(),
                    "rounds_allotted": self.rounds_spin.value()
                },
                "position": self.position_input.text(),
                "environment": {
                    "time_of_day": self.time_of_day.currentText(),
                    "only_static_target": self.only_static.isChecked(),
                    "terrain": self.terrain_spin.value()
                },
                "target": {
                    "type": self.target_type.text(),
                    "image_ref": None
                },
                "timings": {
                    "time_sec": self.time_sec.value(),
                    "exposures": self.exposures.value(),
                    "uptime_sec": self.uptime.value(),
                    "downtime_sec": self.downtime.value()
                },
                "trainees": []  # to be assigned later
            }

            inserted = create_shooting_session(session_doc)
            self.footer.setText(f"Session created: {inserted['sessionMeta']['session_id']}")
            self.refresh_sessions()

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            self.footer.setText("Error creating session")

    def refresh_sessions(self):
        self.session_list.clear()
        for s in self.db["sessions"].find().sort("sessionMeta.created_at", -1):
            self.session_list.addItem(f"{s['sessionMeta']['session_id']} - {s['weapon']} ({s['range_m']}m)")

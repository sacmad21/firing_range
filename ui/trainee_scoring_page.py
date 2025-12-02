import os
from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit, 
    QComboBox, QSpinBox, QPushButton, QTableWidget, QTableWidgetItem, 
    QTextEdit, QHeaderView, QMessageBox
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt

from core.database import get_db

from PyQt5.QtWidgets import QSlider
from PyQt5.QtCore import Qt

from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from core.session_manager import create_session, get_next_session_id
from core.database import get_db
from utils.validators import validate_parameters
from core.image_generator import generate_composite_image  # your earlier function



class TraineeScoringPage(QWidget):


    def __init__(self, switch_page_callback):
        super().__init__()
        self.switch_page_callback = switch_page_callback

        self.setWindowTitle("Trainee Assignment & Scoring")
        self.resize(1400, 900)

        # === Assignment Info ===
        self.session_id = QComboBox()
        self.lane = QSpinBox(); self.lane.setRange(1, 50)

        self.trainee_id = QComboBox()
        self.trainee_name = QLineEdit()
        self.trainee_name.setReadOnly(True)  # auto-filled from selection


        self.weapon = QComboBox()
        self.target = QComboBox()

        self.rounds = QSpinBox(); self.rounds.setRange(1, 500)
        self.practice_type = QComboBox()
        self.practice_type.addItems(["Grouping", "Zeroing", "Application", "Snap"])

        # === Preview ===
        self.preview_label = QLabel("Target Preview")
        self.preview_label.setFixedSize(400, 400)
        self.preview_label.setStyleSheet("border: 1px solid gray; background: #fafafa;")

        # === Scoring Summary ===
        self.accuracy_label = QLabel("Accuracy: -")
        self.grouping_label = QLabel("Grouping: -")
        self.total_score_label = QLabel("Total Score: -")
        self.pass_fail_label = QLabel("Pass/Fail: -")
        self.exposures_summary = QTextEdit()
        self.exposures_summary.setReadOnly(True)

        # === Buttons ===
        self.save_btn = QPushButton("Save Assignment")
        self.update_btn = QPushButton("Update Assignment")
        self.delete_btn = QPushButton("Delete Assignment")
        self.clear_btn = QPushButton("Clear")
        self.refresh_btn = QPushButton("Refresh")
        self.calc_score_btn = QPushButton("Calculate Score")
        self.export_score_btn = QPushButton("Export Score")

        # === Table ===
        self.table = QTableWidget()

        # Build Layout
        self.init_UI()

    def init_UI(self):
        main_layout = QVBoxLayout()

        # === Upper Part (3-column layout) ===
        upper_layout = QHBoxLayout()

        # --- Left Column: Assignment Info ---
        left_form = QFormLayout()
        left_form.addRow("Session ID:", self.session_id)
        left_form.addRow("Lane:", self.lane)
        left_form.addRow("Trainee ID:", self.trainee_id)
        left_form.addRow("Trainee Name:", self.trainee_name)
        left_form.addRow("Weapon:", self.weapon)
        left_form.addRow("Target:", self.target)
        left_form.addRow("Rounds Allotted:", self.rounds)
        left_form.addRow("Practice Type:", self.practice_type)
        upper_layout.addLayout(left_form)

        # --- Middle Column: Preview ---
        mid_layout = QVBoxLayout()
        mid_layout.addWidget(QLabel("Composite Preview"))
        mid_layout.addWidget(self.preview_label)
        upper_layout.addLayout(mid_layout)

        # --- Right Column: Scoring Summary ---
        right_form = QFormLayout()
        right_form.addRow("Accuracy:", self.accuracy_label)
        right_form.addRow("Grouping:", self.grouping_label)
        right_form.addRow("Total Score:", self.total_score_label)
        right_form.addRow("Result:", self.pass_fail_label)
        right_form.addRow(QLabel("Exposure Breakdown:"))
        right_form.addRow(self.exposures_summary)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.update_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.clear_btn)
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addWidget(self.calc_score_btn)
        btn_layout.addWidget(self.export_score_btn)
        right_form.addRow(btn_layout)

        upper_layout.addLayout(right_form)
        main_layout.addLayout(upper_layout)

        # === Lower Part – Data Table ===
        self.table.setColumnCount(13)
        self.table.setHorizontalHeaderLabels([
            "Session ID", "Lane", "Trainee ID", "Trainee Name",
            "Weapon", "Target", "Rounds", "Practice", "Accuracy %",
            "Grouping", "Total Score", "Pass/Fail", "Updated At"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        main_layout.addWidget(self.table)

        self.setLayout(main_layout)

        # === Signals ===
        self.clear_btn.clicked.connect(self.clear_form)
        self.refresh_btn.clicked.connect(self.load_assignments)
        self.save_btn.clicked.connect(self.save_assignment)
        self.update_btn.clicked.connect(self.update_assignment)
        self.delete_btn.clicked.connect(self.delete_assignment)
        self.calc_score_btn.clicked.connect(self.calculate_score)
        self.table.cellClicked.connect(self.load_selected_assignment)

        self.session_id.currentIndexChanged.connect(self.load_session_details)
        # Initial load
        self.load_sessions()
        self.load_assignments()

        self.load_trainees()
        self.trainee_id.currentIndexChanged.connect(self.trainee_selected)

    # === Placeholder Functions (to be implemented with DB) ===

    def load_sessions(self):
        """Populate session_id dropdown from DB."""
        db = get_db()
        sessions = db["sessions"].find().sort("created_at", -1)
        self.session_id.clear()
        for s in sessions:
            self.session_id.addItem(s["session_id"])



    def load_trainees(self):
        """Populate trainee dropdown from DB."""
        db = get_db()
        users = db["users"].find({"role": "trainee"}).sort("name", 1)

        self.trainee_id.clear()
        for u in users:
            trainee_id = u.get("user_id", "")
            trainee_name = u.get("name", "")
            if trainee_id:
                self.trainee_id.addItem(f"{trainee_id} - {trainee_name}", user=u)


    def load_session_details(self):
        """Load details of the selected session into assignment form."""
        session_id = self.session_id.currentText()
        if not session_id:
            return

        db = get_db()
        session = db["sessions"].find_one({"session_id": session_id})
        if not session:
            return

        # Populate weapon
        self.weapon.clear()
        self.weapon.addItem(session.get("weapon", "Unknown"))

        # Populate target
        self.target.clear()
        if "target" in session:
            self.target.addItem(session["target"]["type"])

        # Populate rounds and practice
        practice = session.get("practice", {    })
        if practice:
            self.rounds.setValue(practice.get("rounds_allotted", 1))
            self.practice_type.setCurrentText(practice.get("type", "Grouping"))

        # Preview target composite
        if "composite_ref" in session and os.path.exists(session["composite_ref"]):
            self.preview_label.setPixmap(QPixmap(session["composite_ref"]).scaled(400, 400, Qt.KeepAspectRatio))
        else:
            self.preview_label.clear()
            self.preview_label.setText("No preview available")



    def trainee_selected(self, index):
        """When trainee is selected, auto-fill trainee name."""
        user = self.trainee_id.itemData(index)
        if user:
            self.trainee_name.setText(user.get("name", ""))


    def load_assignments(self):
        """Load trainee assignments into table."""
        db = get_db()
        assignments = db["assignments"].find().sort("updated_at", -1)
        self.table.setRowCount(0)
        for row, a in enumerate(assignments):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(a["session_id"]))
            self.table.setItem(row, 1, QTableWidgetItem(str(a["lane"])))
            self.table.setItem(row, 2, QTableWidgetItem(a["trainee_id"]))
            self.table.setItem(row, 3, QTableWidgetItem(a["trainee_name"]))
            self.table.setItem(row, 4, QTableWidgetItem(a["weapon"]))
            self.table.setItem(row, 5, QTableWidgetItem(a["target"]))
            self.table.setItem(row, 6, QTableWidgetItem(str(a["rounds_allotted"])))
            self.table.setItem(row, 7, QTableWidgetItem(a["practice_type"]))
            self.table.setItem(row, 8, QTableWidgetItem(str(a.get("accuracy", "-"))))
            self.table.setItem(row, 9, QTableWidgetItem(str(a.get("grouping", "-"))))
            self.table.setItem(row, 10, QTableWidgetItem(str(a.get("total_score", "-"))))
            self.table.setItem(row, 11, QTableWidgetItem(a.get("pass_fail", "-")))
            self.table.setItem(row, 12, QTableWidgetItem(str(a.get("updated_at", ""))))

    def clear_form(self):
        self.lane.setValue(1)
        self.trainee_id.clear()
        self.trainee_name.clear()
        self.rounds.setValue(1)
        self.accuracy_label.setText("Accuracy: -")
        self.grouping_label.setText("Grouping: -")
        self.total_score_label.setText("Total Score: -")
        self.pass_fail_label.setText("Pass/Fail: -")
        self.exposures_summary.clear()
        self.preview_label.clear()

    def save_assignment(self):
        QMessageBox.information(self, "TODO", "Save trainee assignment")

    def update_assignment(self):
        QMessageBox.information(self, "TODO", "Update trainee assignment")

    def delete_assignment(self):
        QMessageBox.information(self, "TODO", "Delete trainee assignment")

    def calculate_score(self):
        QMessageBox.information(self, "TODO", "Compute scores from hits")

    def load_selected_assignment(self, row, column):
        QMessageBox.information(self, "TODO", "Load assignment into form for editing")

import os
from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit, QComboBox,
    QSpinBox, QPushButton, QTableWidget, QTableWidgetItem, QCheckBox, QTextEdit,
    QHeaderView, QMessageBox
)

from PyQt5.QtWidgets import QSlider
from PyQt5.QtCore import Qt

from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from core.session_manager import create_session, get_next_session_id
from core.database import get_db
from utils.validators import validate_parameters
from core.image_generator import generate_composite_image  # your earlier function

import os

# ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")
ASSETS_DIR = "asset"


def load_target_files() -> list:
    """Load available target image filenames from assets/targets/"""
    target_dir = os.path.join(ASSETS_DIR, "targets")
    if not os.path.exists(target_dir):
        return []
    return [f for f in os.listdir(target_dir) if f.lower().endswith((".png", ".jpg", ".jpeg"))]

def load_terrain_names() -> list:
    """Load available terrain folder names from assets/location/"""
    location_dir = os.path.join(ASSETS_DIR, "location")
    if not os.path.exists(location_dir):
        return []
    return [d for d in os.listdir(location_dir) if os.path.isdir(os.path.join(location_dir, d))]


class SessionManager(QWidget):

    def __init__(self, switch_page_callback):
        super().__init__()
        self.switch_page_callback = switch_page_callback
        self.resize(1400, 900)

        # === Session Info ===
        self.session_id = QLineEdit()
        self.instructor = QLineEdit()
        self.notes = QTextEdit()

        # === Exercise Config ===
        self.exercise = QComboBox()
        self.exercise.addItems(["Custom", "ARC"])

        weaponlist = [ "5.56mm INSAS Rifle", "AK-47", "Pistol" ]
        self.weapon = QComboBox()
        self.weapon.addItems(weaponlist)

        self.type_of_fire = QComboBox()
        self.type_of_fire.addItems(["Single", "Burst", "Auto"])

        self.position = QComboBox()
        self.position.addItems(["Standing", "Kneeling", "Prone", "Sitting"])

        # === Target Config ===
        self.target_type = QComboBox()
        targets = load_target_files()
        if targets:
            self.target_type.addItems(targets)
        else:
            self.target_type.addItem("No targets found")


        self.rounds = QSpinBox()
        self.rounds.setRange(1, 500)

        self.practice_name = QLineEdit()
        self.practice_type = QComboBox()
        self.practice_type.addItems(["Grouping", "Zeroing", "Application", "Snap"])

        # === Timings Config ===
        self.time_sec = QSpinBox(); self.time_sec.setRange(0, 300)
        self.exposures = QSpinBox(); self.exposures.setRange(0, 50)
        self.uptime = QSpinBox(); self.uptime.setRange(0, 60)
        self.downtime = QSpinBox(); self.downtime.setRange(0, 60)

        # === Environment Config ===
        self.time_of_day = QComboBox(); self.time_of_day.addItems(["Day", "Night"])
        self.static_target = QCheckBox("Only Static Target")
        
        
        self.terrain = QComboBox()
        terrains = load_terrain_names()
        if terrains:
            self.terrain.addItems(terrains)
        else:
            self.terrain.addItem("No terrain found")

        # === Preview ===
        self.preview_label = QLabel("Target Preview")


        # === Buttons ===
        self.save_btn = QPushButton("Save")
        self.update_btn = QPushButton("Update")
        self.clear_btn = QPushButton("Clear")
        self.refresh_btn = QPushButton("Refresh")
        self.delete_btn = QPushButton("Delete")
        
        # === Table ===
        self.table = QTableWidget()

        self.target_type.currentIndexChanged.connect(self.update_preview)
        self.terrain.currentIndexChanged.connect(self.update_preview)

        # === Range Selector ===
        self.range_slider = QSlider(Qt.Horizontal)
        self.range_slider.setMinimum(0)
        self.range_slider.setMaximum(6)
        self.range_slider.setTickPosition(QSlider.TicksBelow)
        self.range_slider.setTickInterval(1)
        self.range_slider.setSingleStep(1)

        self.range_values = [10, 25, 50, 100, 150, 200, 300]
        self.range_slider.setValue(2)  # default = 50m
        self.range_label = QLabel(f"Range: {self.range_values[self.range_slider.value()]}m")

        # Connect slider to update label and preview
        self.range_slider.valueChanged.connect(self.update_range_label)
        self.range_slider.valueChanged.connect(self.update_preview)




        # Filters
        self.filter_exercise = QComboBox()
        self.filter_exercise.addItem("All")
        self.filter_exercise.addItems(["Custom", "ARC"])

        self.filter_weapon = QComboBox()
        self.filter_weapon.clear()
        self.filter_weapon.addItem("All")
        self.filter_weapon.addItems(weaponlist)

        self.filter_environment = QComboBox()
        self.filter_environment.addItem("All")
        self.filter_environment.addItems(["Day", "Night"])

        self.filter_text = QLineEdit()
        self.filter_text.setPlaceholderText("Search by Instructor or Practice")

        self.apply_filter_btn = QPushButton("Apply Filter")
        self.clear_filter_btn = QPushButton("Clear Filter")



        self.update_preview()
        # Build Layout
        self.init_UI()


    def update_range_label(self, value):
        """Update label when range slider is moved."""
        self.range_label.setText(f"Range: {self.range_values[value]}m")



    def init_UI(self):
        main_layout = QVBoxLayout()

        # === Upper Part (3-column layout) ===
        upper_layout = QHBoxLayout()

        # --- Left Column: Session Info + Exercise Config ---
        left_form = QFormLayout()
        self.session_id.setReadOnly(True)
        self.session_id.setText(get_next_session_id())
        left_form.addRow("Session ID:", self.session_id)
        left_form.addRow("Instructor:", self.instructor)
        left_form.addRow("Notes:", self.notes)
        left_form.addRow("Exercise:", self.exercise)
        left_form.addRow("Weapon:", self.weapon)
        left_form.addRow("Type of Fire:", self.type_of_fire)
        left_form.addRow("Position:", self.position)
        left_form.addRow("Range (m):", self.range_slider)
        left_form.addRow(self.range_label)
        

        # --- Middle Column: Composite Preview ---
        image_layout = QVBoxLayout()
        self.preview_label.setFixedSize(980, 560)
        self.preview_label.setStyleSheet("border: 1px solid gray; background: #fafafa;")
        image_layout.addWidget(QLabel("Target Preview"))
        image_layout.addWidget(self.preview_label)
        

        # --- Right Column: Target + Timings + Environment ---
        right_form = QFormLayout()
        right_form.addRow("Target:", self.target_type)
        right_form.addRow("Rounds Allotted:", self.rounds)
        right_form.addRow("Practice Name:", self.practice_name)
        right_form.addRow("Practice Type:", self.practice_type)
        right_form.addRow("Time (sec):", self.time_sec)
        right_form.addRow("Exposures:", self.exposures)
        right_form.addRow("Uptime (sec):", self.uptime)
        right_form.addRow("Downtime (sec):", self.downtime)
        right_form.addRow("Time of Day:", self.time_of_day)
        right_form.addRow(self.static_target)
        right_form.addRow("Terrain:", self.terrain)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.update_btn)
        btn_layout.addWidget(self.clear_btn)
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addWidget(self.delete_btn)

        right_form.addRow(btn_layout)
        
        upper_layout.addLayout(left_form)
        upper_layout.addLayout(right_form)
        upper_layout.addLayout(image_layout)

        main_layout.addLayout(upper_layout)


        # === Filter Bar ===
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Exercise:"))
        filter_layout.addWidget(self.filter_exercise)
        filter_layout.addWidget(QLabel("Weapon:"))
        filter_layout.addWidget(self.filter_weapon)
        filter_layout.addWidget(QLabel("Environment:"))
        filter_layout.addWidget(self.filter_environment)
        filter_layout.addWidget(self.filter_text)
        filter_layout.addWidget(self.apply_filter_btn)
        filter_layout.addWidget(self.clear_filter_btn)

        main_layout.addLayout(filter_layout)






        # === Lower Part – Data Table ===
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Session ID", "Exercise", "Weapon", "Practice", "Environment", "Created At"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        main_layout.addLayout(filter_layout)
        main_layout.addWidget(self.table)

        self.setLayout(main_layout)

        # === Signals ===
        self.clear_btn.clicked.connect(self.clear_form)
        self.refresh_btn.clicked.connect(self.load_sessions)
        self.save_btn.clicked.connect(self.create_session_from_form)
        self.update_btn.clicked.connect(self.update_session_from_form)
        self.table.cellClicked.connect(self.load_selected_session)
        self.delete_btn.clicked.connect(self.delete_session)


        self.apply_filter_btn.clicked.connect(lambda: self.load_sessions(apply_filters=True))
        self.clear_filter_btn.clicked.connect(self.reset_filters)

        # Initial load
        self.load_sessions()


    def reset_filters(self):
        self.filter_exercise.setCurrentIndex(0)
        self.filter_weapon.setCurrentIndex(0)
        self.filter_environment.setCurrentIndex(0)
        self.filter_text.clear()
        self.load_sessions()


    def update_session_from_form(self):
        """Update an existing session in DB."""
        params = self.collect_form_data()
        valid, errors = validate_parameters(params)
        if not valid:
            QMessageBox.critical(self, "Validation Error", "\n".join(errors))
            return

        db = get_db()
        coll = db["sessions"]

        session_id = self.session_id.text()
        
        existing = coll.find_one({"session_id": session_id})
        if not existing:
            QMessageBox.warning(self, "Not Found", f"Session {session_id} does not exist.")
            return

        params["updated_at"] = datetime.utcnow()

        try:
            coll.update_one({"session_id": session_id}, {"$set": params})
            QMessageBox.information(self, "Success", f"Session {session_id} updated.")
            self.load_sessions()
            self.update_preview()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update session: {e}")




    def collect_form_data(self) -> dict:
        """Collects session parameters from form."""
        params = {
            "sessionMeta": {
                "session_id": self.session_id.text(),
                "created_at": datetime.utcnow().isoformat(),
                "instructor": self.instructor.text(),
                "notes": self.notes.toPlainText()
            },
            "exercise": self.exercise.currentText(),
            "weapon": self.weapon.currentText(),
            "type_of_fire": self.type_of_fire.currentText(),
            "range_m": self.range_values[self.range_slider.value()],

            "practice": {
                "name": self.practice_name.text(),
                "type": self.practice_type.currentText(),
                "rounds_allotted": self.rounds.value()
            },
            "position": self.position.currentText(),
            "environment": {
                "time_of_day": self.time_of_day.currentText(),
                "only_static_target": self.static_target.isChecked(),
                "terrain": self.terrain.currentText(),
                "bg_ref": os.path.join(ASSETS_DIR, "location", self.terrain.currentText(), "bg.png")
            },
            "target": {
                "type": self.target_type.currentText(),
                "image_ref": os.path.join(ASSETS_DIR, "targets", self.target_type.currentText())
            }, 
           "timings": {
                "time_sec": self.time_sec.value(),
                "exposures": self.exposures.value(),
                "uptime_sec": self.uptime.value(),
                "downtime_sec": self.downtime.value()
            },
            "trainees": []
        }
        return params


    def delete_session(self):
        """Delete selected session by ID."""
        session_id = self.session_id.text()
        if not session_id:
            QMessageBox.warning(self, "Warning", "No session selected to delete.")
            return

        confirm = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete session {session_id}?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if confirm == QMessageBox.Yes:
            db = get_db()
            coll = db["sessions"]
            try:
                result = coll.delete_one({"session_id": session_id})
                if result.deleted_count > 0:
                    QMessageBox.information(self, "Deleted", f"Session {session_id} deleted.")
                    self.load_sessions()
                    self.clear_form()
                    self.update_preview()
                else:
                    QMessageBox.warning(self, "Not Found", f"Session {session_id} does not exist.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete session: {e}")



    def create_session_from_form(self):
        """Save new session to DB with validation and image generation."""
        self.session_id.setText(get_next_session_id())

        params = self.collect_form_data()
        valid, errors = validate_parameters(params)
        if not valid:
            QMessageBox.critical(self, "Validation Error", "\n".join(errors))
            return
        try:
            session_doc, created = create_session(self.session_id.text(), params)
            
            if created:
                QMessageBox.information(self, "Success", f"Session {session_doc['session_id']} created.")
                self.load_sessions()
                self.session_id.setText(get_next_session_id())
                self.clear_form(reset_session_id=False)
                self.update_preview()
            else:
                QMessageBox.warning(self, "Warning", f"Session {session_doc['session_id']} already exists.")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))


    def clear_form(self, reset_session_id=True):
        """Reset form fields to defaults."""
        if reset_session_id:
            self.session_id.setText(get_next_session_id())
        self.instructor.clear()
        self.notes.clear()
        self.practice_name.clear()
        self.rounds.setValue(1)
        self.preview_label.clear()


    def load_sessions(self, apply_filters=False):
        """Load sessions into table, with optional filters."""
        db = get_db()
        coll = db["sessions"]

        query = {}
        if apply_filters:
            if self.filter_exercise.currentText() != "All":
                query["exercise"] = self.filter_exercise.currentText()
            if self.filter_weapon.currentText() != "All":
                query["weapon"] = self.filter_weapon.currentText()
            if self.filter_environment.currentText() != "All":
                query["environment.time_of_day"] = self.filter_environment.currentText()
            if self.filter_text.text():
                regex = {"$regex": self.filter_text.text(), "$options": "i"}
                query["$or"] = [
                    {"sessionMeta.instructor": regex},
                    {"practice.name": regex}
                ]

        sessions = coll.find(query).sort("created_at", -1)

        headers = [
            "Session ID", "Instructor", "Exercise", "Weapon", "Type of Fire",
            "Position", "Target", "Practice", "Rounds", "Time(sec)",
            "Exposures", "Environment", "Created At"
        ]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setRowCount(0)

        for row, session in enumerate(sessions):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(session["session_id"]))
            self.table.setItem(row, 1, QTableWidgetItem(session["sessionMeta"].get("instructor", "")))
            self.table.setItem(row, 2, QTableWidgetItem(session["exercise"]))
            self.table.setItem(row, 3, QTableWidgetItem(session["weapon"]))
            self.table.setItem(row, 4, QTableWidgetItem(session.get("type_of_fire", "")))
            self.table.setItem(row, 5, QTableWidgetItem(session.get("position", "")))
            self.table.setItem(row, 6, QTableWidgetItem(session["target"]["type"]))
            self.table.setItem(row, 7, QTableWidgetItem(session["practice"]["name"]))
            self.table.setItem(row, 8, QTableWidgetItem(str(session["practice"]["rounds_allotted"])))
            self.table.setItem(row, 9, QTableWidgetItem(str(session["timings"]["time_sec"])))
            self.table.setItem(row, 10, QTableWidgetItem(str(session["timings"]["exposures"])))
            self.table.setItem(row, 11, QTableWidgetItem(session["environment"]["time_of_day"]))
            self.table.setItem(row, 12, QTableWidgetItem(str(session["created_at"])))



    def load_all_sessions(self):
        """Load sessions into table with full details."""
        db = get_db()
        sessions = db["sessions"].find().sort("created_at", -1)

        headers = [
            "Session ID", "Instructor", "Exercise", "Weapon", "Type of Fire",
            "Position", "Target", "Practice", "Rounds", "Time(sec)",
            "Exposures", "Environment", "Created At"
        ]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setRowCount(0)

        for row, session in enumerate(sessions):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(session["session_id"]))
            self.table.setItem(row, 1, QTableWidgetItem(session["sessionMeta"].get("instructor", "")))
            self.table.setItem(row, 2, QTableWidgetItem(session["exercise"]))
            self.table.setItem(row, 3, QTableWidgetItem(session["weapon"]))
            self.table.setItem(row, 4, QTableWidgetItem(session.get("type_of_fire", "")))
            self.table.setItem(row, 5, QTableWidgetItem(session.get("position", "")))
            self.table.setItem(row, 6, QTableWidgetItem(session["target"]["type"]))
            self.table.setItem(row, 7, QTableWidgetItem(session["practice"]["name"]))
            self.table.setItem(row, 8, QTableWidgetItem(str(session["practice"]["rounds_allotted"])))
            self.table.setItem(row, 9, QTableWidgetItem(str(session["timings"]["time_sec"])))
            self.table.setItem(row, 10, QTableWidgetItem(str(session["timings"]["exposures"])))
            self.table.setItem(row, 11, QTableWidgetItem(session["environment"]["time_of_day"]))
            self.table.setItem(row, 12, QTableWidgetItem(str(session["created_at"])))



    def load_selected_session(self, row, column):
        """Load clicked session into form."""
        session_id = self.table.item(row, 0).text()
        db = get_db()
        session = db["sessions"].find_one({"session_id": session_id})
        if session:
            self.session_id.setText(session["session_id"])
            self.instructor.setText(session.get("sessionMeta", {}).get("instructor", ""))
            self.notes.setText(session.get("sessionMeta", {}).get("notes", ""))
            self.exercise.setCurrentText(session["exercise"])
            self.weapon.setCurrentText(session["weapon"])
            self.type_of_fire.setCurrentText(session.get("type_of_fire", "Single"))
            self.position.setCurrentText(session.get("position", "Standing"))
            self.practice_name.setText(session["practice"]["name"])
            self.practice_type.setCurrentText(session["practice"]["type"])
            self.rounds.setValue(session["practice"]["rounds_allotted"])
            self.time_sec.setValue(session["timings"]["time_sec"])
            self.exposures.setValue(session["timings"]["exposures"])
            self.uptime.setValue(session["timings"]["uptime_sec"])
            self.downtime.setValue(session["timings"]["downtime_sec"])
            self.time_of_day.setCurrentText(session["environment"]["time_of_day"])
            self.static_target.setChecked(session["environment"]["only_static_target"])
            self.terrain.setCurrentText(str(session["environment"]["terrain"]))
            if "composite_ref" in session and os.path.exists(session["composite_ref"]):
                self.preview_label.setPixmap(QPixmap(session["composite_ref"]).scaled(400, 400, Qt.KeepAspectRatio))


    def update_preview(self):
        """Generate and display composite preview instantly when target/terrain changes."""
        target_file = os.path.join(ASSETS_DIR, "targets", self.target_type.currentText())
        bg_file = os.path.join(ASSETS_DIR, "location", self.terrain.currentText(), "bg.png")

        if not os.path.exists(target_file) or not os.path.exists(bg_file):
            self.preview_label.setText("Missing assets")
            return

        try:
            range_m = self.range_values[self.range_slider.value()]
            composite_path = generate_composite_image(
                target_file, bg_file, distance=range_m
            )
            self.preview_label.setPixmap(QPixmap(composite_path).scaled(980, 560, Qt.KeepAspectRatio))

        except Exception as e:
            self.preview_label.setText(f"Error: {e}")
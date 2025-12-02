import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QComboBox, QSpinBox, QPushButton, QTableWidget,
    QTableWidgetItem, QCheckBox, QRadioButton, QHeaderView, QTextEdit
)
from PyQt5.QtGui import QPixmap
from core.session_manager import create_session, get_next_session_id, get_db


class SessionManager(QWidget):

    def __init__(self, switch_page_callback):
        super().__init__()
        self.switch_page_callback = switch_page_callback

        init_UI(self)


    def init_UI(self):
        self.setWindowTitle("Session Manager")
        self.resize(1400, 900)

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

        upper_layout.addLayout(left_form)

        # --- Middle Column: Composite Preview ---
        middle_layout = QVBoxLayout()
        self.preview_label.setFixedSize(400, 400)
        self.preview_label.setStyleSheet("border: 1px solid gray; background: #fafafa;")
        middle_layout.addWidget(QLabel("Target Preview"))
        middle_layout.addWidget(self.preview_label)
        upper_layout.addLayout(middle_layout)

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

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.update_btn)
        btn_layout.addWidget(self.clear_btn)
        btn_layout.addWidget(self.refresh_btn)
        right_form.addRow(btn_layout)

        upper_layout.addLayout(right_form)

        main_layout.addLayout(upper_layout)

        # === Lower Part – Data Table ===
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Session ID", "Exercise", "Weapon", "Practice", "Environment", "Created At"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        main_layout.addWidget(self.table)

        self.setLayout(main_layout)

        # === Signals ===
        self.clear_btn.clicked.connect(self.clear_form)
        self.refresh_btn.clicked.connect(self.load_sessions)
        self.save_btn.clicked.connect(self.create_session_from_form)
        self.update_btn.clicked.connect(self.update_session_from_form)
        self.table.cellClicked.connect(self.load_selected_session)

    def load_sessions(self):
        db = get_db()
        sessions = db["sessions"].find().sort("created_at", -1)
        self.table.setRowCount(0)
        for row, session in enumerate(sessions):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(session["session_id"]))
            self.table.setItem(row, 1, QTableWidgetItem(session["exercise"]))
            self.table.setItem(row, 2, QTableWidgetItem(session["weapon"]))
            self.table.setItem(row, 3, QTableWidgetItem(session["practice"]["name"]))
            self.table.setItem(row, 4, QTableWidgetItem(session["environment"]["time_of_day"]))
            self.table.setItem(row, 5, QTableWidgetItem(str(session["created_at"])))

    def load_selected_session(self, row, column):
        session_id = self.table.item(row, 0).text()
        db = get_db()
        session = db["sessions"].find_one({"session_id": session_id})
        if session:
            self.session_id.setText(session["session_id"])
            self.instructor.setText(session.get("sessionMeta", {}).get("instructor", ""))
            self.notes.setText(session.get("sessionMeta", {}).get("notes", ""))
            # TODO: Fill rest of fields…
            if "composite_ref" in session:
                self.preview_label.setPixmap(QPixmap(session["composite_ref"]))

    def clear_form(self):
        self.session_id.setText(get_next_session_id())
        self.instructor.clear()
        self.notes.clear()
        self.rounds.setValue(0)
        self.preview_label.clear()


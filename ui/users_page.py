from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QHBoxLayout, QFormLayout, QFrame, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView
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

        # ---- Top Half (Form + Image) ----
        top_layout = QHBoxLayout()
        top_layout.setSpacing(20)

        # Left column - Form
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

        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Save / Add Trainee")
        add_btn.clicked.connect(self.handle_add_or_update)

        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self.clear_form)

        delete_btn = QPushButton("Delete")
        delete_btn.clicked.connect(self.handle_delete)

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(clear_btn)
        btn_layout.addWidget(delete_btn)

        left_col.addLayout(form_layout)
        left_col.addLayout(btn_layout)

        # Right column - Image
        right_col = QVBoxLayout()
        img_label = QLabel()
        pixmap = QPixmap("asset/users_banner.webp")  # placeholder
        pixmap = pixmap.scaledToWidth(400, Qt.SmoothTransformation)
        img_label.setPixmap(pixmap)
        img_label.setAlignment(Qt.AlignCenter)
        right_col.addWidget(img_label)

        top_layout.addLayout(left_col, 1)
        top_layout.addLayout(right_col, 1)
        main_layout.addLayout(top_layout)

        # ---- Bottom Half (Filters + Table + Refresh) ----
        filter_layout = QHBoxLayout()

        self.filter_id = QLineEdit()
        self.filter_id.setPlaceholderText("Filter by ID")
        self.filter_id.textChanged.connect(self.apply_filters)

        self.filter_name = QLineEdit()
        self.filter_name.setPlaceholderText("Filter by Name")
        self.filter_name.textChanged.connect(self.apply_filters)

        self.filter_rank = QLineEdit()
        self.filter_rank.setPlaceholderText("Filter by Rank")
        self.filter_rank.textChanged.connect(self.apply_filters)

        self.filter_unit = QLineEdit()
        self.filter_unit.setPlaceholderText("Filter by Unit")
        self.filter_unit.textChanged.connect(self.apply_filters)

        filter_layout.addWidget(QLabel("Filters:"))
        filter_layout.addWidget(self.filter_id)
        filter_layout.addWidget(self.filter_name)
        filter_layout.addWidget(self.filter_rank)
        filter_layout.addWidget(self.filter_unit)

        main_layout.addLayout(filter_layout)

        # Table
        self.trainee_table = QTableWidget()
        self.trainee_table.setColumnCount(5)
        self.trainee_table.setHorizontalHeaderLabels(["ID", "Name", "Rank", "Unit", "Phone"])
        self.trainee_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.trainee_table.cellClicked.connect(self.load_row_to_form)

        main_layout.addWidget(QLabel("All Trainees in System:"))
        main_layout.addWidget(self.trainee_table)

        # Refresh button bottom right
        refresh_layout = QHBoxLayout()
        refresh_layout.addStretch(1)
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_trainee_table)
        refresh_layout.addWidget(refresh_btn)
        main_layout.addLayout(refresh_layout)

        # Footer
        self.footer = QLabel("Status: Ready")
        self.footer.setFrameStyle(QFrame.Panel | QFrame.Sunken)
        self.footer.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.footer)

        self.setLayout(main_layout)
        self.refresh_trainee_table()

    # --- FORM HANDLERS ---
    def handle_add_or_update(self):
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
            self.refresh_trainee_table()
        except ValueError as ve:
            QMessageBox.warning(self, "Validation Error", str(ve))
            self.footer.setText(f"Error: {str(ve)}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            self.footer.setText("Error: could not save trainee")

    def handle_delete(self):
        trainee_id = self.id_input.text().strip()
        if not trainee_id:
            QMessageBox.warning(self, "Delete Error", "Please select a trainee to delete")
            return

        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete trainee {trainee_id}?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.db["trainees"].delete_one({"trainee_id": trainee_id})
            self.footer.setText(f"Trainee deleted: {trainee_id}")
            self.clear_form()
            self.refresh_trainee_table()

    def clear_form(self):
        self.id_input.clear()
        self.name_input.clear()
        self.rank_input.clear()
        self.unit_input.clear()
        self.phone_input.clear()

    def load_row_to_form(self, row, col):
        self.id_input.setText(self.trainee_table.item(row, 0).text())
        self.name_input.setText(self.trainee_table.item(row, 1).text())
        self.rank_input.setText(self.trainee_table.item(row, 2).text())
        self.unit_input.setText(self.trainee_table.item(row, 3).text())
        self.phone_input.setText(self.trainee_table.item(row, 4).text())

    # --- TABLE HANDLERS ---
    def refresh_trainee_table(self):
        coll = self.db["trainees"]
        self.all_trainees = list(coll.find())
        self.apply_filters()

    def apply_filters(self):
        id_filter = self.filter_id.text().strip().lower()
        name_filter = self.filter_name.text().strip().lower()
        rank_filter = self.filter_rank.text().strip().lower()
        unit_filter = self.filter_unit.text().strip().lower()

        filtered = []
        for t in self.all_trainees:
            if id_filter and id_filter not in str(t.get("trainee_id", "")).lower():
                continue
            if name_filter and name_filter not in str(t.get("trainee_name", "")).lower():
                continue
            if rank_filter and rank_filter not in str(t.get("rank", "")).lower():
                continue
            if unit_filter and unit_filter not in str(t.get("unit", "")).lower():
                continue
            filtered.append(t)

        self.trainee_table.setRowCount(len(filtered))
        for row, t in enumerate(filtered):
            self.trainee_table.setItem(row, 0, QTableWidgetItem(str(t.get("trainee_id", ""))))
            self.trainee_table.setItem(row, 1, QTableWidgetItem(str(t.get("trainee_name", ""))))
            self.trainee_table.setItem(row, 2, QTableWidgetItem(str(t.get("rank", ""))))
            self.trainee_table.setItem(row, 3, QTableWidgetItem(str(t.get("unit", ""))))
            self.trainee_table.setItem(row, 4, QTableWidgetItem(str(t.get("phone", ""))))

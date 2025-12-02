import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QLabel, QVBoxLayout, QWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Firing Range Management System")
        self.setGeometry(200, 200, 600, 400)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout
        layout = QVBoxLayout()

        title = QLabel("🔫 Firing Range Management System")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)

        # Buttons
        btn_add_user = QPushButton("➕ Add Trainee/User")
        btn_add_user.clicked.connect(self.open_add_user_page)
        layout.addWidget(btn_add_user)

        btn_create_session = QPushButton("📋 Create Shooting Session")
        btn_create_session.clicked.connect(self.open_create_session_page)
        layout.addWidget(btn_create_session)

        btn_reports = QPushButton("📊 Reports & Archives")
        btn_reports.clicked.connect(self.open_reports_page)
        layout.addWidget(btn_reports)

        btn_exit = QPushButton("❌ Exit")
        btn_exit.clicked.connect(self.close)
        layout.addWidget(btn_exit)

        central_widget.setLayout(layout)

    # Placeholder methods
    def open_add_user_page(self):
        print("TODO: Navigate to Add User Page")

    def open_create_session_page(self):
        print("TODO: Navigate to Create Session Page")

    def open_reports_page(self):
        print("TODO: Navigate to Reports Page")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

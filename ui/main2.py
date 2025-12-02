import os
import sys, os
sys.path.insert(0, os.path.abspath("/home/devzone/MyCenter/projects/firing_range_app"))

# Get current working directory
cwd = os.getcwd()

print("Current Working Directory:", cwd)

import sys
from PyQt5.QtWidgets import QApplication, QStackedWidget
from ui.home_page import HomePage
from ui.users_page import UsersPage
from ui.sessions_page import SessionManager 

class MainWindow(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.pages = {}

        self.pages["home"] = HomePage(self.switch_page)
        self.addWidget(self.pages["home"])
        self.setWindowTitle("Firing Range Training System")
        self.resize(900, 600)
#       self.showMaximized()

    def switch_page(self, page_name):
        if page_name not in self.pages:
            if page_name == "users":
                self.pages["users"] = UsersPage(self.switch_page)
                self.addWidget(self.pages["users"])
            elif page_name == "sessions":
                self.pages["sessions"] = SessionManager(self.switch_page)
                self.addWidget(self.pages["sessions"])
        
        self.setCurrentWidget(self.pages.get(page_name, self.pages["home"]))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

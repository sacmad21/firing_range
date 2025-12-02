import os
import sys, os
sys.path.insert(0, os.path.abspath("/home/devzone/MyCenter/projects/firing_range_app"))

# Get current working directory
cwd = os.getcwd()

print("Current Working Directory:", cwd)

import sys
import os
from PyQt5.QtWidgets import QApplication, QStackedWidget

# Import Pages
from ui.home_page import HomePage
from ui.users_page import UsersPage
from ui.sessions_page import SessionManager
from ui.trainee_scoring_page import TraineeScoringPage  # future merged page
# from ui.hits_page import HitsPage  # planned
# from ui.reports_page import ReportsPage  # planned


class MainWindow(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.pages = {}

        # Register initial pages
        self.register_page("home", HomePage)
        self.setWindowTitle("Firing Range Training System")
        self.showMaximized()

    def register_page(self, page_name, page_class):
        """Register and create a new page if not already present."""
        if page_name not in self.pages:
            if page_name == "home":
                self.pages[page_name] = page_class(self.switch_page)
            else:
                # All other pages accept switch_page callback
                self.pages[page_name] = page_class(self.switch_page)

            self.addWidget(self.pages[page_name])



    def switch_page(self, page_name):
        """Switch between pages dynamically."""
        if page_name not in self.pages:
            if page_name == "users":
                self.register_page("users", UsersPage)
            elif page_name == "sessions":
                self.register_page("sessions", SessionManager)
            elif page_name == "trainee_scoring":
                self.register_page("trainee_scoring", TraineeScoringPage)
            # elif page_name == "hits":
            #     self.register_page("hits", HitsPage)
            # elif page_name == "reports":
            #     self.register_page("reports", ReportsPage)
            else:
                print(f"[WARN] Unknown page requested: {page_name}")
                return

        self.setCurrentWidget(self.pages[page_name])


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

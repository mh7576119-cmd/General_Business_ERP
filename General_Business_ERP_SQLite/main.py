import sys
from PySide6.QtWidgets import QApplication
from erp.database import Database
from erp.ui import LoginWindow, MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Nexus Business ERP")
    db = Database()
    login = LoginWindow(db)
    if login.exec():
        window = MainWindow(db, login.username)
        window.show()
        sys.exit(app.exec())
    db.close()

if __name__ == "__main__":
    main()

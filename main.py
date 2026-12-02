"""Start the Patient Record System - Hospital Edition.

Run it: right-click inside this file > Run 'main'
"""
import sys
import traceback

from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication, QDialog, QMessageBox

from database import Database, DatabaseError, StaffUserRepository
from gui import MainWindow
from gui.login_dialog import LoginDialog
from gui.splash import SplashScreen


def show_unexpected_error(error_type, error, error_traceback):
    """If a bug happens, show a message instead of closing the whole app.
    The full details are printed in PyCharm's Run window for the programmers."""
    traceback.print_exception(error_type, error, error_traceback)
    QMessageBox.critical(None, "Something went wrong",
                         f"{error_type.__name__}: {error}\n\n"
                         "The action was not completed. Your data is safe.\n"
                         "Details are in PyCharm's Run window.")


class Application:
    """Keeps the database connection and handles sign in / sign out."""

    def __init__(self):
        self.qt = QApplication(sys.argv)
        self.qt.setStyle("Fusion")
        self.qt.setFont(QFont(self.qt.font().family(), 11))   # bigger, easier to read
        self.qt.setQuitOnLastWindowClosed(False)              # we decide when to quit
        self.database = Database()
        self.window = None

    def run(self):
        splash = SplashScreen()                 # the professional opening screen
        splash.show()
        splash.show_step("Connecting to the database...")
        self.qt.processEvents()
        try:
            self.database.connect()
        except DatabaseError as error:
            splash.close()
            QMessageBox.critical(None, "Database connection failed",
                                 f"{error}\n\nCheck that PostgreSQL is running and that "
                                 "the password in the .env file is correct.")
            return 1
        splash.show_step("Ready")
        QTimer.singleShot(1200, lambda: (splash.close(), self.sign_in()))
        return self.qt.exec()

    def sign_in(self):
        login = LoginDialog(StaffUserRepository(self.database))
        if login.exec() != QDialog.DialogCode.Accepted:
            self.database.close()
            self.qt.quit()
            return
        user = login.user
        self.database.set_app_user(user.username)     # the audit log records WHO made each change
        self.window = MainWindow(self.database, user)
        self.window.logged_out.connect(self.signed_out)
        self.window.showMaximized()

    def signed_out(self):
        self.database.set_app_user("")
        QTimer.singleShot(0, self.sign_in)


def main():
    sys.excepthook = show_unexpected_error  # never crash in front of the user
    application = Application()
    code = application.run()
    return code


if __name__ == "__main__":
    sys.exit(main())
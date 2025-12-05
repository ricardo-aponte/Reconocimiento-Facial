# app.py
import sys
from PyQt5.QtWidgets import QApplication
from gui.login import LoginWindow
from gui.main_window import MainWindow
from Core.database import init_db

if __name__ == '__main__':
    init_db()

    app = QApplication(sys.argv)

    login_win = LoginWindow()
    main_win = MainWindow()

    login_win.login_successful.connect(main_win.show)

    login_win.show()

    sys.exit(app.exec_())
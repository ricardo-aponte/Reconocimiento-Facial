
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QLabel, QMessageBox
from PyQt5.QtCore import pyqtSignal


class LoginWindow(QWidget):
    login_successful = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle('Login - Sistema Gimnasio')
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        self.user_label = QLabel('Usuario:')
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText('Usuario')

        self.pass_label = QLabel('Contraseña:')
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText('Contraseña')
        self.pass_input.setEchoMode(QLineEdit.Password)

        self.login_button = QPushButton('Ingresar')
        self.login_button.clicked.connect(self.check_login)

        layout.addWidget(self.user_label)
        layout.addWidget(self.user_input)
        layout.addWidget(self.pass_label)
        layout.addWidget(self.pass_input)
        layout.addWidget(self.login_button)

        self.setLayout(layout)
        self.resize(300, 150)

    def check_login(self):
        username = self.user_input.text()
        password = self.pass_input.text()

        if username == 'admin' and password == 'admin':
            self.login_successful.emit()
            self.close()
        else:
            QMessageBox.warning(self, 'Error', 'Usuario o contraseña incorrectos.')
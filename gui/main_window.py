
from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QPushButton, QLabel
from .register_window import RegisterWindow
from .members_list import MembersListWindow
from .camera_window import CameraWindow


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Panel Principal - Gimnasio')

        # Instancias de las otras ventanas (es mejor crearlas una sola vez)
        self.register_win = None
        self.members_list_win = None
        self.camera_win = None

        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        layout = QVBoxLayout()

        self.welcome_label = QLabel('Bienvenido al Sistema de Gestión del Gimnasio')
        self.welcome_label.setStyleSheet("font-size: 16px; font-weight: bold;")

        self.register_button = QPushButton('Registrar Nuevo Miembro')
        self.register_button.clicked.connect(self.open_register_window)

        self.list_button = QPushButton('Ver Lista de Miembros')
        self.list_button.clicked.connect(self.open_members_list)

        self.camera_button = QPushButton('Iniciar Cámara (Asistencia)')
        self.camera_button.clicked.connect(self.open_camera_window)

        layout.addWidget(self.welcome_label)
        layout.addWidget(self.register_button)
        layout.addWidget(self.list_button)
        layout.addWidget(self.camera_button)

        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)
        self.resize(400, 300)

    def open_register_window(self):
        # Abrir la ventana de registro
        if self.register_win is None or not self.register_win.isVisible():
            self.register_win = RegisterWindow()
        self.register_win.show()

    def open_members_list(self):
        # Abrir la lista de miembros
        if self.members_list_win is None or not self.members_list_win.isVisible():
            self.members_list_win = MembersListWindow()
        self.members_list_win.show()

    def open_camera_window(self):
        # Abrir la cámara para reconocimiento/asistencia
        if self.camera_win is None or not self.camera_win.isVisible():
            self.camera_win = CameraWindow()
        self.camera_win.show()
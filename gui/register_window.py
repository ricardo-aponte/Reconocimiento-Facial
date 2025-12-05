# gui/register_window.py
import cv2
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QPushButton, QLabel, QMessageBox, QDialog, QDateEdit)
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import QTimer, Qt, QDate

from Core.database import add_member
from Core.face_recognizer import get_face_encoding_from_image, save_encoding


class RegisterWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Registrar Nuevo Miembro')
        self.setModal(True)

        self.timer = QTimer(self)
        self.cap = cv2.VideoCapture(0)
        self.captured_frame = None

        self.setup_ui()

        self.timer.timeout.connect(self.update_frame)
        self.capture_button.clicked.connect(self.capture_face)
        self.save_button.clicked.connect(self.save_member)

        self.timer.start(30)

    def setup_ui(self):
        layout = QVBoxLayout()

        self.camera_label = QLabel('Alinee el rostro y presione Capturar')
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setStyleSheet("border: 1px solid black; min-height: 480px; background-color: #333;")
        layout.addWidget(self.camera_label)

        self.capture_button = QPushButton('Capturar Rostro')
        layout.addWidget(self.capture_button)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText('Nombre completo')
        layout.addWidget(self.name_input)

        date_layout = QHBoxLayout()

        self.entrada_label = QLabel('Fecha Entrada:')
        self.fecha_entrada_input = QDateEdit()
        self.fecha_entrada_input.setCalendarPopup(True)
        self.fecha_entrada_input.setDate(QDate.currentDate())
        self.fecha_entrada_input.setDisplayFormat("yyyy-MM-dd")
        date_layout.addWidget(self.entrada_label)
        date_layout.addWidget(self.fecha_entrada_input)

        self.venc_label = QLabel('Fecha Vencimiento:')
        self.fecha_vencimiento_input = QDateEdit()
        self.fecha_vencimiento_input.setCalendarPopup(True)
        self.fecha_vencimiento_input.setDate(QDate.currentDate().addDays(30))
        self.fecha_vencimiento_input.setDisplayFormat("yyyy-MM-dd")
        date_layout.addWidget(self.venc_label)
        date_layout.addWidget(self.fecha_vencimiento_input)

        layout.addLayout(date_layout)

        self.save_button = QPushButton('Guardar Miembro')
        self.save_button.setEnabled(False)
        layout.addWidget(self.save_button)

        self.setLayout(layout)
        self.setFixedSize(640, 700)

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            self.current_frame = frame
            rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_image.shape
            bytes_per_line = ch * w
            qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qt_image)
            self.camera_label.setPixmap(pixmap.scaled(640, 480, Qt.KeepAspectRatio))

    def capture_face(self):
        self.timer.stop()
        self.captured_frame = self.current_frame
        self.save_button.setEnabled(True)
        self.capture_button.setText('Volver a Capturar')
        self.capture_button.clicked.disconnect()
        self.capture_button.clicked.connect(self.resume_camera)
        QMessageBox.information(self, "Captura exitosa", "Rostro capturado. Rellene los datos y guarde.")

    def resume_camera(self):
        self.timer.start(30)
        self.captured_frame = None
        self.save_button.setEnabled(False)
        self.capture_button.setText('Capturar Rostro')
        self.capture_button.clicked.disconnect()
        self.capture_button.clicked.connect(self.capture_face)

    def save_member(self):
        """Guarda la información y el encoding facial."""
        nombre = self.name_input.text()
        fecha_entrada = self.fecha_entrada_input.date().toString("yyyy-MM-dd")
        fecha_vencimiento = self.fecha_vencimiento_input.date().toString("yyyy-MM-dd")

        if not nombre:
            QMessageBox.warning(self, "Datos incompletos", "Por favor, rellene el nombre.")
            return

        if self.captured_frame is None:
            QMessageBox.warning(self, "Sin captura", "Por favor, capture un rostro primero.")
            return

        print("Procesando encoding...")
        encoding = get_face_encoding_from_image(self.captured_frame)

        if encoding is None:
            QMessageBox.critical(self, "Error de Detección",
                                 "No se pudo detectar un rostro. Intente capturar de nuevo.")
            self.resume_camera()
            return

        miembro_id = add_member(nombre, fecha_entrada, fecha_vencimiento)

        if miembro_id is None:
            QMessageBox.critical(self, "Error de Base de Datos", "No se pudo guardar el miembro.")
            return

        save_encoding(miembro_id, encoding)

        QMessageBox.information(self, "Éxito", f"Miembro '{nombre}' registrado exitosamente.")
        self.close()

    def closeEvent(self, event):
        print("Cerrando ventana de registro y liberando cámara...")
        self.timer.stop()
        self.cap.release()
        super().closeEvent(event)
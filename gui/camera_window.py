
import cv2
from datetime import datetime
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QMessageBox
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import QTimer, Qt

from Core.face_recognizer import load_known_encodings, recognize_faces
from Core.database import get_all_members


class CameraWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Cámara de Reconocimiento y Asistencia')

        self.timer = QTimer(self)
        self.cap = cv2.VideoCapture(0)

        self.known_data = None
        self.member_info_map = {}
        self.load_data_on_start()

        self.camera_label = QLabel('Iniciando cámara...')
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setStyleSheet("border: 1px solid black; min-height: 480px; background-color: #333;")

        layout = QVBoxLayout()
        layout.addWidget(self.camera_label)
        self.setLayout(layout)
        self.resize(800, 600)

        if self.known_data:
            self.timer.timeout.connect(self.update_frame)
            self.timer.start(30)
        else:
            self.camera_label.setText("Error al cargar datos. ¿No hay miembros registrados?")

    def load_data_on_start(self):
        """Carga los encodings y crea el mapa de ID a Info (nombre y vencimiento)."""
        print("Cargando encodings conocidos...")
        self.known_data = load_known_encodings()

        if not self.known_data["ids"]:
            QMessageBox.warning(self, "Sin datos", "No hay rostros registrados. Registre miembros primero.")
            self.known_data = None
            return

        print("Cargando información de miembros (nombre y vencimiento)...")
        try:
            miembros = get_all_members()
            self.member_info_map = {
                miembro['id']: {
                    'nombre': miembro['nombre'],
                    'vencimiento': miembro['fecha_vencimiento']
                }
                for miembro in miembros
            }
            print("Datos cargados exitosamente.")
        except Exception as e:
            print(f"Error cargando mapa de info de miembros: {e}")
            self.known_data = None

    def update_frame(self):
        """Actualiza el frame, procesa rostros y dibuja."""
        ret, frame = self.cap.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)

        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)

        found_ids, face_locations = recognize_faces(small_frame, self.known_data)

        today_str = datetime.now().strftime("%Y-%m-%d")

        for (top, right, bottom, left), face_id in zip(face_locations, found_ids):
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4

            name = "Desconocido"
            status = ""
            box_color = (0, 0, 255)

            member_info = self.member_info_map.get(face_id)

            if member_info:
                name = member_info['nombre']
                fecha_venc_str = member_info['vencimiento']

                if fecha_venc_str < today_str:
                    status = "VENCIDO"
                    box_color = (0, 0, 255)
                else:
                    status = "ACTIVO"
                    box_color = (0, 255, 0)

            border_thickness = 2

            cv2.rectangle(frame, (left, top), (right, bottom), box_color, border_thickness)

            text_height = 20
            status_height = 20
            padding = 5

            text_box_top = top - text_height - status_height - (padding * 2) - border_thickness
            if text_box_top < 0:
                text_box_top = top + border_thickness

            text_box_bottom = top - border_thickness
            if text_box_top == (top + border_thickness):
                text_box_bottom = top + text_height + status_height + (padding * 2) + border_thickness

            cv2.rectangle(frame, (left, text_box_top), (right, text_box_bottom), box_color, cv2.FILLED)

            if text_box_top < top:
                name_y = text_box_top + text_height + padding
                status_y = name_y + status_height + padding
            else:
                name_y = text_box_top + text_height + padding
                status_y = name_y + status_height + padding

            cv2.putText(frame, name, (left + padding, name_y), cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 1)
            cv2.putText(frame, status, (left + padding, status_y), cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 1)

        rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_image)
        self.camera_label.setPixmap(
            pixmap.scaled(self.camera_label.width(), self.camera_label.height(), Qt.KeepAspectRatio))

    def closeEvent(self, event):
        print("Cerrando ventana de cámara y liberando...")
        self.timer.stop()
        self.cap.release()
        super().closeEvent(event)
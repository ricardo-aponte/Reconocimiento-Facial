
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
                             QPushButton, QHeaderView)
from Core.database import get_all_members


class MembersListWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Lista de Miembros Registrados')
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout()

        self.reload_button = QPushButton('Recargar Lista')
        self.reload_button.clicked.connect(self.load_data)
        layout.addWidget(self.reload_button)

        self.table = QTableWidget()
        # --- CABECERAS MODIFICADAS ---
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(['ID', 'Nombre', 'Fecha Entrada', 'Fecha Vencimiento'])

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.Stretch)  # Nombre
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Fecha Entrada
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Fecha Vencimiento

        self.table.setEditTriggers(QTableWidget.NoEditTriggers)

        layout.addWidget(self.table)
        self.setLayout(layout)
        self.resize(700, 500)

    def load_data(self):
        """Carga/Recarga los datos desde la base de datos a la tabla."""
        try:
            miembros = get_all_members()

            if not miembros:
                self.table.setRowCount(0)
                return

            self.table.setRowCount(len(miembros))

            for row_idx, miembro in enumerate(miembros):
                # --- DATOS MODIFICADOS ---
                self.table.setItem(row_idx, 0, QTableWidgetItem(str(miembro['id'])))
                self.table.setItem(row_idx, 1, QTableWidgetItem(miembro['nombre']))
                self.table.setItem(row_idx, 2, QTableWidgetItem(miembro['fecha_entrada']))
                self.table.setItem(row_idx, 3, QTableWidgetItem(miembro['fecha_vencimiento']))

        except Exception as e:
            print(f"Error al cargar miembros: {e}")

    def showEvent(self, event):
        self.load_data()
        super().showEvent(event)
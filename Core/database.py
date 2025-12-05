# Core/database.py
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "gimnasio.db")


def get_db_connection():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS miembros
                       (
                           id INTEGER PRIMARY KEY AUTOINCREMENT,
                           nombre TEXT NOT NULL,
                           fecha_entrada TEXT NOT NULL,
                           fecha_vencimiento TEXT NOT NULL
                       );
                       """)

        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS encodings
                       (
                           id INTEGER PRIMARY KEY AUTOINCREMENT,
                           miembro_id INTEGER NOT NULL,
                           encoding BLOB NOT NULL,
                           FOREIGN KEY (miembro_id) REFERENCES miembros (id)
                       );
                       """)

        conn.commit()
        print(f"Base de datos inicializada en: {DB_PATH}")

    except sqlite3.Error as e:
        print(f"Error al inicializar la base de datos: {e}")
    finally:
        if conn:
            conn.close()


def add_member(nombre, fecha_entrada, fecha_vencimiento):
    """Añade un nuevo miembro a la base de datos."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO miembros (nombre, fecha_entrada, fecha_vencimiento) VALUES (?, ?, ?)",
                       (nombre, fecha_entrada, fecha_vencimiento))
        miembro_id = cursor.lastrowid
        conn.commit()
        return miembro_id
    except sqlite3.Error as e:
        print(f"Error al añadir miembro: {e}")
        return None
    finally:
        if conn:
            conn.close()


def get_all_members():
    """Obtiene todos los miembros de la base de datos."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre, fecha_entrada, fecha_vencimiento FROM miembros")
        miembros = cursor.fetchall()
        return miembros
    except sqlite3.Error as e:
        print(f"Error al obtener miembros: {e}")
        return []
    finally:
        if conn:
            conn.close()

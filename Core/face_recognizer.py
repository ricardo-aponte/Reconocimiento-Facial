
import face_recognition
import cv2
import numpy as np
import os
import pickle

ENCODINGS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "encodings")
ENCODINGS_FILE = os.path.join(ENCODINGS_DIR, "encodings.pkl")

if not os.path.exists(ENCODINGS_DIR):
    os.makedirs(ENCODINGS_DIR)


def load_known_encodings():
    """Carga los encodings guardados desde el archivo."""
    known_encodings = {"ids": [], "encodings": []}
    if os.path.exists(ENCODINGS_FILE):
        with open(ENCODINGS_FILE, 'rb') as f:
            known_encodings = pickle.load(f)
    return known_encodings


def save_encoding(miembro_id, encoding):
    """Guarda un nuevo encoding en el archivo."""
    data = load_known_encodings()
    data["ids"].append(miembro_id)
    data["encodings"].append(encoding)

    with open(ENCODINGS_FILE, 'wb') as f:
        pickle.dump(data, f)
    print(f"Encoding guardado para miembro_id: {miembro_id}")


def get_face_encoding_from_image(image_path):
    """Devuelve el encoding de un rostro en una imagen o frame."""
    if isinstance(image_path, str):
        image = face_recognition.load_image_file(image_path)
    else:
        image = cv2.cvtColor(image_path, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(image)

    if not face_locations:
        print("No se encontraron rostros")
        return None

    encoding = face_recognition.face_encodings(image, [face_locations[0]])[0]
    return encoding


def recognize_faces(frame, known_encodings):
    """Detecta rostros en un frame y compara con encodings conocidos."""
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_frame)
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

    found_ids = []

    for face_encoding in face_encodings:
        matches = face_recognition.compare_faces(known_encodings["encodings"], face_encoding, tolerance=0.5)
        face_distances = face_recognition.face_distance(known_encodings["encodings"], face_encoding)

        if True in matches:
            best_match_index = np.argmin(face_distances)
            if matches[best_match_index]:
                found_id = known_encodings["ids"][best_match_index]
                found_ids.append(found_id)

    return found_ids, face_locations
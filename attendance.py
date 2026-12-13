
import cv2
import os
import numpy as np
import database

FACE_DIR = "faces"

os.makedirs(FACE_DIR, exist_ok=True)


def capture_faces(student_id):
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        return False, "Camera could not be opened!"

    face_detector = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    student_folder = os.path.join(FACE_DIR, student_id)
    os.makedirs(student_folder, exist_ok=True)

    count = 0
    max_images = 30

    while count < max_images:
        ret, frame = camera.read()

        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_detector.detectMultiScale(
            gray, 1.3, 5
        )

        for (x, y, w, h) in faces:
            face = gray[y:y+h, x:x+w]
            face = cv2.resize(face, (200, 200))

            count += 1

            image_path = os.path.join(
                student_folder,
                f"{count}.jpg"
            )

            cv2.imwrite(image_path, face)

            cv2.rectangle(
                frame, (x, y), (x+w, y+h),
                (0, 255, 0), 2
            )

            cv2.putText(
                frame, f"Captured: {count}/{max_images}",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (0, 255, 0), 2
            )

            break

        cv2.imshow("AttendIQ - Face Capture", frame)

        if cv2.waitKey(100) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()

    if count > 0:
        return True, f"{count} face images captured!"

    return False, "No face detected. Try again."


def train_model():
    if not hasattr(cv2, "face"):
        return False, "OpenCV contrib face module unavailable!"

    recognizer = cv2.face.LBPHFaceRecognizer_create()

    faces_data = []
    labels = []
    label_map = {}

    students = database.get_students()

    for student in students:
        student_id = student[1]
        folder = os.path.join(FACE_DIR, student_id)

        if not os.path.isdir(folder):
            continue

        label = len(label_map)
        label_map[label] = student_id

        for filename in os.listdir(folder):
            if not filename.lower().endswith(".jpg"):
                continue

            image_path = os.path.join(folder, filename)
            image = cv2.imread(
                image_path, cv2.IMREAD_GRAYSCALE
            )

            if image is not None:
                image = cv2.resize(image, (200, 200))
                faces_data.append(image)
                labels.append(label)

    if not faces_data:
        return False, "No face dataset found!"

    recognizer.train(
        faces_data, np.array(labels, dtype=np.int32)
    )

    os.makedirs("model", exist_ok=True)
    recognizer.save("model/attendiq_model.yml")
    np.save("model/label_map.npy", label_map)

    return True, f"Model trained with {len(faces_data)} images!"


from datetime import datetime


def mark_attendance(student_id):
    conn = database.get_connection()
    cursor = conn.cursor()

    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    try:
        cursor.execute("""
            INSERT INTO attendance
            (student_id, date, time, status)
            VALUES (?, ?, ?, 'Present')
        """, (student_id, date, time))

        conn.commit()
        return True, "Attendance marked successfully!"

    except Exception as e:
        if "UNIQUE constraint failed" in str(e):
            return False, "Attendance already marked today!"
        return False, str(e)

    finally:
        conn.close()


def get_student_name(student_id):
    conn = database.get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name FROM students WHERE student_id = ?",
        (student_id,)
    )

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else "Unknown"


def live_recognition():
    model_path = "model/attendiq_model.yml"
    map_path = "model/label_map.npy"

    if not os.path.exists(model_path) or not os.path.exists(map_path):
        return "Model files not found. Train the model first."

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(model_path)

    label_map = np.load(
        map_path, allow_pickle=True
    ).item()

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        return "Could not open webcam."

    detector = cv2.CascadeClassifier(
        cv2.data.haarcascades +
        "haarcascade_frontalface_default.xml"
    )

    last_seen = {}
    message = "Scanning..."

    try:
        while True:
            ret, frame = camera.read()

            if not ret:
                message = "Camera frame unavailable."
                break

            gray = cv2.cvtColor(
                frame, cv2.COLOR_BGR2GRAY
            )

            faces = detector.detectMultiScale(
                gray, 1.3, 5
            )

            for (x, y, w, h) in faces:
                face = gray[y:y+h, x:x+w]
                face = cv2.resize(face, (200, 200))

                label, confidence = recognizer.predict(face)

                # Lower LBPH confidence is a better match.
                if confidence < 60 and label in label_map:
                    student_id = label_map[label]
                    name = get_student_name(student_id)

                    now = datetime.now()

                    if (
                        student_id not in last_seen
                        or (now - last_seen[student_id]).total_seconds() > 5
                    ):
                        success, result = mark_attendance(student_id)
                        last_seen[student_id] = now
                        message = f"{name}: {result}"

                    display = f"{name} - {confidence:.1f}"
                    color = (0, 255, 0)

                else:
                    display = "Unknown Face"
                    color = (0, 0, 255)

                cv2.rectangle(
                    frame, (x, y), (x+w, y+h),
                    color, 2
                )

                cv2.putText(
                    frame, display, (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65, color, 2
                )

            cv2.imshow(
                "AttendIQ - Live Recognition", frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()

    return message

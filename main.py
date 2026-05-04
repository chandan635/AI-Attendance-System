# main.py

import cv2
import os
import numpy as np
from datetime import datetime

detected_name = "None"

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# =========================
# CAPTURE + TRAIN (ONLY ONCE)
# =========================
def capture_face(name):
    cap = cv2.VideoCapture(0)

    if not os.path.exists("TrainingImages"):
        os.makedirs("TrainingImages")

    count = 0
    name = name.upper()

    while count < 10:
        success, img = cap.read()
        if not success:
            break

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            face = gray[y:y+h, x:x+w]
            cv2.imwrite(f"TrainingImages/{name}_{count}.jpg", face)
            count += 1

        cv2.imshow("Capturing Face", img)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    train_model()   # ✅ TRAIN ONCE AFTER CAPTURE


# =========================
# TRAIN MODEL
# =========================
def train_model():
    path = "TrainingImages"

    faces = []
    ids = []
    labels = {}
    current_id = 0

    for file in os.listdir(path):
        img_path = os.path.join(path, file)
        gray = cv2.imread(img_path, 0)

        name = file.split("_")[0]

        if name not in labels:
            labels[name] = current_id
            current_id += 1

        id_ = labels[name]

        faces.append(gray)
        ids.append(id_)

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(faces, np.array(ids))

    os.makedirs("model", exist_ok=True)
    recognizer.save("model/trainer.yml")

    np.save("model/labels.npy", labels)

    print("✅ Model Trained")


# =========================
# LOAD MODEL
# =========================
def load_model():
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read("model/trainer.yml")

    labels = np.load("model/labels.npy", allow_pickle=True).item()
    reverse = {v: k for k, v in labels.items()}

    return recognizer, reverse


# =========================
# MARK ATTENDANCE
# =========================
def mark_attendance(name, subject):
    os.makedirs("Attendance", exist_ok=True)
    file = "Attendance/Attendance.csv"

    if not os.path.exists(file):
        with open(file, "w") as f:
            f.write("Name,Subject,Time,Date,Status\n")

    with open(file, "r+") as f:
        lines = f.readlines()
        names = [line.split(",")[0] for line in lines]

        if name not in names:
            now = datetime.now()
            f.write(f"\n{name},{subject},{now.strftime('%H:%M:%S')},{now.strftime('%d-%m-%Y')},Present")


# =========================
# START ATTENDANCE
# =========================
def start_camera(subject):
    global detected_name

    if not os.path.exists("model/trainer.yml"):
        print("❌ Train model first")
        return

    recognizer, labels = load_model()

    cap = cv2.VideoCapture(0)
    marked = []

    while True:
        success, img = cap.read()
        if not success:
            break

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.2, 5)

        for (x, y, w, h) in faces:
            face = gray[y:y+h, x:x+w]

            id_, conf = recognizer.predict(face)

            if conf < 70:
                name = labels[id_]
                detected_name = name

                if name not in marked:
                    mark_attendance(name, subject)
                    marked.append(name)
            else:
                detected_name = "UNKNOWN"

        cv2.imshow("Attendance - Press Q to Exit", img)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
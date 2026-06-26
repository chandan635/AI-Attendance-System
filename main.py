# ==========================================
# AI ATTENDANCE SYSTEM
# COMPLETE FINAL main.py
# ==========================================

import cv2
import os
import csv
import time
import smtplib
import numpy as np

from email.mime.text import MIMEText
from datetime import datetime

# ==========================================
# GLOBAL VARIABLES
# ==========================================

detected_name = "Waiting..."
status = "Camera Ready"

# ==========================================
# CREATE FOLDERS
# ==========================================

os.makedirs("TrainingImages", exist_ok=True)
os.makedirs("Attendance", exist_ok=True)
os.makedirs("Trainer", exist_ok=True)

# ==========================================
# FACE DETECTOR
# ==========================================

face_detector = cv2.CascadeClassifier(

    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"

)

# ==========================================
# FACE RECOGNIZER
# ==========================================

recognizer = cv2.face.LBPHFaceRecognizer_create()

# ==========================================
# EMAIL FUNCTION
# ==========================================

def send_email(student, subject, time_now):

    try:

        sender_email = "chanduchandan86354@gmail.com"

        app_password = "pjne fpic bcxy etlr"

        receiver_email = "chanduchandan86354@gmail.com"

        body = f"""

Attendance Marked Successfully

Student : {student}

Subject : {subject}

Time : {time_now}

"""

        msg = MIMEText(body)

        msg['Subject'] = "AI Attendance System"
        msg['From'] = sender_email
        msg['To'] = receiver_email

        server = smtplib.SMTP(

            "smtp.gmail.com",
            587

        )

        server.starttls()

        server.login(

            sender_email,
            app_password

        )

        server.sendmail(

            sender_email,
            receiver_email,
            msg.as_string()

        )

        server.quit()

        print("✅ Email Sent")

    except Exception as e:

        print("❌ Email Error:", e)

# ==========================================
# CAPTURE FACE
# ==========================================

def capture_face(name):

    cam = cv2.VideoCapture(

        0,
        cv2.CAP_DSHOW

    )

    if not cam.isOpened():

        print("❌ Camera Not Working")

        return

    sample_count = 0

    face_id = int(time.time())

    print("📸 Capturing Face...")

    while True:

        ret, frame = cam.read()

        if not ret:

            continue

        gray = cv2.cvtColor(

            frame,
            cv2.COLOR_BGR2GRAY

        )

        faces = face_detector.detectMultiScale(

            gray,
            1.3,
            5

        )

        for (x, y, w, h) in faces:

            sample_count += 1

            face = gray[y:y+h, x:x+w]

            file_name = f"TrainingImages/{name}_{face_id}_{sample_count}.jpg"

            cv2.imwrite(

                file_name,
                face

            )

            cv2.rectangle(

                frame,
                (x, y),
                (x+w, y+h),
                (0,255,0),
                2

            )

            cv2.putText(

                frame,
                f"Samples: {sample_count}",
                (x, y-10),

                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,

                (0,255,0),
                2

            )

        cv2.imshow(

            "Face Capture",
            frame

        )

        if cv2.waitKey(1) == 13 or sample_count >= 50:

            break

    cam.release()

    cv2.destroyAllWindows()

    train_model()

# ==========================================
# TRAIN MODEL
# ==========================================

def train_model():

    faces = []
    ids = []

    image_paths = [

        os.path.join(
            "TrainingImages",
            f
        )

        for f in os.listdir("TrainingImages")
    ]

    for image_path in image_paths:

        gray_img = cv2.imread(

            image_path,
            cv2.IMREAD_GRAYSCALE

        )

        if gray_img is None:

            continue

        try:

            file_name = os.path.split(image_path)[-1]

            parts = file_name.split("_")

            # Example:
            # Chandan_1747661000_1.jpg

            face_id = int(parts[1])

            faces.append(gray_img)

            ids.append(face_id)

        except Exception as e:

            print("Image Skip:", file_name)

            continue

    if len(faces) == 0:

        print("❌ No Faces Found")

        return

    recognizer.train(

        faces,
        np.array(ids)

    )

    recognizer.save(

        "Trainer/trainer.yml"

    )

    print("✅ Model Trained Successfully")
# ==========================================
# GET NAME FROM ID
# ==========================================

def get_name_by_id(face_id):

    try:

        for file in os.listdir("TrainingImages"):

            parts = file.split("_")

            if len(parts) >= 3:

                name = parts[0]

                stored_id = int(parts[1])

                if stored_id == face_id:

                    return name

    except Exception as e:

        print("Name Error:", e)

    return "Unknown"
# ==========================================
# ATTENDANCE CAMERA
# ==========================================

def start_camera(subject):

    global detected_name
    global status

    if not os.path.exists(

        "Trainer/trainer.yml"

    ):

        print("❌ Train Model First")

        return

    recognizer.read(

        "Trainer/trainer.yml"

    )

    cam = cv2.VideoCapture(

        0,
        cv2.CAP_DSHOW

    )

    if not cam.isOpened():

        print("❌ Cannot Access Camera")

        return

    print("✅ Attendance Camera Started")

    marked_students = set()

    while True:

        ret, frame = cam.read()

        if not ret:

            continue

        gray = cv2.cvtColor(

            frame,
            cv2.COLOR_BGR2GRAY

        )

        faces = face_detector.detectMultiScale(

            gray,
            1.2,
            5

        )

        for (x, y, w, h) in faces:

            face = gray[y:y+h, x:x+w]

            face_id, confidence = recognizer.predict(face)

            if confidence < 60:

                name = get_name_by_id(face_id)

                detected_name = name

                # ==================================
                # ALREADY MARKED CHECK
                # ==================================

                if name in marked_students:

                    status = "Already Marked"

                    color = (0,255,255)

                else:

                    now = datetime.now()

                    time_now = now.strftime("%H:%M:%S")

                    date_now = now.strftime("%d-%m-%Y")

                    file_path = "Attendance/Attendance.csv"

                    file_exists = os.path.isfile(file_path)

                    with open(

                        file_path,
                        "a",
                        newline=''

                    ) as f:

                        writer = csv.writer(f)

                        if not file_exists:

                            writer.writerow([

                                "Name",
                                "Subject",
                                "Time",
                                "Date"

                            ])

                        writer.writerow([

                            name,
                            subject,
                            time_now,
                            date_now

                        ])

                    marked_students.add(name)

                    status = "Attendance Marked"

                    color = (0,255,0)

                    print("✅ Attendance Marked")

                    # SEND EMAIL

                    send_email(

                        name,
                        subject,
                        time_now

                    )

                # RECTANGLE

                cv2.rectangle(

                    frame,
                    (x,y),
                    (x+w,y+h),
                    color,
                    2

                )

                cv2.putText(

                    frame,
                    f"{name}",

                    (x,y-10),

                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,

                    color,
                    2

                )

            else:

                detected_name = "Unknown"

                status = "Face Not Recognized"

                cv2.rectangle(

                    frame,
                    (x,y),
                    (x+w,y+h),
                    (0,0,255),
                    2

                )

                cv2.putText(

                    frame,
                    "Unknown",

                    (x,y-10),

                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,

                    (0,0,255),
                    2

                )

        cv2.imshow(

            "AI Attendance System",
            frame

        )

        key = cv2.waitKey(1)

        if key == 13:

            break

    cam.release()

    cv2.destroyAllWindows()
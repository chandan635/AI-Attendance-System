import face_recognition
import os
import cv2


def load_known_faces():
    path = "TrainingImages"

    images = []
    class_names = []

    my_list = os.listdir(path)

    for file in my_list:
        img = cv2.imread(f"{path}/{file}")
        images.append(img)
        class_names.append(os.path.splitext(file)[0])

    known_face_encodings = []

    for img in images:
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encode = face_recognition.face_encodings(rgb_img)[0]
        known_face_encodings.append(encode)

    return known_face_encodings, class_names
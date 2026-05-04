from datetime import datetime
import os


def mark_attendance(name):
    folder = "Attendance"
    file_path = f"{folder}/Attendance.csv"

    if not os.path.exists(folder):
        os.makedirs(folder)

    if not os.path.exists(file_path):
        with open(file_path, "w") as f:
            f.write("Name,Time,Date\n")

    with open(file_path, "r+") as f:
        data = f.readlines()
        name_list = []

        for line in data:
            entry = line.split(",")
            name_list.append(entry[0])

        if name not in name_list:
            now = datetime.now()
            time_string = now.strftime("%H:%M:%S")
            date_string = now.strftime("%d-%m-%Y")

            f.writelines(
                f"\n{name},{time_string},{date_string}"
            )

            print(f"Attendance Marked: {name}")
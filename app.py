# app.py

from flask import Flask, render_template, request, redirect, session, Response, jsonify
import threading
import cv2
import os
import csv

from main import capture_face, start_camera, detected_name

app = Flask(__name__)
app.secret_key = "1234"

camera = cv2.VideoCapture(0)

# =========================
# VIDEO STREAM
# =========================
def gen_frames():
    while True:
        success, frame = camera.read()
        if not success:
            break

        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


@app.route('/video')
def video():
    return Response(gen_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


# =========================
# LIVE NAME API
# =========================
@app.route('/get_name')
def get_name():
    return jsonify({"name": detected_name})


# =========================
# LOGIN
# =========================
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        if request.form['username'] == "admin" and request.form['password'] == "1234":
            session['user'] = "admin"
            return redirect('/')
        else:
            return "Invalid Login"

    return render_template("login.html")


# =========================
# LOGOUT
# =========================
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# =========================
# DASHBOARD
# =========================
@app.route('/')
def home():
    if 'user' not in session:
        return redirect('/login')

    return render_template("dashboard.html")


# =========================
# REGISTER
# =========================
@app.route('/register', methods=['GET','POST'])
def register():
    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':
        name = request.form['name']
        threading.Thread(target=capture_face, args=(name,)).start()
        return "Capturing face... <a href='/'>Back</a>"

    return render_template("register.html")


# =========================
# ATTENDANCE PAGE
# =========================
@app.route('/attendance_page')
def attendance_page():
    if 'user' not in session:
        return redirect('/login')

    return render_template("attendance.html")


# =========================
# START ATTENDANCE (SUBJECT)
# =========================
@app.route('/start_attendance', methods=['POST'])
def start_attendance():
    subject = request.form['subject']

    threading.Thread(target=start_camera, args=(subject,)).start()

    return redirect('/attendance_page')


# =========================
# REPORT PAGE (FIXED ERROR)
# =========================
@app.route('/report')
def report():
    if 'user' not in session:
        return redirect('/login')

    data = []

    if os.path.exists("Attendance/Attendance.csv"):
        with open("Attendance/Attendance.csv") as f:
            data = list(csv.reader(f))

    return render_template("report.html", data=data)


# =========================
# CHART PAGE
# =========================
@app.route('/chart')
def chart():
    import matplotlib
    matplotlib.use('Agg')   # ✅ FIX THREAD ISSUE

    import matplotlib.pyplot as plt
    import os

    file = "Attendance/Attendance.csv"

    if not os.path.exists(file):
        return render_template("chart.html", chart_exists=False)

    names = []

    with open(file) as f:
        next(f, None)  # skip header
        for line in f:
            if line.strip() != "":
                names.append(line.split(",")[0])

    if len(names) == 0:
        return render_template("chart.html", chart_exists=False)

    # Count attendance
    count = {}
    for name in names:
        count[name] = count.get(name, 0) + 1

    # Create chart
    plt.figure(figsize=(8,5))
    plt.bar(count.keys(), count.values())
    plt.xticks(rotation=30)

    os.makedirs("static", exist_ok=True)
    plt.savefig("static/chart.png")
    plt.close()

    return render_template("chart.html", chart_exists=True)


# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    app.run(debug=True)
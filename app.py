# ==========================================
# AI ATTENDANCE SYSTEM
# COMPLETE UPDATED app.py
# ==========================================

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    session,
    jsonify,
    send_file
)

import os
import csv
import threading
import logging

from datetime import datetime

# ==========================================
# MACHINE LEARNING
# ==========================================

import pandas as pd
from sklearn.ensemble import RandomForestClassifier

# ==========================================
# GEO LOCATION
# ==========================================

from geopy.distance import geodesic

# ==========================================
# MATPLOTLIB
# ==========================================

import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt

# ==========================================
# IMPORT FROM main.py
# ==========================================

from main import (
    capture_face,
    start_camera,
    detected_name,
    status
)

# ==========================================
# FLASK APP
# ==========================================

app = Flask(__name__)

app.secret_key = "secret123"

# ==========================================
# HIDE TERMINAL LOGS
# ==========================================

log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

# ==========================================
# COLLEGE LOCATION
# ==========================================

COLLEGE_LAT = 12.595709661942978
COLLEGE_LON = 76.00322501692638

# ==========================================
# TRAIN ML MODEL
# ==========================================

def train_prediction_model():

    try:

        data = pd.read_csv(
            "student_data.csv"
        )

        print("✅ CSV Loaded")

    except Exception:

        data = pd.DataFrame({

            "Attendance":[95,85,75,65,55],

            "Assignment":[20,18,15,10,5],

            "Lab":[25,22,18,12,8],

            "Placement":[1,1,1,0,0]

        })

    X = data[[

        "Attendance",
        "Assignment",
        "Lab"

    ]]

    y = data["Placement"]

    model = RandomForestClassifier()

    model.fit(X, y)

    print("✅ ML Model Trained")

    return model

# ==========================================
# LOAD MODEL
# ==========================================

prediction_model = train_prediction_model()

# ==========================================
# LOGIN
# ==========================================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "1234":

            session['user'] = "admin"

            return redirect('/')

    return render_template("login.html")

# ==========================================
# LOGOUT
# ==========================================

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')

# ==========================================
# HOME
# ==========================================

@app.route('/')
def home():

    if 'user' not in session:

        return redirect('/login')

    return render_template("dashboard.html")

# ==========================================
# REGISTER
# ==========================================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']

        threading.Thread(

            target=capture_face,
            args=(name,),
            daemon=True

        ).start()

        return """

        <h2>
        ✅ Face Capture Started
        </h2>

        <a href='/'>
        Back Dashboard
        </a>

        """

    return render_template("register.html")

# ==========================================
# ATTENDANCE PAGE
# ==========================================

@app.route('/attendance_page')
def attendance_page():

    return render_template("attendance.html")

# ==========================================
# START ATTENDANCE
# ==========================================

@app.route('/start_attendance', methods=['POST'])
def start_attendance():

    subject = request.form['subject']

    threading.Thread(

        target=start_camera,
        args=(subject,),
        daemon=True

    ).start()

    return """

    <h2>
    ✅ Attendance Camera Started
    </h2>

    <a href='/attendance_page'>
    Back
    </a>

    """

# ==========================================
# LOCATION CHECK
# ==========================================

@app.route('/location', methods=['POST'])
def location():

    data = request.get_json()

    user_location = (

        data['lat'],
        data['lon']

    )

    college_location = (

        COLLEGE_LAT,
        COLLEGE_LON

    )

    distance = geodesic(

        user_location,
        college_location

    ).meters

    if distance <= 500:

        return jsonify({

            "status": "inside"

        })

    else:

        return jsonify({

            "status": "outside"

        })

# ==========================================
# GET FACE STATUS
# ==========================================

@app.route('/get_name')
def get_name():

    return jsonify({

        "name": detected_name,

        "status": status

    })

# ==========================================
# ATTENDANCE DATA
# ==========================================

@app.route('/attendance_data')
def attendance_data():

    data = []

    if os.path.exists(
        "Attendance/Attendance.csv"
    ):

        with open(
            "Attendance/Attendance.csv",
            "r"
        ) as f:

            reader = csv.reader(f)

            data = list(reader)

    return jsonify(data)

# ==========================================
# REPORT
# ==========================================

@app.route('/report')
def report():

    data = []

    if os.path.exists(
        "Attendance/Attendance.csv"
    ):

        with open(
            "Attendance/Attendance.csv",
            "r"
        ) as f:

            reader = csv.reader(f)

            data = list(reader)

    return render_template(

        "report.html",
        data=data

    )

# ==========================================
# ANALYTICS
# ==========================================

@app.route('/chart')
def chart():

    names = []

    if os.path.exists(
        "Attendance/Attendance.csv"
    ):

        with open(
            "Attendance/Attendance.csv",
            "r"
        ) as f:

            next(f, None)

            for line in f:

                names.append(

                    line.split(",")[0]

                )

    from collections import Counter

    count = Counter(names)

    plt.figure(figsize=(8,5))

    plt.bar(

        count.keys(),
        count.values()

    )

    plt.xlabel("Students")

    plt.ylabel("Attendance Count")

    plt.title("Attendance Analytics")

    plt.xticks(rotation=20)

    os.makedirs("static", exist_ok=True)

    plt.savefig("static/chart.png")

    plt.close()

    return render_template("chart.html")

# ==========================================
# DOWNLOAD REPORT
# ==========================================

@app.route('/download')
def download():

    file_path = "Attendance/Attendance.csv"

    if os.path.exists(file_path):

        return send_file(

            file_path,
            as_attachment=True

        )

    return "❌ Attendance File Not Found"

# ==========================================
# LIVE STATS
# ==========================================

@app.route('/stats')
def stats():

    total_students = 0
    today_attendance = 0

    if os.path.exists("TrainingImages"):

        names = set()

        for file in os.listdir(
            "TrainingImages"
        ):

            names.add(

                file.split("_")[0]

            )

        total_students = len(names)

    if os.path.exists(
        "Attendance/Attendance.csv"
    ):

        today = datetime.now().strftime(
            "%d-%m-%Y"
        )

        with open(
            "Attendance/Attendance.csv",
            "r"
        ) as f:

            next(f, None)

            for line in f:

                if today in line:

                    today_attendance += 1

    return jsonify({

        "students": total_students,

        "today": today_attendance

    })

# ==========================================
# AI PREDICTION
# ==========================================

@app.route('/predict', methods=['GET', 'POST'])
def predict():

    result = ""
    probability = ""

    try:

        if request.method == 'POST':

            attendance = int(

                request.form.get(
                    'attendance',
                    0
                )

            )

            assignment = int(

                request.form.get(
                    'assignment',
                    0
                )

            )

            lab = int(

                request.form.get(
                    'lab',
                    0
                )

            )

            prediction = prediction_model.predict([

                [
                    attendance,
                    assignment,
                    lab
                ]

            ])

            if prediction[0] == 1:

                result = "High Placement Probability"

                probability = "LOW RISK"

            else:

                result = "Low Placement Probability"

                probability = "HIGH RISK"

        return render_template(

            "predict.html",

            result=result,

            probability=probability

        )

    except Exception as e:

        return f"""

        <h1>
        ❌ Prediction Error
        </h1>

        <h3>
        {str(e)}
        </h3>

        """

# ==========================================
# EXAM ELIGIBILITY
# ==========================================

@app.route('/eligibility')
def eligibility():

    students = {}

    results = []

    file_path = "Attendance/Attendance.csv"

    if os.path.exists(file_path):

        with open(file_path, "r") as f:

            reader = csv.reader(f)

            next(reader, None)

            for row in reader:

                if len(row) >= 4:

                    name = row[0]

                    if name not in students:

                        students[name] = 0

                    students[name] += 1

    TOTAL_CLASSES = 30

    for name, attended in students.items():

        percentage = (

            attended / TOTAL_CLASSES

        ) * 100

        if percentage >= 40:

            status = "Eligible"

        else:

            status = "Not Eligible"

        results.append({

            "name": name,

            "attended": attended,

            "percentage": round(
                percentage,
                2
            ),

            "status": status

        })

    return render_template(

        "eligibility.html",

        results=results

    )

# ==========================================
# AI BEHAVIOR ANALYSIS
# ==========================================

@app.route('/behavior')
def behavior():

    os.system("python behavior_analysis.py")

    return """

    <html>

    <head>

        <title>
            AI Behavior Analysis
        </title>

        <style>

            body{

                background:#0f172a;
                color:white;
                font-family:Arial;
                text-align:center;
                padding-top:100px;
            }

            a{

                text-decoration:none;
            }

            button{

                padding:15px 30px;
                border:none;
                border-radius:10px;
                background:#38bdf8;
                color:white;
                font-size:18px;
                cursor:pointer;
                margin-top:20px;
            }

        </style>

    </head>

    <body>

        <h1>
            ✅ AI Behavior Analysis Started
        </h1>

        <h3>
            Camera Monitoring Active
        </h3>

        <a href='/'>

            <button>

                Back Dashboard

            </button>

        </a>

    </body>

    </html>

    """

# ==========================================
# RUN SERVER
# ==========================================

if __name__ == "__main__":

    print("\n✅ Flask Server Started")
    print("🌐 http://127.0.0.1:5000\n")

    app.run(

        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True

    )
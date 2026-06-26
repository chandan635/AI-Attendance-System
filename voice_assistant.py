import speech_recognition as sr
import pyttsx3
import webbrowser

# ======================================
# TEXT TO SPEECH
# ======================================

engine = pyttsx3.init()

engine.setProperty('rate', 170)

def speak(text):

    print("AI:", text)

    engine.say(text)

    engine.runAndWait()

# ======================================
# LISTEN VOICE
# ======================================

def listen():

    recognizer = sr.Recognizer()

    with sr.Microphone() as source:

        print("🎤 Listening...")

        recognizer.adjust_for_ambient_noise(source)

        audio = recognizer.listen(source)

    try:

        command = recognizer.recognize_google(audio)

        print("You Said:", command)

        return command.lower()

    except:

        return ""

# ======================================
# MAIN ASSISTANT
# ======================================

def assistant():

    speak("AI Attendance Assistant Started")

    while True:

        command = listen()

        # ==============================
        # TODAY ATTENDANCE
        # ==============================

        if "today attendance" in command:

            speak("Opening attendance report")

            webbrowser.open(

                "http://127.0.0.1:5000/report"

            )

        # ==============================
        # ANALYTICS
        # ==============================

        elif "open analytics" in command:

            speak("Opening analytics dashboard")

            webbrowser.open(

                "http://127.0.0.1:5000/chart"

            )

        # ==============================
        # DASHBOARD
        # ==============================

        elif "open dashboard" in command:

            speak("Opening dashboard")

            webbrowser.open(

                "http://127.0.0.1:5000"

            )

        # ==============================
        # REGISTER STUDENT
        # ==============================

        elif "register student" in command:

            speak("Opening register page")

            webbrowser.open(

                "http://127.0.0.1:5000/register"

            )

        # ==============================
        # ATTENDANCE PAGE
        # ==============================

        elif "start attendance" in command:

            speak("Opening attendance page")

            webbrowser.open(

                "http://127.0.0.1:5000/attendance_page"

            )

        # ==============================
        # LOW ATTENDANCE
        # ==============================

        elif "low attendance" in command:

            speak("Opening low attendance report")

            webbrowser.open(

                "http://127.0.0.1:5000/report"

            )

        # ==============================
        # EXIT
        # ==============================

        elif "exit" in command:

            speak("Closing AI Assistant")

            break

        # ==============================
        # UNKNOWN
        # ==============================

        elif command != "":

            speak("Command not recognized")

# ======================================
# RUN
# ======================================

assistant()
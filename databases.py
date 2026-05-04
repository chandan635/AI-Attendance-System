# Optional MySQL database code

import mysql.connector


def connect_database():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="your_password",
        database="attendance_system"
    )

    return connection


def insert_attendance(name, time, date):
    conn = connect_database()
    cursor = conn.cursor()

    query = """
    INSERT INTO attendance (name, time, date)
    VALUES (%s, %s, %s)
    """

    values = (name, time, date)

    cursor.execute(query, values)
    conn.commit()

    cursor.close()
    conn.close()

    print("Attendance Saved to MySQL")
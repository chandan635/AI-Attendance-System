import mysql.connector

def connect_db():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="your_password",
        database="attendance_system"
    )
    return connection


def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        student_id INT PRIMARY KEY,
        name VARCHAR(100),
        department VARCHAR(100),
        semester VARCHAR(50),
        phone VARCHAR(15)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INT AUTO_INCREMENT PRIMARY KEY,
        student_name VARCHAR(100),
        subject_name VARCHAR(100),
        time VARCHAR(20),
        date VARCHAR(20),
        status VARCHAR(20)
    )
    """)

    conn.commit()
    conn.close()

print("Database and tables ready")
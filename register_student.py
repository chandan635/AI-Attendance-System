from database import connect_db, create_tables

create_tables()

student_id = int(input("Enter Student ID: "))
name = input("Enter Student Name: ").upper()
department = input("Enter Department: ")
semester = input("Enter Semester: ")
phone = input("Enter Phone Number: ")

conn = connect_db()
cursor = conn.cursor()

query = """
INSERT INTO students (student_id, name, department, semester, phone)
VALUES (%s, %s, %s, %s, %s)
"""

values = (student_id, name, department, semester, phone)

cursor.execute(query, values)
conn.commit()

print("Student Registered Successfully!")

conn.close()
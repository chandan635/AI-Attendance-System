from database import connect_db

def view_attendance():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM attendance")
    records = cursor.fetchall()

    print("\nAttendance Records:\n")

    for row in records:
        print(row)

    conn.close()


def search_student():
    name = input("Enter Student Name to Search: ").upper()

    conn = connect_db()
    cursor = conn.cursor()

    query = "SELECT * FROM attendance WHERE student_name = %s"
    cursor.execute(query, (name,))

    records = cursor.fetchall()

    for row in records:
        print(row)

    conn.close()


def delete_record():
    record_id = int(input("Enter Attendance ID to Delete: "))

    conn = connect_db()
    cursor = conn.cursor()

    query = "DELETE FROM attendance WHERE id = %s"
    cursor.execute(query, (record_id,))

    conn.commit()
    print("Record Deleted Successfully!")

    conn.close()


while True:
    print("\n--- Admin Panel ---")
    print("1. View Attendance")
    print("2. Search Student")
    print("3. Delete Record")
    print("4. Exit")

    choice = input("Enter Choice: ")

    if choice == "1":
        view_attendance()

    elif choice == "2":
        search_student()

    elif choice == "3":
        delete_record()

    elif choice == "4":
        print("Exiting Admin Panel...")
        break

    else:
        print("Invalid Choice")
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# ================= DATABASE =================
conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    usn TEXT,
    branch TEXT,
    semester TEXT,
    phone TEXT
)
""")
conn.commit()

# ================= FUNCTIONS =================

def add_student():
    if name_var.get() == "" or usn_var.get() == "":
        messagebox.showerror("Error", "Name and USN are required")
        return
    
    cursor.execute(
        "INSERT INTO students(name, usn, branch, semester, phone) VALUES(?,?,?,?,?)",
        (name_var.get(), usn_var.get(), branch_var.get(), sem_var.get(), phone_var.get())
    )
    conn.commit()
    messagebox.showinfo("Success", "Student Added Successfully")
    fetch_data()
    clear_fields()

def fetch_data():
    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()
    student_table.delete(*student_table.get_children())
    for row in rows:
        student_table.insert("", tk.END, values=row)

def clear_fields():
    name_var.set("")
    usn_var.set("")
    branch_var.set("")
    sem_var.set("")
    phone_var.set("")

def delete_student():
    selected = student_table.focus()
    values = student_table.item(selected, 'values')
    
    if not values:
        messagebox.showerror("Error", "Please select a record")
        return

    confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete?")
    if confirm:
        cursor.execute("DELETE FROM students WHERE id=?", (values[0],))
        conn.commit()
        fetch_data()
        messagebox.showinfo("Deleted", "Record Deleted Successfully")

def get_cursor(event):
    selected = student_table.focus()
    values = student_table.item(selected, 'values')
    
    if values:
        name_var.set(values[1])
        usn_var.set(values[2])
        branch_var.set(values[3])
        sem_var.set(values[4])
        phone_var.set(values[5])

# ⭐ NEW FEATURE: UPDATE STUDENT
def update_student():
    selected = student_table.focus()
    values = student_table.item(selected, 'values')

    if not values:
        messagebox.showerror("Error", "Please select a record to update")
        return

    cursor.execute("""
    UPDATE students 
    SET name=?, usn=?, branch=?, semester=?, phone=? 
    WHERE id=?
    """, (
        name_var.get(),
        usn_var.get(),
        branch_var.get(),
        sem_var.get(),
        phone_var.get(),
        values[0]
    ))
    conn.commit()
    fetch_data()
    clear_fields()
    messagebox.showinfo("Updated", "Record Updated Successfully")

# ================= GUI =================

root = tk.Tk()
root.title("Student Management System")
root.geometry("900x600")
root.configure(bg="lightblue")

# Variables
name_var = tk.StringVar()
usn_var = tk.StringVar()
branch_var = tk.StringVar()
sem_var = tk.StringVar()
phone_var = tk.StringVar()

# Title
tk.Label(root, text="Student Management System",
         font=("Arial", 20, "bold"), bg="lightblue").pack(pady=10)

# Form Frame
frame = tk.Frame(root, bg="lightblue")
frame.pack(pady=10)

# Labels & Entries
tk.Label(frame, text="Name", bg="lightblue").grid(row=0, column=0, padx=10, pady=5)
tk.Entry(frame, textvariable=name_var).grid(row=0, column=1)

tk.Label(frame, text="USN", bg="lightblue").grid(row=1, column=0, padx=10, pady=5)
tk.Entry(frame, textvariable=usn_var).grid(row=1, column=1)

tk.Label(frame, text="Branch", bg="lightblue").grid(row=2, column=0, padx=10, pady=5)
tk.Entry(frame, textvariable=branch_var).grid(row=2, column=1)

tk.Label(frame, text="Semester", bg="lightblue").grid(row=3, column=0, padx=10, pady=5)
tk.Entry(frame, textvariable=sem_var).grid(row=3, column=1)

tk.Label(frame, text="Phone", bg="lightblue").grid(row=4, column=0, padx=10, pady=5)
tk.Entry(frame, textvariable=phone_var).grid(row=4, column=1)

# Buttons
btn_frame = tk.Frame(root, bg="lightblue")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Add", width=15, command=add_student).grid(row=0, column=0, padx=10)
tk.Button(btn_frame, text="Update", width=15, command=update_student).grid(row=0, column=1, padx=10)
tk.Button(btn_frame, text="Delete", width=15, command=delete_student).grid(row=0, column=2, padx=10)
tk.Button(btn_frame, text="Clear", width=15, command=clear_fields).grid(row=0, column=3, padx=10)
tk.Button(btn_frame, text="Exit", width=15, command=root.quit).grid(row=0, column=4, padx=10)

# Table
table_frame = tk.Frame(root)
table_frame.pack(pady=20)

student_table = ttk.Treeview(
    table_frame,
    columns=("ID", "Name", "USN", "Branch", "Semester", "Phone"),
    show="headings"
)

for col in ("ID", "Name", "USN", "Branch", "Semester", "Phone"):
    student_table.heading(col, text=col)
    student_table.column(col, width=120)

student_table.pack()
student_table.bind("<ButtonRelease-1>", get_cursor)

# Load Data
fetch_data()

# Run App
root.mainloop()
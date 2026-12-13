
import sqlite3
import os

os.makedirs("database", exist_ok=True)

DB_PATH = "database/attendiq.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            course TEXT,
            semester TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            status TEXT DEFAULT 'Present',
            FOREIGN KEY(student_id) REFERENCES students(student_id),
            UNIQUE(student_id, date)
        )
    """)

    conn.commit()
    conn.close()


def add_student(student_id, name, course, semester):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO students (student_id, name, course, semester)
            VALUES (?, ?, ?, ?)
        """, (student_id, name, course, semester))

        conn.commit()
        return True, "Student registered successfully!"

    except sqlite3.IntegrityError:
        return False, "Student ID already exists!"

    finally:
        conn.close()


def get_students():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    students = cursor.fetchall()

    conn.close()
    return students


def get_attendance_records():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            s.student_id,
            s.name,
            a.date,
            a.time,
            a.status
        FROM attendance a
        JOIN students s
        ON a.student_id = s.student_id
        ORDER BY a.date DESC, a.time DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records

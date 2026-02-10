from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

def get_db():
    return sqlite3.connect("students.db", check_same_thread=False)

def get_students():
    conn = get_db()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, number FROM students")
    students = cursor.fetchall()
    conn.close()
    return students


@app.route("/", methods=["GET"])
def index():
    return render_template(
        "index.html",
        students=get_students()
    )

@app.route("/students")
def students():
    return render_template(
        "students.html",
        students=get_students()
    )

@app.route("/add", methods=["POST"])
def add():
    import re
    name = request.form.get("name")
    number = request.form.get("number")

    if not name or not number:
        return "Incomplete Form Data", 400
    
    if not re.fullmatch(r"[1-9][0-9]{8}", number):
        return render_template(
            "index.html",
            students=get_students(),
            message="❌ The students number must be 9 digits long!",
            error=True
        )

    conn = get_db()
    cursor = conn.cursor()

    # Check if there is same student or not
    cursor.execute(
        "SELECT 1 FROM students WHERE number = ?",
        (number,)
    )

    if cursor.fetchone():
        conn.close()
        return render_template(
            "index.html",
            students=get_students(),
            message="❌ There is such a student.",
            error=True
        )

    cursor.execute(
        "INSERT INTO students (name, number) VALUES (?, ?)",
        (name, number)
    )
    conn.commit()
    conn.close()

    return render_template(
        "index.html",
        students=get_students(),
        message="✅ The student has been registered.",
        error=False
    )

@app.route("/search", methods=["POST"])
def search():
    number = request.form["number"]

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, name, number FROM students WHERE number = ?",
        (number,)
    )
    student = cursor.fetchone()
    conn.close()

    if student:
        return render_template(
            "index.html",
            found_student=student
        )

    return render_template(
        "index.html",
        message="❌ Öğrenci bulunamadı",
        error=True
    )


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete(student_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    return render_template(
        "index.html",
        students=get_students(),
        message="🗑️ Öğrenci silindi",
        error=False
    )

if __name__ == "__main__":
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            number TEXT NOT NULL UNIQUE
        )
    """)
    conn.close()

    app.run(debug=False)

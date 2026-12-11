from flask import Flask, render_template, request, redirect, url_for, flash
import joblib
import sqlite3

from database import create_table, get_connection

app = Flask(__name__)
app.secret_key = "student_project_secret"

# Load trained ML model
model = joblib.load("model.pkl")

# Create database table
create_table()


@app.route("/")
def index():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM students
        WHERE prediction = 'Pass'
    """)
    passed = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM students
        WHERE prediction = 'Fail'
    """)
    failed = cursor.fetchone()[0]

    cursor.execute("""
    SELECT AVG(attendance), AVG(previous_marks),
    AVG(study_hours)
    FROM students
    """)

    averages = cursor.fetchone()

    avg_attendance = round(averages[0] or 0, 2)
    avg_marks = round(averages[1] or 0, 2)
    avg_hours = round(averages[2] or 0, 2)


    conn.close()

    return render_template(
    "index.html",
    total_students=total_students,
    passed=passed,
    failed=failed,
    avg_attendance=avg_attendance,
    avg_marks=avg_marks,
    avg_hours=avg_hours
)


@app.route("/add", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        name = request.form["name"].strip()
        roll_no = request.form["roll_no"].strip()

        try:
            study_hours = float(request.form["study_hours"])
            attendance = float(request.form["attendance"])
            previous_marks = float(request.form["previous_marks"])

            if not name or not roll_no:
                raise ValueError("Name and roll number are required.")

            if not (0 <= study_hours <= 24):
                raise ValueError("Study hours must be between 0 and 24.")

            if not (0 <= attendance <= 100):
                raise ValueError("Attendance must be between 0 and 100.")

            if not (0 <= previous_marks <= 100):
                raise ValueError("Previous marks must be between 0 and 100.")

        except ValueError as e:
            flash(str(e), "error")
            return redirect(url_for("add_student"))

        # ML prediction
        prediction = model.predict([[
            study_hours,
            attendance,
            previous_marks
        ]])[0]

        result = "Pass" if prediction == 1 else "Fail"

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO students
                (name, roll_no, study_hours, attendance,
                previous_marks, prediction)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                name,
                roll_no,
                study_hours,
                attendance,
                previous_marks,
                result
            ))

            conn.commit()
            conn.close()

            flash("Student added successfully!", "success")

        except sqlite3.IntegrityError:
            conn.close()
            flash("Roll number already exists!", "error")

        return redirect(url_for("students"))

    return render_template("add_student.html")


@app.route("/students")
def students():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    all_students = cursor.fetchall()

    conn.close()

    return render_template(
        "students.html",
        students=all_students
    )


@app.route("/delete/<int:id>")
def delete_student(id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    flash("Student deleted successfully!", "success")

    return redirect(url_for("students"))


if __name__ == "__main__":
    app.run(debug=True)
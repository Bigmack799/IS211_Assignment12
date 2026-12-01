
"""
IS 211 - Week 12 Assignment
Student Quiz Management System
Flask Web Application
"""

import os
import sqlite3
from pathlib import Path
from functools import wraps
from datetime import date

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    g
)

app = Flask(__name__)

# Development secret key
app.secret_key = os.environ.get(
    "SECRET_KEY", "is211-development-key"
)

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "hw13.db"


# Database connection
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


# Close the database connection
@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


# Protect routes from unauthorized users
def login_required(function):
    @wraps(function)
    def decorated_function(*args, **kwargs):
        if not session.get("logged_in"):
            flash("Please log in to continue.", "error")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return decorated_function


# Home route
@app.route("/")
def index():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


# Teacher login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if username == "admin" and password == "password":
            session.clear()
            session["logged_in"] = True
            session["username"] = username

            flash("Login successful. Welcome!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


# Teacher dashboard
@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()

    # Retrieve all students
    students = db.execute(
        "SELECT * FROM students ORDER BY student_id"
    ).fetchall()

    # Retrieve all quizzes
    quizzes = db.execute(
        "SELECT * FROM quizzes ORDER BY quiz_date DESC"
    ).fetchall()

    # Calculate class performance metrics
    statistics = db.execute("""
        SELECT COUNT(*) AS total_results,
               AVG(score) AS average_score
        FROM results
    """).fetchone()

    return render_template(
        "dashboard.html",
        students=students,
        quizzes=quizzes,
        total_students=len(students),
        total_quizzes=len(quizzes),
        total_results=statistics["total_results"],
        average_score=statistics["average_score"]
    )


# Add a new student
@app.route("/student/add", methods=["GET", "POST"])
@login_required
def add_student():

    if request.method == "POST":

        first_name = request.form.get(
            "first_name", ""
        ).strip()

        last_name = request.form.get(
            "last_name", ""
        ).strip()

        # Validate required fields
        if not first_name or not last_name:
            flash(
                "First name and last name are required.",
                "error"
            )

            return render_template(
                "add_student.html"
            )

        db = get_db()

        try:
            # Insert student into the database
            db.execute(
                """
                INSERT INTO students (
                    first_name,
                    last_name
                )
                VALUES (?, ?)
                """,
                (first_name, last_name)
            )

            db.commit()

            flash(
                f"{first_name} {last_name} "
                "has been successfully added.",
                "success"
            )

            return redirect(url_for("dashboard"))

        except sqlite3.Error:
            db.rollback()

            flash(
                "Unable to add student. Please try again.",
                "error"
            )

    return render_template("add_student.html")


# Add a new quiz
@app.route("/quiz/add", methods=["GET", "POST"])
@login_required
def add_quiz():

    if request.method == "POST":

        subject = request.form.get(
            "subject", ""
        ).strip()

        num_questions = request.form.get(
            "num_questions", ""
        ).strip()

        quiz_date = request.form.get(
            "quiz_date", ""
        ).strip()

        # Validate required fields
        if not subject or not num_questions or not quiz_date:
            flash(
                "All fields are required.",
                "error"
            )

            return render_template("add_quiz.html")

        # Validate number of questions and quiz date
        try:
            num_questions = int(num_questions)

            if num_questions <= 0:
                raise ValueError

            quiz_date = date.fromisoformat(
                quiz_date
            ).isoformat()

        except ValueError:
            flash(
                "Enter a positive number of questions "
                "and a valid quiz date.",
                "error"
            )

            return render_template("add_quiz.html")

        db = get_db()

        try:
            db.execute(
                """
                INSERT INTO quizzes (
                    subject,
                    num_questions,
                    quiz_date
                )
                VALUES (?, ?, ?)
                """,
                (subject, num_questions, quiz_date)
            )

            db.commit()

            flash(
                f"Quiz '{subject}' has been successfully added.",
                "success"
            )

            return redirect(url_for("dashboard"))

        except (sqlite3.Error, OverflowError):
            db.rollback()

            flash(
                "Unable to add quiz. Please check your input.",
                "error"
            )

    return render_template("add_quiz.html")


# View an individual student's quiz results
@app.route("/student/<int:id>")
@login_required
def student_results(id):

    db = get_db()

    # Retrieve the selected student
    student = db.execute(
        """
        SELECT *
        FROM students
        WHERE student_id = ?
        """,
        (id,)
    ).fetchone()

    # Handle invalid student IDs
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("dashboard"))

    # Retrieve quiz results using a SQL JOIN
    results = db.execute(
        """
        SELECT
            quizzes.quiz_id,
            quizzes.subject,
            quizzes.num_questions,
            quizzes.quiz_date,
            results.score
        FROM results
        INNER JOIN quizzes
            ON results.quiz_id = quizzes.quiz_id
        WHERE results.student_id = ?
        ORDER BY quizzes.quiz_date DESC
        """,
        (id,)
    ).fetchall()

    # Calculate the student's average score
    average_score = None

    if results:
        average_score = sum(
            result["score"] for result in results
        ) / len(results)

    return render_template(
        "student_results.html",
        student=student,
        results=results,
        total_results=len(results),
        average_score=average_score
    )

# Add a student's quiz result
@app.route("/results/add", methods=["GET", "POST"])
@login_required
def add_result():

    db = get_db()

    # Retrieve students for the dropdown menu
    students = db.execute("""
        SELECT *
        FROM students
        ORDER BY last_name, first_name
    """).fetchall()

    # Retrieve quizzes for the dropdown menu
    quizzes = db.execute("""
        SELECT *
        FROM quizzes
        ORDER BY quiz_date DESC
    """).fetchall()

    if request.method == "POST":

        student_id = request.form.get(
            "student_id", ""
        )

        quiz_id = request.form.get(
            "quiz_id", ""
        )

        score = request.form.get(
            "score", ""
        )

        try:
            student_id = int(student_id)
            quiz_id = int(quiz_id)
            score = int(score)

            if not 0 <= score <= 100:
                raise ValueError

        except ValueError:

            flash(
                "Select a student and quiz, and enter "
                "a whole-number score between 0 and 100.",
                "error"
            )

            return render_template(
                "add_result.html",
                students=students,
                quizzes=quizzes
            )

        # Verify that the selected student exists
        if not any(
            student["student_id"] == student_id
            for student in students
        ):
            flash("Selected student does not exist.", "error")

            return render_template(
                "add_result.html",
                students=students,
                quizzes=quizzes
            )

        # Verify that the selected quiz exists
        if not any(
            quiz["quiz_id"] == quiz_id
            for quiz in quizzes
        ):
            flash("Selected quiz does not exist.", "error")

            return render_template(
                "add_result.html",
                students=students,
                quizzes=quizzes
            )

        try:

            db.execute(
                """
                INSERT INTO results (
                    student_id,
                    quiz_id,
                    score
                )
                VALUES (?, ?, ?)
                """,
                (student_id, quiz_id, score)
            )

            db.commit()

            flash(
                "Quiz result has been successfully recorded.",
                "success"
            )

            return redirect(url_for("dashboard"))

        except sqlite3.IntegrityError:

            db.rollback()

            flash(
                "A result already exists for this "
                "student and quiz, or the record is invalid.",
                "error"
            )

        except sqlite3.Error:

            db.rollback()

            flash(
                "Unable to save quiz result. "
                "Please try again.",
                "error"
            )

    return render_template(
        "add_result.html",
        students=students,
        quizzes=quizzes
    )

# Delete a student and associated quiz results
@app.route("/student/<int:id>/delete", methods=["POST"])
@login_required
def delete_student(id):

    db = get_db()

    try:
        cursor = db.execute(
            "DELETE FROM students WHERE student_id = ?",
            (id,)
        )

        db.commit()

        if cursor.rowcount:
            flash(
                "Student and associated results deleted.",
                "success"
            )
        else:
            flash("Student not found.", "error")

    except sqlite3.Error:
        db.rollback()
        flash("Unable to delete student.", "error")

    return redirect(url_for("dashboard"))


# Delete a quiz and associated results
@app.route("/quiz/<int:id>/delete", methods=["POST"])
@login_required
def delete_quiz(id):

    db = get_db()

    try:
        cursor = db.execute(
            "DELETE FROM quizzes WHERE quiz_id = ?",
            (id,)
        )

        db.commit()

        if cursor.rowcount:
            flash(
                "Quiz and associated results deleted.",
                "success"
            )
        else:
            flash("Quiz not found.", "error")

    except sqlite3.Error:
        db.rollback()
        flash("Unable to delete quiz.", "error")

    return redirect(url_for("dashboard"))


# Delete an individual student's quiz result
@app.route(
    "/results/<int:student_id>/<int:quiz_id>/delete",
    methods=["POST"]
)
@login_required
def delete_result(student_id, quiz_id):

    db = get_db()

    try:
        cursor = db.execute(
            """
            DELETE FROM results
            WHERE student_id = ?
            AND quiz_id = ?
            """,
            (student_id, quiz_id)
        )

        db.commit()

        if cursor.rowcount:
            flash(
                "Quiz result successfully deleted.",
                "success"
            )
        else:
            flash("Quiz result not found.", "error")

    except sqlite3.Error:
        db.rollback()
        flash("Unable to delete quiz result.", "error")

    return redirect(
        url_for("student_results", id=student_id)
    )

# Display anonymous quiz results
@app.route("/quiz/<int:id>/results/")
def anonymous_results(id):

    db = get_db()

    # Retrieve quiz information
    quiz = db.execute(
        """
        SELECT *
        FROM quizzes
        WHERE quiz_id = ?
        """,
        (id,)
    ).fetchone()

    # Handle nonexistent quizzes
    if quiz is None:
        return "Quiz not found.", 404

    # Retrieve scores without student identities
    results = db.execute(
        """
        SELECT score
        FROM results
        WHERE quiz_id = ?
        ORDER BY score DESC
        """,
        (id,)
    ).fetchall()

    # Calculate quiz statistics
    statistics = db.execute(
        """
        SELECT
            COUNT(*) AS total_results,
            AVG(score) AS average_score,
            MAX(score) AS highest_score,
            MIN(score) AS lowest_score
        FROM results
        WHERE quiz_id = ?
        """,
        (id,)
    ).fetchone()

    return render_template(
        "anonymous_results.html",
        quiz=quiz,
        results=results,
        statistics=statistics
    )

# Teacher logout
@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("You have been successfully logged out.", "success")

    return redirect(url_for("login"))


# Start the Flask application
if __name__ == "__main__":
    app.run(debug=True)

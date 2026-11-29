
"""
IS 211 - Week 12 Assignment
Student Quiz Management System
Flask Web Application
"""

import os
import sqlite3
from pathlib import Path
from functools import wraps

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

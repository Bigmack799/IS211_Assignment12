
import unittest
import sqlite3
import tempfile
import shutil
import subprocess
import sys

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "hw13.db"


class DatabaseTests(unittest.TestCase):

    def setUp(self):

        # Prevent database modification outside isolated testing
        if not globals().get("ISOLATED_TEST_RUN", False):
            self.skipTest(
            "Run python test_database.py for isolated testing."
            )

        from app import app

        app.config["TESTING"] = True
        self.client = app.test_client()

        # Preserve the temporary database before each test
        self.original_database = DATABASE.read_bytes()

        response = self.client.post(
            "/login",
            data={
                "username": "admin",
                "password": "password"
            },
            follow_redirects=True
        )

        self.assertIn(
            b"Teacher Dashboard",
            response.data
        )

    def tearDown(self):
        # Restore the temporary database after each test
        DATABASE.write_bytes(self.original_database)

    def query(self, sql, parameters=()):
        connection = sqlite3.connect(DATABASE)

        try:
            return connection.execute(
                sql, parameters
            ).fetchall()
        finally:
            connection.close()

    def add_student(self):
        self.client.post(
            "/student/add",
            data={
                "first_name": "QA",
                "last_name": "Student"
            }
        )

        return self.query("""
            SELECT MAX(student_id)
            FROM students
        """)[0][0]

    def add_quiz(self):
        self.client.post(
            "/quiz/add",
            data={
                "subject": "QA Test Quiz",
                "num_questions": "5",
                "quiz_date": "2026-11-30"
            }
        )

        return self.query("""
            SELECT MAX(quiz_id)
            FROM quizzes
        """)[0][0]

    def add_result(self, student_id, quiz_id, score):
        return self.client.post(
            "/results/add",
            data={
                "student_id": student_id,
                "quiz_id": quiz_id,
                "score": score
            }
        )

    # Test student insertion
    def test_student_insertion(self):
        student_id = self.add_student()

        records = self.query(
            """
            SELECT first_name, last_name
            FROM students
            WHERE student_id = ?
            """,
            (student_id,)
        )

        self.assertEqual(
            records,
            [("QA", "Student")]
        )

    # Test quiz insertion
    def test_quiz_insertion(self):
        quiz_id = self.add_quiz()

        records = self.query(
            """
            SELECT subject, num_questions
            FROM quizzes
            WHERE quiz_id = ?
            """,
            (quiz_id,)
        )

        self.assertEqual(
            records,
            [("QA Test Quiz", 5)]
        )

    # Test valid quiz result
    def test_result_insertion(self):
        student_id = self.add_student()
        quiz_id = self.add_quiz()

        response = self.add_result(
            student_id, quiz_id, 90
        )

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            self.query(
                """
                SELECT score FROM results
                WHERE student_id = ?
                AND quiz_id = ?
                """,
                (student_id, quiz_id)
            ),
            [(90,)]
        )

    # Test server-side score validation
    def test_invalid_scores(self):
        student_id = self.add_student()
        quiz_id = self.add_quiz()

        for score in ["-5", "101", "85.5", "", "abc"]:
            with self.subTest(score=score):

                self.add_result(
                    student_id, quiz_id, score
                )

                records = self.query(
                    """
                    SELECT score FROM results
                    WHERE student_id = ?
                    AND quiz_id = ?
                    """,
                    (student_id, quiz_id)
                )

                self.assertEqual(records, [])

    # Test minimum and maximum valid scores
    def test_score_boundaries(self):
        student_id = self.add_student()
        quiz_id = self.add_quiz()

        for score in [0, 100]:
            with self.subTest(score=score):

                response = self.add_result(
                    student_id, quiz_id, score
                )

                self.assertEqual(
                    response.status_code, 302
                )

                self.assertEqual(
                    self.query(
                        """
                        SELECT score FROM results
                        WHERE student_id = ?
                        AND quiz_id = ?
                        """,
                        (student_id, quiz_id)
                    ),
                    [(score,)]
                )

                self.client.post(
                    f"/results/{student_id}/{quiz_id}/delete"
                )

    # Test duplicate result prevention
    def test_duplicate_result(self):
        student_id = self.add_student()
        quiz_id = self.add_quiz()

        self.add_result(student_id, quiz_id, 90)
        self.add_result(student_id, quiz_id, 100)

        self.assertEqual(
            self.query(
                """
                SELECT score FROM results
                WHERE student_id = ?
                AND quiz_id = ?
                """,
                (student_id, quiz_id)
            ),
            [(90,)]
        )

    # Test student cascade deletion
    def test_student_cascade(self):
        student_id = self.add_student()
        quiz_id = self.add_quiz()

        self.add_result(student_id, quiz_id, 90)

        self.assertEqual(
            self.query(
                "SELECT score FROM results WHERE student_id = ?",
                (student_id,)
            ),
            [(90,)]
        )

        self.client.post(
            f"/student/{student_id}/delete"
        )

        self.assertEqual(
            self.query(
                "SELECT * FROM students WHERE student_id = ?",
                (student_id,)
            ),
            []
        )

        self.assertEqual(
            self.query(
                "SELECT * FROM results WHERE student_id = ?",
                (student_id,)
            ),
            []
        )

    # Test quiz cascade deletion
    def test_quiz_cascade(self):
        student_id = self.add_student()
        quiz_id = self.add_quiz()

        self.add_result(student_id, quiz_id, 90)

        self.assertEqual(
            self.query(
                "SELECT score FROM results WHERE quiz_id = ?",
                (quiz_id,)
            ),
            [(90,)]
        )

        self.client.post(
            f"/quiz/{quiz_id}/delete"
        )

        self.assertEqual(
            self.query(
                "SELECT * FROM quizzes WHERE quiz_id = ?",
                (quiz_id,)
            ),
            []
        )

        self.assertEqual(
            self.query(
                "SELECT * FROM results WHERE quiz_id = ?",
                (quiz_id,)
            ),
            []
        )

    # Test unauthorized deletion
    def test_unauthorized_deletion(self):
        before = self.query(
            "SELECT * FROM students ORDER BY student_id"
        )

        self.client.post("/logout")

        response = self.client.post(
            "/student/1/delete"
        )

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            self.query(
                "SELECT * FROM students ORDER BY student_id"
            ),
            before
        )

    # Test anonymous quiz without results
    def test_empty_anonymous_results(self):
        quiz_id = self.add_quiz()

        self.client.post("/logout")

        response = self.client.get(
            f"/quiz/{quiz_id}/results/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"No Results", response.data)
        self.assertIn(b"N/A", response.data)

    # Test database integrity
    def test_foreign_key_integrity(self):
        self.assertEqual(
            self.query("PRAGMA foreign_key_check"),
            []
        )


def run_isolated_tests():

    original_data = DATABASE.read_bytes()

    with tempfile.TemporaryDirectory() as temp_dir:

        destination = Path(temp_dir)

        # Copy only the files required for testing
        for filename in [
            "app.py",
            "hw13.db",
            "schema.sql",
            "init_db.py",
            "test_database.py"
        ]:
            shutil.copy2(
                BASE_DIR / filename,
                destination / filename
            )

        for folder in ["templates", "static"]:
            shutil.copytree(
                BASE_DIR / folder,
                destination / folder
            )

        print(
            "Running tests in isolated directory:",
            destination,
            flush=True
        )

        result = subprocess.run(
            [
                sys.executable,
                "test_database.py",
                "--isolated"
            ],
            cwd=destination
        )

    if DATABASE.read_bytes() != original_data:
        raise RuntimeError(
            "Original database changed unexpectedly."
        )

    print("Original database remains unchanged.")

    return result.returncode


if __name__ == "__main__":

    if "--isolated" in sys.argv:

        # Verify execution is inside the temporary directory
        temp_root = Path(tempfile.gettempdir()).resolve()

        if not BASE_DIR.is_relative_to(temp_root):
            raise RuntimeError(
                "Database tests must run in a temporary directory."
            )

        sys.argv.remove("--isolated")
        
        ISOLATED_TEST_RUN = True

        unittest.main(verbosity=2)

    else:
        sys.exit(run_isolated_tests())

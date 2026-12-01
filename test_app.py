
import unittest

from app import app


class StudentQuizTests(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def login(self):
        return self.client.post(
            "/login",
            data={
                "username": "admin",
                "password": "password"
            },
            follow_redirects=True
        )

    # Test teacher login page
    def test_login_page(self):
        response = self.client.get("/login")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Teacher Login", response.data)

    # Test valid credentials
    def test_valid_login(self):
        response = self.login()

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Teacher Dashboard", response.data)

    # Test invalid credentials
    def test_invalid_login(self):
        response = self.client.post(
            "/login",
            data={
                "username": "invalid",
                "password": "incorrect"
            },
            follow_redirects=True
        )

        self.assertIn(
            b"Invalid username or password",
            response.data
        )

    # Test protected dashboard
    def test_unauthorized_dashboard(self):
        response = self.client.get(
            "/dashboard",
            follow_redirects=True
        )

        self.assertIn(
            b"Please log in to continue",
            response.data
        )

    # Test student roster
    def test_dashboard_records(self):
        self.login()

        response = self.client.get("/dashboard")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Student Roster", response.data)
        self.assertIn(b"Class Quizzes", response.data)

    # Test individual student results
    def test_student_results(self):
        self.login()

        response = self.client.get("/student/1")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Python Basics", response.data)
        self.assertIn(b"85%", response.data)

    # Test nonexistent student
    def test_invalid_student(self):
        self.login()

        response = self.client.get(
            "/student/999",
            follow_redirects=True
        )

        self.assertIn(b"Student not found", response.data)

    # Test add student form
    def test_add_student_page(self):
        self.login()

        response = self.client.get("/student/add")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Add Student", response.data)

    # Test add quiz form
    def test_add_quiz_page(self):
        self.login()

        response = self.client.get("/quiz/add")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Add Quiz", response.data)

    # Test add result form
    def test_add_result_page(self):
        self.login()

        response = self.client.get("/results/add")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Add Quiz Result", response.data)

    # Test anonymous results without login
    def test_anonymous_results(self):
        response = self.client.get("/quiz/2/results/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"95%", response.data)
        self.assertNotIn(b"Jane", response.data)
        self.assertNotIn(b"Doee", response.data)

    # Test nonexistent quiz
    def test_invalid_quiz(self):
        response = self.client.get("/quiz/999/results/")

        self.assertEqual(response.status_code, 404)
        self.assertIn(b"Quiz not found", response.data)

    # Test unauthorized access to student grades
    def test_protected_student_results(self):
        response = self.client.get(
            "/student/2",
            follow_redirects=True
        )

        self.assertIn(
            b"Please log in to continue",
            response.data
        )

    # Test deletion cannot occur through GET
    def test_delete_requires_post(self):
        self.login()

        response = self.client.get("/student/1/delete")

        self.assertEqual(response.status_code, 405)

    # Test logout
    def test_logout(self):
        self.login()

        self.client.post("/logout")

        response = self.client.get(
            "/dashboard",
            follow_redirects=True
        )

        self.assertIn(
            b"Please log in to continue",
            response.data
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

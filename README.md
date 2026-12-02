# IS211_Assignment12
IS211_Assignment12

# Student Quiz Management System (SQMS)

## IS 211 - Software Application Programming II
### Week 12 Assignment

**Author:** Roberto Mack  
**Institution:** CUNY School of Professional Studies  
**Semester:** Fall 2026

---

## Project Overview

The Student Quiz Management System (SQMS) is a
web-based application developed using Python,
Flask, and SQLite.

The application provides teachers with a centralized
platform for managing enrolled students, class quizzes,
and academic performance records.

This project demonstrates the integration of web
development, relational database management,
authentication, session management, input validation,
and automated software testing.

## Application Features

### Core Functionality

- SQLite relational database initialization
- Teacher login and authentication
- Session-based access control
- Teacher management dashboard
- Add and view student records
- Add and view class quizzes
- Record student quiz scores
- View individual student quiz results

### Optional Enhancements

- Extended quiz results using SQL JOIN operations
- Delete students, quizzes, and individual results
- Cascade deletion of associated records
- Anonymous quiz results without teacher authentication

### Additional Enhancements

- Dynamic dashboard performance metrics
- Individual student performance summaries
- Quiz average, highest, and lowest scores
- Responsive HTML and CSS interface
- Success and error notifications
- Deletion confirmation prompts
- Duplicate quiz result prevention
- Client-side and server-side input validation
- Automated regression and database testing

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application programming |
| Flask | Web application framework |
| SQLite | Relational database management |
| SQL | Database queries and transactions |
| Jinja2 | Dynamic HTML templates |
| HTML5 | Web page structure |
| CSS3 | Interface styling |
| unittest | Automated software testing |
| Git and GitHub | Version control |

## System Requirements

- Python 3.12 or later
- Flask 3.1.3
- Git
- Modern web browser

SQLite is included with standard Python installations
that provide the sqlite3 module.

No additional database server is required.

## Installation

Clone the repository:

```bash
git clone https://github.com/Bigmack799/IS211_Assignment12.git
cd IS211_Assignment12
```

### Windows

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```powershell
python -m pip install -r requirements.txt
```

### Ubuntu Linux

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the environment:

```bash
source .venv/bin/activate
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Database Setup

The repository includes hw13.db, a SQLite database
containing fictional demonstration records.

The schema.sql file defines the database structure,
and init_db.py provides database initialization.

If database initialization is necessary, execute:

```bash
python init_db.py
```

Back up existing data before running the initialization
script, as initialization may reset existing records.

## Running the Application

Start the Flask development server:

```bash
python app.py
```

Open a web browser and navigate to:

http://127.0.0.1:5000/login

### Demonstration Credentials

| Credential | Value |
|---|---|
| Username | admin |
| Password | password |

These credentials are provided exclusively for
academic demonstration and grading purposes.

## Database Architecture

The application utilizes three relational tables:

### Students

- student_id: Primary key
- first_name: Student first name
- last_name: Student last name

### Quizzes

- quiz_id: Primary key
- subject: Quiz subject
- num_questions: Number of questions
- quiz_date: Date of the quiz

### Results

- student_id: Foreign key referencing Students
- quiz_id: Foreign key referencing Quizzes
- score: Recorded quiz percentage

The Results table establishes the relationship
between students and quizzes.

Database constraints prevent duplicate student
and quiz result combinations.

Associated results are removed when their parent
student or quiz is deleted.

## Application Routes

| Route | Purpose |
|---|---|
| /login | Teacher authentication |
| /logout | End teacher session |
| /dashboard | Teacher management dashboard |
| /student/add | Add a student |
| /quiz/add | Add a quiz |
| /results/add | Record a quiz result |
| /student/<id> | View individual student results |
| /student/<id>/delete | Delete a student |
| /quiz/<id>/delete | Delete a quiz |
| /results/<student_id>/<quiz_id>/delete | Delete a result |
| /quiz/<id>/results/ | View anonymous quiz results |

Teacher management operations require authentication.
Deletion operations require HTTP POST requests.

Anonymous quiz results may be accessed without
teacher authentication.

## Project Structure

```text
IS211_Assignment12/
├── static/
│   └── style.css
├── templates/
│   ├── add_quiz.html
│   ├── add_result.html
│   ├── add_student.html
│   ├── anonymous_results.html
│   ├── base.html
│   ├── dashboard.html
│   ├── login.html
│   └── student_results.html
├── .gitignore
├── app.py
├── hw13.db
├── init_db.py
├── pyproject.toml
├── requirements.txt
├── schema.sql
├── test_app.py
├── test_database.py
└── README.md
```

## Automated Software Testing

The application includes 26 automated tests
organized into two testing suites.

### Regression Testing

Execute:

```bash
python -m unittest test_app -v
```

The 15 regression tests verify authentication,
protected routes, page rendering, student results,
anonymous results, invalid identifiers, and logout.

### Isolated Database Testing

Execute:

```bash
python test_database.py
```

The 11 database tests verify:

- Student insertion
- Quiz insertion
- Quiz result insertion
- Invalid score rejection
- Valid score boundaries
- Duplicate result prevention
- Student cascade deletion
- Quiz cascade deletion
- Unauthorized deletion prevention
- Anonymous quizzes without results
- Foreign key integrity

Database transaction tests execute within a
temporary copy of the application.

The original submission database remains unchanged
following successful test execution.

### Database Testing Safety Guard

Executing the following command intentionally skips
all 11 database transaction tests:

```bash
python -m unittest test_database -v
```

This behavior prevents accidental database
modifications outside the isolated testing workflow.

Use python test_database.py to execute the
database transaction tests.

## Cross-Platform Testing Results

The application was successfully tested on both
Windows and Ubuntu Linux.

| Verification | Windows | Ubuntu |
|---|---|---|
| Python version | 3.13.14 | 3.12.3 |
| Flask version | 3.1.3 | 3.1.3 |
| Regression tests | 15/15 | 15/15 |
| Database tests | 11/11 | 11/11 |
| Total tests passed | 26/26 | 26/26 |
| Browser execution | Passed | Passed |
| Database preservation | Verified | Verified |
| Safety guard | Passed | Passed |

A combined total of 52 successful test executions
was recorded across both operating systems.

Ubuntu testing was conducted within an Oracle
VirtualBox virtual machine using a separate
Python virtual environment and a cloned copy
of the GitHub repository.

## Security and Data Integrity

The application incorporates:

- Session-based authentication
- Protected teacher routes
- Parameterized SQL queries
- Server-side input validation
- Duplicate result prevention
- Foreign key relationships
- Confirmation prompts for destructive operations
- POST-based deletion requests
- Isolated database transaction testing

This application was developed for academic
demonstration and is not intended for production use.

Production deployment would require additional
security controls, including secure credential storage,
secret management, HTTPS, CSRF protection, and a
production WSGI server.

Although anonymous results omit student identifiers,
small groups may still permit identity inference.
Real student records should not be used in this
demonstration.

## Learning Outcomes

This assignment provided practical experience in
integrating Python application programming with
web technologies and relational databases.

The project also reinforced the importance of
incremental development, database integrity,
automated regression testing, cross-platform
compatibility, and software documentation.

## Author

Roberto Mack

CUNY School of Professional Studies

Bachelor of Science in Information Systems

GitHub: https://github.com/Bigmack799

---

Developed for IS 211 - Software Application
Programming II, Fall 2026.

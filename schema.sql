
-- IS 211 - Week 12 Assignment
-- Student Quiz Management System
-- Database Schema

PRAGMA foreign_keys = ON;

-- Students table
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL
);

-- Quizzes table
CREATE TABLE IF NOT EXISTS quizzes (
    quiz_id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject TEXT NOT NULL,
    num_questions INTEGER NOT NULL CHECK (num_questions > 0),
    quiz_date TEXT NOT NULL
);

-- Student quiz results table
CREATE TABLE IF NOT EXISTS results (
    student_id INTEGER NOT NULL,
    quiz_id INTEGER NOT NULL,
    score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
    PRIMARY KEY (student_id, quiz_id),
    FOREIGN KEY (student_id)
        REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (quiz_id)
        REFERENCES quizzes(quiz_id) ON DELETE CASCADE
);

-- Insert required sample student
INSERT OR IGNORE INTO students
    (student_id, first_name, last_name)
VALUES
    (1, 'John', 'Smith');

-- Insert required sample quiz
INSERT OR IGNORE INTO quizzes
    (quiz_id, subject, num_questions, quiz_date)
VALUES
    (1, 'Python Basics', 5, '2015-02-05');

-- Insert required sample quiz result
INSERT OR IGNORE INTO results
    (student_id, quiz_id, score)
VALUES
    (1, 1, 85);

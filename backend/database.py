import sqlite3
import os
import sys

# Ensure backend directory is in path so auth_utils can be imported
sys.path.append(os.path.dirname(__file__))
from auth_utils import hash_password

# Path to the database file
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'platform.db')

def get_db_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn

def upgrade_schema(cursor):
    """Safely check and add any missing columns to existing tables."""
    # Check students columns
    cursor.execute("PRAGMA table_info(students)")
    existing_student_cols = [row[1] for row in cursor.fetchall()]
    student_new_cols = {
        'user_id': 'INTEGER',
        'phone': 'TEXT',
        'college': 'TEXT',
        'degree': 'TEXT'
    }
    for col_name, col_type in student_new_cols.items():
        if col_name not in existing_student_cols:
            cursor.execute(f"ALTER TABLE students ADD COLUMN {col_name} {col_type}")

    # Check recruiters columns
    cursor.execute("PRAGMA table_info(recruiters)")
    existing_recruiter_cols = [row[1] for row in cursor.fetchall()]
    recruiter_new_cols = {
        'user_id': 'INTEGER',
        'phone': 'TEXT',
        'designation': 'TEXT'
    }
    for col_name, col_type in recruiter_new_cols.items():
        if col_name not in existing_recruiter_cols:
            cursor.execute(f"ALTER TABLE recruiters ADD COLUMN {col_name} {col_type}")

def init_db():
    """Initialize the database with tables if they don't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create users authentication table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL COLLATE NOCASE,
            phone TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('Student', 'Recruiter')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            reset_token TEXT,
            reset_token_expiry TIMESTAMP
        )
    ''')

    # Create students table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL COLLATE NOCASE,
            phone TEXT,
            college TEXT,
            degree TEXT,
            branch TEXT,
            cgpa REAL,
            attendance REAL,
            year INTEGER,
            career_goal TEXT,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        )
    ''')

    # Create student_skills table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS student_skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            skill TEXT,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        )
    ''')

    # Create projects table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            title TEXT,
            description TEXT,
            tech_used TEXT,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        )
    ''')

    # Create certifications table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS certifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            name TEXT,
            issuer TEXT,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        )
    ''')

    # Create internships table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS internships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            company TEXT,
            role TEXT,
            duration TEXT,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        )
    ''')

    # Create recruiters table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recruiters (
            recruiter_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT NOT NULL,
            company TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL COLLATE NOCASE,
            phone TEXT,
            designation TEXT,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        )
    ''')

    # Create jobs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            job_id INTEGER PRIMARY KEY AUTOINCREMENT,
            recruiter_id INTEGER,
            title TEXT,
            description TEXT,
            required_skills TEXT,
            min_cgpa REAL,
            type TEXT,
            FOREIGN KEY(recruiter_id) REFERENCES recruiters(recruiter_id)
        )
    ''')

    # Create applications table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            app_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            job_id INTEGER,
            match_score REAL,
            status TEXT,
            FOREIGN KEY(student_id) REFERENCES students(student_id),
            FOREIGN KEY(job_id) REFERENCES jobs(job_id)
        )
    ''')

    # Create predictions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            predicted_role TEXT,
            risk_level TEXT,
            date TEXT,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        )
    ''')

    # Create resume_analysis table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resume_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER UNIQUE,
            resume_name TEXT,
            skill_score INTEGER,
            word_count INTEGER,
            contact_name TEXT,
            contact_email TEXT,
            contact_phone TEXT,
            contact_github TEXT,
            contact_linkedin TEXT,
            raw_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        )
    ''')

    # Run column migrations on existing database tables
    upgrade_schema(cursor)

    conn.commit()
    conn.close()

def seed_db():
    """Seed the database with sample data and test user accounts."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Seed Alice Smith (Student) if not exists in users
    student_user = cursor.execute("SELECT * FROM users WHERE email = 'alice@example.com'").fetchone()
    if not student_user:
        hashed_pwd = hash_password('Student@123')
        cursor.execute('''
            INSERT INTO users (full_name, email, phone, password_hash, role)
            VALUES (?, ?, ?, ?, ?)
        ''', ('Alice Smith', 'alice@example.com', '9876543210', hashed_pwd, 'Student'))
        user_id = cursor.lastrowid

        # Check if student record exists
        student = cursor.execute("SELECT * FROM students WHERE email = 'alice@example.com'").fetchone()
        if student:
            cursor.execute('''
                UPDATE students SET user_id=?, phone=?, college=?, degree=?
                WHERE email = 'alice@example.com'
            ''', (user_id, '9876543210', 'Institute of Engineering & Tech', 'B.Tech CS'))
            student_id = student['student_id']
        else:
            cursor.execute('''
                INSERT INTO students (user_id, name, email, phone, college, degree, branch, cgpa, attendance, year, career_goal)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, 'Alice Smith', 'alice@example.com', '9876543210', 'Institute of Engineering & Tech', 'B.Tech CS', 'Computer Science', 8.5, 90.0, 3, 'Data Scientist'))
            student_id = cursor.lastrowid
            cursor.executemany("INSERT INTO student_skills (student_id, skill) VALUES (?, ?)", 
                               [(student_id, 'Python'), (student_id, 'Pandas'), (student_id, 'Machine Learning')])

    # Seed Bob Recruiter (Recruiter) if not exists in users
    recruiter_user = cursor.execute("SELECT * FROM users WHERE email = 'bob@techcorp.com'").fetchone()
    if not recruiter_user:
        hashed_pwd = hash_password('Recruiter@123')
        cursor.execute('''
            INSERT INTO users (full_name, email, phone, password_hash, role)
            VALUES (?, ?, ?, ?, ?)
        ''', ('Bob Recruiter', 'bob@techcorp.com', '9123456780', hashed_pwd, 'Recruiter'))
        user_id = cursor.lastrowid

        recruiter = cursor.execute("SELECT * FROM recruiters WHERE email = 'bob@techcorp.com'").fetchone()
        if recruiter:
            cursor.execute('''
                UPDATE recruiters SET user_id=?, phone=?, designation=?
                WHERE email = 'bob@techcorp.com'
            ''', (user_id, '9123456780', 'Senior Technical Recruiter'))
            recruiter_id = recruiter['recruiter_id']
        else:
            cursor.execute('''
                INSERT INTO recruiters (user_id, name, company, email, phone, designation)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, 'Bob Recruiter', 'Tech Corp', 'bob@techcorp.com', '9123456780', 'Senior Technical Recruiter'))
            recruiter_id = cursor.lastrowid
            cursor.execute('''
                INSERT INTO jobs (recruiter_id, title, description, required_skills, min_cgpa, type)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (recruiter_id, 'Junior Data Scientist', 'Looking for entry level DS.', 'Python, Pandas, Machine Learning', 8.0, 'Full-time'))

    conn.commit()
    conn.close()
    print("Database initialized and test users seeded successfully.")

if __name__ == '__main__':
    print("Initializing Database...")
    init_db()
    print("Seeding Database...")
    seed_db()
    print("Database setup complete.")

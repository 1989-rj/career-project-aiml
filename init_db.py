import sqlite3
from werkzeug.security import generate_password_hash
import os

DB_PATH = 'database.db'

def init_db():
    print("Initializing comprehensive database...")
    # Clear old db to apply fresh schema
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
            print("Cleared old database.db")
        except Exception as e:
            print(f"Could not remove old database: {e}")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK (role IN ('student', 'lender')),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Create student_profiles table (comprehensive original problem statement schema)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS student_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        course TEXT NOT NULL,
        year_of_graduation INTEGER NOT NULL,
        region TEXT NOT NULL,
        sector TEXT NOT NULL,
        cgpa REAL NOT NULL,
        internship_count INTEGER NOT NULL,
        certifications INTEGER NOT NULL,
        projects INTEGER NOT NULL,
        aptitude_score REAL NOT NULL,
        soft_skill_rating REAL NOT NULL,
        institute_tier TEXT NOT NULL,
        placement_rate_hist REAL,
        recruiter_count INTEGER,
        cell_activity_score REAL,
        salary_benchmark INTEGER,
        job_demand REAL,
        region_job_density REAL,
        sector_trend REAL,
        macro_index REAL,
        applications_sent INTEGER NOT NULL,
        interviews_attended INTEGER NOT NULL,
        resume_updates INTEGER NOT NULL,
        portal_activity_score REAL NOT NULL,
        employability_score REAL,
        prob_placed_3m REAL,
        prob_placed_6m REAL,
        prob_placed_12m REAL,
        salary_low INTEGER,
        salary_high INTEGER,
        risk_score REAL,
        risk_label TEXT,
        risk_drivers TEXT,
        next_best_actions TEXT,
        llm_report TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    # Seed default user accounts
    default_users = [
        ('student1', generate_password_hash('password123'), 'student'),
        ('lender1', generate_password_hash('password123'), 'lender')
    ]

    for username, hashed_pw, role in default_users:
        try:
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (username, hashed_pw, role)
            )
            print(f"Created default user: {username} ({role})")
        except sqlite3.IntegrityError:
            pass

    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == '__main__':
    init_db()

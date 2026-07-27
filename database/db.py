import sqlite3

DATABASE = "database/mediai.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = get_db_connection()

    # Users Table
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        fullname TEXT NOT NULL,

        email TEXT UNIQUE NOT NULL,

        password TEXT NOT NULL

    )
    """)

    # Patient Profiles Table
    conn.execute("""
    CREATE TABLE IF NOT EXISTS patient_profiles(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        user_id INTEGER NOT NULL,

        fullname TEXT NOT NULL,

        age INTEGER,

        gender TEXT,

        date_of_birth TEXT,

        phone TEXT,

        address TEXT,

        city TEXT,

        state TEXT,

        pincode TEXT,

        height REAL,

        weight REAL,

        bmi REAL,

        blood_group TEXT,

        blood_pressure TEXT,

        sugar_level REAL,

        heart_rate INTEGER,

        oxygen_level INTEGER,

        allergies TEXT,

        medical_history TEXT,

        current_medication TEXT,

        family_history TEXT,

        smoking TEXT,

        alcohol TEXT,

        exercise TEXT,

        emergency_contact TEXT,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(user_id)
        REFERENCES users(id)

    )
    """)

    # Prediction History Table

    conn.execute("""
CREATE TABLE IF NOT EXISTS prediction_history(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER NOT NULL,

    disease TEXT NOT NULL,

    prediction_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(user_id)
    REFERENCES users(id)

  )
  """)

    conn.commit()
    conn.close()
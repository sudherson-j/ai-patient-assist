"""SQLite DB helper for appointments persistence."""
import sqlite3
from pathlib import Path

# Store DB in db/ folder at project root, not inside the package
DB_PATH = Path(__file__).parent.parent / "db" / "patient_assist.db"
DB_PATH.parent.mkdir(exist_ok=True)


def get_conn():
    conn = sqlite3.connect(str(DB_PATH), timeout=5)  # fail fast if DB is locked
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    
    # Create doctors table FIRST (needed for FK constraints)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            specialty TEXT NOT NULL,
            availability TEXT NOT NULL,
            phone TEXT,
            email TEXT
        )
        """
    )
    
    # Create users table for patient authentication
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            mobile_number TEXT NOT NULL UNIQUE,
            email TEXT UNIQUE,
            password_hash TEXT NOT NULL,
            date_of_birth TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    
    # Now create appointments table with FK constraints
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            patient TEXT NOT NULL,
            datetime TEXT NOT NULL,
            doctor_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
            FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE RESTRICT
        )
        """
    )

    # Migrate existing appointments table: replace doctor (text) with doctor_id (int)
    existing = {row[1] for row in cur.execute("PRAGMA table_info(appointments)")}
    if "doctor" in existing and "doctor_id" not in existing:
        # Backup old doctor names, create new doctor_id column
        cur.execute("ALTER TABLE appointments RENAME TO appointments_old")
        cur.execute(
            """
            CREATE TABLE appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                patient TEXT NOT NULL,
                datetime TEXT NOT NULL,
                doctor_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
                FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE RESTRICT
            )
            """
        )
        # Migrate data: match old doctor names to new doctor IDs
        cur.execute(
            """
            INSERT INTO appointments (id, user_id, patient, datetime, doctor_id, status, created_at)
            SELECT a.id, a.user_id, a.patient, a.datetime, d.id, COALESCE(a.status, 'active'), a.created_at
            FROM appointments_old a
            LEFT JOIN doctors d ON LOWER(d.name) = LOWER('Dr. ' || a.doctor)
            """
        )
        cur.execute("DROP TABLE appointments_old")
    
    # Create conversations table for storing chat history
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            message_text TEXT NOT NULL,
            sender_type TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
    )
    
    # Create lab_reports table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS lab_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            file_path TEXT,
            file_name TEXT NOT NULL,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            test_type TEXT,
            summary_text TEXT,
            analysis_json TEXT,
            abnormal_flags TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
    )
    
    # Insert doctors if table is empty
    cur.execute("SELECT COUNT(*) as count FROM doctors")
    if cur.fetchone()['count'] == 0:
        doctors_data = [
            ("Dr. Smith", "Cardiologist", "Available", "555-0101", "smith@healthcare.com"),
            ("Dr. Johnson", "Dermatologist", "Available", "555-0102", "johnson@healthcare.com"),
            ("Dr. Williams", "Pediatrician", "Available", "555-0103", "williams@healthcare.com"),
            ("Dr. Brown", "Neurologist", "On Leave", "555-0104", "brown@healthcare.com"),
            ("Dr. Davis", "Orthopedic Surgeon", "Available", "555-0105", "davis@healthcare.com"),
            ("Dr. Miller", "Gastroenterologist", "Available", "555-0106", "miller@healthcare.com"),
            ("Dr. Wilson", "Pulmonologist", "Available", "555-0107", "wilson@healthcare.com"),
            ("Dr. Moore", "Endocrinologist", "Available", "555-0108", "moore@healthcare.com"),
            ("Dr. Taylor", "Rheumatologist", "On Leave", "555-0109", "taylor@healthcare.com"),
            ("Dr. Anderson", "Ophthalmologist", "Available", "555-0110", "anderson@healthcare.com"),
            ("Dr. Thomas", "ENT Specialist", "Available", "555-0111", "thomas@healthcare.com"),
            ("Dr. Jackson", "Oncologist", "Available", "555-0112", "jackson@healthcare.com"),
            ("Dr. White", "Psychiatrist", "Available", "555-0113", "white@healthcare.com"),
            ("Dr. Harris", "Urologist", "Available", "555-0114", "harris@healthcare.com"),
            ("Dr. Martin", "General Practitioner", "Available", "555-0115", "martin@healthcare.com"),
        ]
        cur.executemany(
            "INSERT INTO doctors (name, specialty, availability, phone, email) VALUES (?, ?, ?, ?, ?)",
            doctors_data
        )
    
    conn.commit()
    conn.close()


# initialize on import
init_db()

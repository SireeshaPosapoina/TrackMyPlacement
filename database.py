import sqlite3

DB_NAME = "placements.db"


def get_connection():
    """Create and return a connection to the SQLite database."""
    return sqlite3.connect(DB_NAME)


def init_db():
    """Create the applications table if it does not already exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            job_role TEXT NOT NULL,
            package_lpa REAL,
            status TEXT NOT NULL,
            applied_date TEXT,
            next_deadline TEXT,
            notes TEXT
        )
    """)
    conn.commit()
    conn.close()


def add_application(company_name, job_role, package_lpa, status, applied_date, next_deadline, notes=""):
    """Insert a new job application into the database (CREATE)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO applications
        (company_name, job_role, package_lpa, status, applied_date, next_deadline, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (company_name, job_role, package_lpa, status, applied_date, next_deadline, notes))
    conn.commit()
    conn.close()


def get_all_applications():
    """Fetch all job applications ordered from newest to oldest (READ)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM applications ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_status(app_id, new_status):
    """Update only the status of an existing job application (UPDATE)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE applications
        SET status = ?
        WHERE id = ?
    """, (new_status, app_id))
    conn.commit()
    conn.close()


def update_application(app_id, company_name, job_role, package_lpa, status, applied_date, next_deadline, notes=""):
    """Update all fields of an existing job application (FULL UPDATE)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE applications
        SET company_name = ?,
            job_role = ?,
            package_lpa = ?,
            status = ?,
            applied_date = ?,
            next_deadline = ?,
            notes = ?
        WHERE id = ?
    """, (company_name, job_role, package_lpa, status, applied_date, next_deadline, notes, app_id))
    conn.commit()
    conn.close()


def delete_application(app_id):
    """Delete a job application by its ID (DELETE)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()


def seed_sample_data():
    """Insert sample placement records if the database table is empty."""
    if len(get_all_applications()) == 0:
        sample_rows = [
            ("TCS", "Ninja Developer", 3.6, "Online Test", "2026-11-10", "2026-11-25", "NQT coding + aptitude"),
            ("Infosys", "System Engineer", 4.0, "Interview", "2026-11-12", "2026-11-26", "Technical + HR round"),
            ("Accenture", "Associate SE", 4.5, "Offer", "2026-11-01", "", "Offer letter received"),
            ("HCLTech", "Graduate Trainee", 4.25, "Rejected", "2026-11-05", "", "Revise SQL & DSA")
        ]
        for row in sample_rows:
            add_application(*row)


if __name__ == "__main__":
    init_db()
    seed_sample_data()
    print("Database updated and ready!")
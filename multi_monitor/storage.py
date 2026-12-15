
import sqlite3
from pathlib import Path

# Store the database in the main project folder
ROOT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = ROOT_DIR / "multi_monitor.db"


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# --------------------------------------------------
# INITIALIZE DATABASE
# --------------------------------------------------

def initialize_database():

    with get_connection() as connection:

        # Registered websites
        connection.execute("""
            CREATE TABLE IF NOT EXISTS websites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                team_name TEXT NOT NULL,
                website_url TEXT NOT NULL UNIQUE,
                recurring_permission INTEGER NOT NULL DEFAULT 0,
                active INTEGER NOT NULL DEFAULT 1,
                scan_interval_hours INTEGER NOT NULL DEFAULT 24,
                last_scan_at TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Automatic website scan history
        connection.execute("""
            CREATE TABLE IF NOT EXISTS scan_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                website_id INTEGER NOT NULL,
                scan_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                status TEXT NOT NULL,
                issue_count INTEGER DEFAULT 0,
                summary TEXT,
                FOREIGN KEY (website_id)
                    REFERENCES websites(id)
                    ON DELETE CASCADE
            )
        """)

        # Website availability history
        connection.execute("""
            CREATE TABLE IF NOT EXISTS availability_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                website_id INTEGER NOT NULL,
                checked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                status TEXT NOT NULL,
                status_code INTEGER,
                message TEXT,
                FOREIGN KEY (website_id)
                    REFERENCES websites(id)
                    ON DELETE CASCADE
            )
        """)

        connection.commit()


# --------------------------------------------------
# SAVE AVAILABILITY RESULT
# --------------------------------------------------

def save_availability_result(website_id, result):

    with get_connection() as connection:

        connection.execute(
            """
            INSERT INTO availability_history (
                website_id,
                status,
                status_code,
                message
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                website_id,
                result["status"],
                result["status_code"],
                result["message"]
            )
        )

        connection.commit()


# --------------------------------------------------
# GET AVAILABILITY HISTORY
# --------------------------------------------------

def get_availability_history():

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT
                availability_history.id,
                websites.team_name,
                websites.website_url,
                availability_history.checked_at,
                availability_history.status,
                availability_history.status_code,
                availability_history.message

            FROM availability_history

            JOIN websites
                ON websites.id = availability_history.website_id

            ORDER BY availability_history.id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]


# --------------------------------------------------
# RUN DATABASE INITIALIZATION
# --------------------------------------------------

if __name__ == "__main__":

    initialize_database()

    print(
        "Multi-Website Monitoring database initialized successfully."
    )

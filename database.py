
import sqlite3
import json

DB_NAME = "noticemind.db"


def create_tables():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            category TEXT,
            summary TEXT,
            department TEXT,
            year TEXT,
            deadline TEXT,
            event_date TEXT,
            eligibility TEXT,
            required_actions TEXT,
            importance TEXT,
            source_name TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            notice_id INTEGER,
            task TEXT,
            deadline TEXT,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY (notice_id) REFERENCES notices(id)
        )
    """)

    conn.commit()
    conn.close()
     

def save_notice(notice, source_name=""):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO notices (
                title, category, summary, department, year,
                deadline, event_date, eligibility,
                required_actions, importance, source_name
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            notice.get("title", ""),
            notice.get("category", ""),
            notice.get("summary", ""),
            notice.get("department", ""),
            notice.get("year", ""),
            notice.get("deadline", ""),
            notice.get("event_date", ""),
            notice.get("eligibility", ""),
            json.dumps(notice.get("required_actions", [])),
            notice.get("importance", ""),
            source_name
        ))

        notice_id = cursor.lastrowid

        for task in notice.get("required_actions", []):
            cursor.execute("""
                INSERT INTO tasks (notice_id, task, deadline)
                VALUES (?, ?, ?)
            """, (
                notice_id,
                task,
                notice.get("deadline", "")
            ))

        conn.commit()
        return notice_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()







def get_notices():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    notices = conn.execute(
        "SELECT * FROM notices ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return [dict(row) for row in notices]


def get_tasks():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    tasks = conn.execute(
        "SELECT * FROM tasks ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return [dict(row) for row in tasks]


def update_task(task_id, status):
    conn = sqlite3.connect(DB_NAME)

    conn.execute(
        "UPDATE tasks SET status = ? WHERE id = ?",
        (status, task_id)
    )

    conn.commit()
    conn.close()


import os
import sqlite3
from contextlib import contextmanager

from dotenv import dotenv_values


def get_backend():
    backend = os.getenv(
        "RESOLVEAI_DB_BACKEND", "sqlite"
    ).lower().strip()

    if backend not in ("sqlite", "postgres"):
        raise ValueError("Unsupported database backend")

    return backend


@contextmanager
def get_connection():

    backend = get_backend()

    if backend == "postgres":
        import psycopg

        database_url = (
            os.getenv("DATABASE_URL")
            or dotenv_values(".env").get("DATABASE_URL")
        )

        if not database_url:
            raise RuntimeError("DATABASE_URL is missing")

        conn = psycopg.connect(
            database_url,
            connect_timeout=15
        )
    else:
        conn = sqlite3.connect(
            "resolveai.db",
            timeout=15
        )

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize_database():

    with get_connection() as conn:

        if get_backend() == "postgres":

            conn.execute("""
                CREATE TABLE IF NOT EXISTS tickets (
                    ticket_id TEXT PRIMARY KEY,
                    issue TEXT,
                    status TEXT,
                    category TEXT DEFAULT 'unknown',
                    priority TEXT DEFAULT 'Normal',
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                )
            """)

        else:

            conn.execute("BEGIN IMMEDIATE")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS tickets (
                    ticket_id TEXT PRIMARY KEY,
                    issue TEXT,
                    status TEXT
                )
            """)

            columns = [
                row[1]
                for row in conn.execute(
                    "PRAGMA table_info(tickets)"
                ).fetchall()
            ]

            if "category" not in columns:
                conn.execute("""
                    ALTER TABLE tickets
                    ADD COLUMN category TEXT DEFAULT 'unknown'
                """)

            if "priority" not in columns:
                conn.execute("""
                    ALTER TABLE tickets
                    ADD COLUMN priority TEXT DEFAULT 'Normal'
                """)

            if "created_at" not in columns:
                conn.execute("""
                    ALTER TABLE tickets
                    ADD COLUMN created_at TEXT
                """)


def save_ticket(ticket_id, issue, status, category="unknown"):

    count = 0
    priority = "Normal"

    with get_connection() as conn:

        if get_backend() == "postgres":

            conn.execute("""
                LOCK TABLE tickets IN SHARE ROW EXCLUSIVE MODE
            """)

            placeholder = "%s"
            recent_time = (
                "CURRENT_TIMESTAMP - INTERVAL '30 minutes'"
            )

        else:

            conn.execute("BEGIN IMMEDIATE")

            placeholder = "?"
            recent_time = "datetime('now', '-30 minutes')"

        conn.execute(f"""
            INSERT INTO tickets
            (ticket_id, issue, status, category, priority, created_at)
            VALUES (
                {placeholder},
                {placeholder},
                {placeholder},
                {placeholder},
                'Normal',
                CURRENT_TIMESTAMP
            )
        """, (ticket_id, issue, status, category))

        if category not in ["unknown", "other"]:

            count = conn.execute(f"""
                SELECT COUNT(*) FROM tickets
                WHERE category = {placeholder}
                AND status = 'Open'
                AND created_at >= {recent_time}
            """, (category,)).fetchone()[0]

            if count >= 3:

                priority = "High"

                conn.execute(f"""
                    UPDATE tickets
                    SET priority = 'High'
                    WHERE category = {placeholder}
                    AND status = 'Open'
                    AND created_at >= {recent_time}
                """, (category,))

    return {
        "priority": priority,
        "related_count": count
    }


def get_ticket_status(ticket_id):

    placeholder = (
        "%s" if get_backend() == "postgres" else "?"
    )

    with get_connection() as conn:

        ticket = conn.execute(
            f"""
            SELECT status FROM tickets
            WHERE ticket_id = {placeholder}
            """,
            (ticket_id,)
        ).fetchone()

    return ticket[0] if ticket else None


def list_tickets():

    order = (
        "created_at DESC NULLS LAST"
        if get_backend() == "postgres"
        else "rowid DESC"
    )

    with get_connection() as conn:

        return conn.execute(f"""
            SELECT ticket_id, issue, status, category, priority
            FROM tickets
            ORDER BY
                CASE WHEN priority = 'High'
                     AND status = 'Open' THEN 0 ELSE 1 END,
                CASE WHEN status = 'Open' THEN 0 ELSE 1 END,
                {order}
        """).fetchall()


def resolve_ticket(ticket_id):

    placeholder = (
        "%s" if get_backend() == "postgres" else "?"
    )

    with get_connection() as conn:

        result = conn.execute(f"""
            UPDATE tickets
            SET status = 'Resolved'
            WHERE ticket_id = {placeholder}
        """, (ticket_id,))

        return result.rowcount > 0


initialize_database()


if __name__ == "__main__":
    print("Database backend:", get_backend())
    print("Database initialized successfully!")

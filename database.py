import sqlite3


def initialize_database():

    conn = sqlite3.connect("resolveai.db")
    cursor = conn.cursor()

    cursor.execute("BEGIN IMMEDIATE")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id TEXT PRIMARY KEY,
            issue TEXT,
            status TEXT
        )
    """)

    columns = [
        row[1]
        for row in cursor.execute(
            "PRAGMA table_info(tickets)"
        ).fetchall()
    ]

    if "category" not in columns:
        cursor.execute("""
            ALTER TABLE tickets
            ADD COLUMN category TEXT DEFAULT 'unknown'
        """)

    if "priority" not in columns:
        cursor.execute("""
            ALTER TABLE tickets
            ADD COLUMN priority TEXT DEFAULT 'Normal'
        """)

    if "created_at" not in columns:
        cursor.execute("""
            ALTER TABLE tickets
            ADD COLUMN created_at TEXT
        """)

    conn.commit()
    conn.close()


def save_ticket(ticket_id, issue, status, category="unknown"):

    conn = sqlite3.connect("resolveai.db")
    cursor = conn.cursor()

    cursor.execute("BEGIN IMMEDIATE")

    cursor.execute("""
        INSERT INTO tickets
        (ticket_id, issue, status, category, priority, created_at)
        VALUES (?, ?, ?, ?, 'Normal', CURRENT_TIMESTAMP)
    """, (ticket_id, issue, status, category))

    count = 0
    priority = "Normal"

    if category not in ["unknown", "other"]:

        cursor.execute("""
            SELECT COUNT(*) FROM tickets
            WHERE category = ?
            AND status = 'Open'
            AND created_at >= datetime('now', '-30 minutes')
        """, (category,))

        count = cursor.fetchone()[0]

        if count >= 3:

            priority = "High"

            cursor.execute("""
                UPDATE tickets
                SET priority = 'High'
                WHERE category = ?
                AND status = 'Open'
                AND created_at >= datetime('now', '-30 minutes')
            """, (category,))

    conn.commit()
    conn.close()

    return {
        "priority": priority,
        "related_count": count
    }


def get_ticket_status(ticket_id):

    conn = sqlite3.connect("resolveai.db")

    ticket = conn.execute(
        "SELECT status FROM tickets WHERE ticket_id = ?",
        (ticket_id,)
    ).fetchone()

    conn.close()

    return ticket[0] if ticket else None


initialize_database()

if __name__ == "__main__":
    print("Database upgraded successfully!")
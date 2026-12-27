import sqlite3

ticket_id = input("Enter your ticket ID: ").upper().strip()

conn = sqlite3.connect("resolveai.db")
cursor = conn.cursor()

cursor.execute(
    "SELECT * FROM tickets WHERE ticket_id = ?",
    (ticket_id,)
)

ticket = cursor.fetchone()

if ticket:
    print("Ticket ID:", ticket[0])
    print("Issue:", ticket[1])
    print("Status:", ticket[2])

else:
    print("Ticket not found.")

conn.close()
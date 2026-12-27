import sqlite3

conn = sqlite3.connect("resolveai.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM tickets")

tickets = cursor.fetchall()

for ticket in tickets:
    print("Ticket ID:", ticket[0])
    print("Issue:", ticket[1])
    print("Status:", ticket[2])
    print("--------------------")

conn.close()
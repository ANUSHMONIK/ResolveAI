import sqlite3
import secrets

from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from html import escape

app = FastAPI()

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["127.0.0.1", "localhost"]
)

CSRF_TOKEN = secrets.token_urlsafe(32)

STYLE = """
body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f1f5f9;
    color: #172033;
}

header {
    background: #14213d;
    color: white;
    padding: 24px 32px;
}

header h1 { margin: 0; }

main {
    padding: 24px;
    max-width: 1400px;
    margin: auto;
}

.cards {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 24px;
}

.card {
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
}

.card h2 {
    font-size: 34px;
    margin: 12px 0 0;
}

.alert {
    padding: 18px;
    background: #fef2f2;
    border-left: 5px solid #dc2626;
    color: #991b1b;
    border-radius: 8px;
    margin-bottom: 24px;
}

.panel {
    background: white;
    padding: 24px;
    border-radius: 12px;
    overflow-x: auto;
}

table {
    width: 100%;
    border-collapse: collapse;
}

th, td {
    padding: 15px;
    text-align: left;
    border-bottom: 1px solid #e2e8f0;
}

th { background: #f8fafc; }

td:first-child {
    white-space: nowrap;
}

.badge {
    padding: 6px 12px;
    border-radius: 20px;
    white-space: nowrap;
}

.open {
    background: #fff1cf;
    color: #9a6700;
}

.resolved {
    background: #dcfce7;
    color: #166534;
}

.high {
    background: #fee2e2;
    color: #dc2626;
    font-weight: bold;
}

.normal {
    background: #e2e8f0;
    color: #475569;
}

button {
    background: #2563eb;
    color: white;
    border: none;
    padding: 9px 15px;
    border-radius: 6px;
    cursor: pointer;
}

button:hover { background: #1d4ed8; }

.completed {
    color: #16a34a;
    font-weight: bold;
}

@media (max-width: 800px) {
    .cards {
        grid-template-columns: repeat(2, 1fr);
    }
}
"""


@app.get("/", response_class=HTMLResponse)
def dashboard():

    conn = sqlite3.connect("resolveai.db")

    tickets = conn.execute("""
        SELECT ticket_id, issue, status, category, priority
        FROM tickets
        ORDER BY
            CASE
                WHEN status = 'Open' AND priority = 'High' THEN 0
                WHEN status = 'Open' THEN 1
                ELSE 2
            END,
            rowid DESC
    """).fetchall()

    conn.close()

    total = len(tickets)

    opened = sum(
        1 for t in tickets if t[2] == "Open"
    )

    resolved = sum(
        1 for t in tickets if t[2] == "Resolved"
    )

    high = sum(
        1 for t in tickets
        if t[4] == "High" and t[2] == "Open"
    )

    alert = ""

    if high > 0:

        alert = f"""
        <div class="alert">
            <strong>Priority Review Required</strong>
            <p>{high} open tickets have been flagged based on
            related incident reports. Please investigate.</p>
        </div>
        """

    rows = ""

    for ticket in tickets:

        status_class = (
            "open" if ticket[2] == "Open" else "resolved"
        )

        priority_class = (
            "high" if ticket[4] == "High" else "normal"
        )

        category = ticket[3].upper()

        if category == "UNKNOWN":
            category = "Unclassified"

        action = '<span class="completed">Completed</span>'

        if ticket[2] == "Open":

            action = f"""
            <form method="post" action="/resolve/{escape(ticket[0])}">
                <input type="hidden"
                       name="csrf_token"
                       value="{CSRF_TOKEN}">
                <button type="submit">Resolve</button>
            </form>
            """

        rows += f"""
        <tr>
            <td>{escape(ticket[0])}</td>
            <td>{escape(ticket[1])}</td>
            <td>{escape(category)}</td>
            <td>
                <span class="badge {priority_class}">
                    {escape(ticket[4])}
                </span>
            </td>
            <td>
                <span class="badge {status_class}">
                    {escape(ticket[2])}
                </span>
            </td>
            <td>{action}</td>
        </tr>
        """

    return f"""
    <!DOCTYPE html>
    <html>

    <head>
        <title>ResolveAI Dashboard</title>
        <meta name="viewport"
              content="width=device-width, initial-scale=1">
        <style>{STYLE}</style>
    </head>

    <body>

        <header>
            <h1>ResolveAI</h1>
            <p>Intelligent IT Service Desk</p>
        </header>

        <main>

            <div class="cards">

                <div class="card">
                    Total Tickets
                    <h2>{total}</h2>
                </div>

                <div class="card">
                    Open Tickets
                    <h2 style="color:#d97706">{opened}</h2>
                </div>

                <div class="card">
                    Resolved Tickets
                    <h2 style="color:#16a34a">{resolved}</h2>
                </div>

                <div class="card">
                    High Priority
                    <h2 style="color:#dc2626">{high}</h2>
                </div>

            </div>

            {alert}

            <div class="panel">

                <h2>Incident Management</h2>

                <table>
                    <tr>
                        <th>Ticket ID</th>
                        <th>Issue</th>
                        <th>Category</th>
                        <th>Priority</th>
                        <th>Status</th>
                        <th>Action</th>
                    </tr>

                    {rows}

                </table>

            </div>

        </main>

    </body>
    </html>
    """


@app.post("/resolve/{ticket_id}")
def resolve_ticket(
    ticket_id: str,
    csrf_token: str = Form(...)
):

    if not secrets.compare_digest(
        csrf_token.encode(),
        CSRF_TOKEN.encode()
    ):

        raise HTTPException(status_code=403)

    conn = sqlite3.connect("resolveai.db")

    conn.execute(
        "UPDATE tickets SET status = ? WHERE ticket_id = ?",
        ("Resolved", ticket_id)
    )

    conn.commit()
    conn.close()

    return RedirectResponse("/", status_code=303)
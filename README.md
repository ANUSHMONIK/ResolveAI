
# ResolveAI - Intelligent Voice IT Service Desk

ResolveAI is an AI-powered IT service desk prototype that helps
users troubleshoot common IT problems, create and track support
tickets, and identify recurring incidents through natural
conversations.

Built for the Twilio Voice AI Hackathon.

## Live Deployment

Backend: https://resolveai-3j8v.onrender.com/

The backend is deployed on Render and connected to a persistent
Neon PostgreSQL database.

The public URL currently provides a service health response.
Interactive phone access is pending live Twilio configuration
and testing.

## Problem Statement

Traditional IT help desks handle repetitive requests related to
password resets, VPN connectivity, Wi-Fi, and email access.

These repetitive incidents increase support workload and can
delay the identification of larger infrastructure problems.

## Our Solution

ResolveAI combines conversational AI, automated troubleshooting,
ticket management, and incident escalation to help users and
IT support teams manage common technical problems.

## Key Features

- AI-powered issue classification using Google Gemini
- Automated troubleshooting guidance
- Natural conversation handling
- Support ticket creation with unique reference IDs
- Conversational ticket status tracking
- Speech-friendly ticket reference recognition
- Phonetic spelling of ticket IDs
- Automatic detection of recurring incidents
- High-priority escalation for repeated issues
- Persistent cloud PostgreSQL storage
- SQLite support for offline development
- IT administrator dashboard
- Ticket resolution management
- Twilio ConversationRelay integration
- Webhook and WebSocket signature validation
- 18 automated regression and unit tests

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Backend | FastAPI |
| AI classification | Google Gemini |
| Voice integration | Twilio ConversationRelay |
| Communication | WebSockets |
| Cloud database | Neon PostgreSQL |
| Local database | SQLite |
| Database driver | Psycopg |
| Admin dashboard | HTML and CSS |
| Cloud hosting | Render |
| Local tunneling | ngrok |
| Testing | Python unittest |
| Version control | Git and GitHub |

## Architecture

```text
Phone Caller (live testing pending)
             |
             v
Twilio ConversationRelay
             |
             v
FastAPI WebSocket Server on Render
             |
             v
      Conversation Agent
             |
             +--> Gemini Issue Classification
             |
             +--> Troubleshooting Guidance
             |
             +--> Ticket Management
                       |
                       +--> Incident Escalation
                       |
                       v
                Neon PostgreSQL
                       ^
                       |
                Admin Dashboard
                (Local Access)
```

SQLite is available as an alternative database for local
development and isolated automated tests.

## Intelligent Incident Escalation

When three or more open tickets belonging to the same supported
issue category are reported within 30 minutes, ResolveAI flags
the related recent open tickets as High Priority.

Older incidents and unrelated categories are excluded from
the escalation threshold.

This helps IT administrators identify potential recurring
infrastructure incidents requiring further investigation.

## Example Conversation

```text
User: My VPN is not working.

ResolveAI: Reconnect your approved VPN.
Did that solve your issue?

User: No, it still doesn't work.

ResolveAI: Would you like to create a support ticket?

User: Yes, please create a ticket.

ResolveAI: Ticket created. Your reference is RI-30635B.
I repeat: R I, three, zero, six, three, five, Bravo.
```

Users can subsequently ask for their ticket status.

The system accepts standard ticket IDs and supported spoken
representations.

## Local Setup

### 1. Clone the repository

```powershell
git clone https://github.com/ANUSHMONIK/ResolveAI.git
cd ResolveAI
```

### 2. Create a Python virtual environment

```powershell
python -m venv .venv
```

### 3. Install dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` if you do not already have one.

Configure your own credentials.

```env
GEMINI_API_KEY=
TWILIO_AUTH_TOKEN=
PUBLIC_BASE_URL=
DATABASE_URL=
RESOLVEAI_DB_BACKEND=sqlite
```

Never commit the actual `.env` file or expose API keys,
authentication tokens, or database connection strings.

### 5. Initialize the local database

```powershell
$env:RESOLVEAI_DB_BACKEND="sqlite"
.\.venv\Scripts\python.exe database.py
```

### 6. Run the backend

```powershell
.\.venv\Scripts\python.exe -m uvicorn server:app --host 127.0.0.1 --port 8000
```

### 7. Run the local admin dashboard

Open a separate terminal.

```powershell
$env:RESOLVEAI_DB_BACKEND="sqlite"
.\.venv\Scripts\python.exe -m uvicorn dashboard:app --host 127.0.0.1 --port 8001
```

Open http://127.0.0.1:8001/ in your browser.

## Cloud Database Configuration

To use PostgreSQL, provide a valid DATABASE_URL.

```powershell
$env:RESOLVEAI_DB_BACKEND="postgres"
```

The application will connect to PostgreSQL instead of SQLite.

To run a local admin dashboard connected to the cloud database:

```powershell
.\.venv\Scripts\python.exe -m uvicorn dashboard:app --host 127.0.0.1 --port 8002
```

The dashboard and deployed backend must use the same PostgreSQL
database to share ticket records.

## Render Deployment

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
uvicorn server:app --host 0.0.0.0 --port $PORT
```

Configure the following environment variables in Render:

- GEMINI_API_KEY
- TWILIO_AUTH_TOKEN
- PUBLIC_BASE_URL
- DATABASE_URL
- RESOLVEAI_DB_BACKEND=postgres

The backend uses Neon for persistent storage because the
Render free web service filesystem is not permanent.

The free hosting instance may experience cold-start delays
after inactivity.

## Automated Testing

Run the regression tests using SQLite:

```powershell
$env:RESOLVEAI_DB_BACKEND="sqlite"
.\.venv\Scripts\python.exe -m unittest test_agent test_database test_ticket_voice -v
```

Latest verified result:

```text
Ran 18 tests
OK
```

Test coverage includes:

- Issue classification routing
- Successful troubleshooting
- Ticket creation and rejection
- Ticket status tracking
- Incident escalation
- Unrelated incident handling
- Exclusion of older incidents
- Spoken ticket ID recognition
- Invalid ticket ID validation
- Phonetic ticket references

## Integration Testing

The project includes test scripts for Gemini connectivity,
signed Twilio webhooks, and WebSocket conversation simulation.

Cloud integration testing has verified:

- Ticket creation in Neon PostgreSQL
- Cloud ticket status retrieval
- Recurring incident escalation
- Dashboard access to cloud ticket records
- Administrator ticket resolution
- Retrieval of the updated status through the cloud agent
- Spoken ticket reference recognition using text simulation

Live telephone speech recognition and audio playback still
require an actual Twilio phone call test.

## Current Development Status

| Feature | Status |
|---|---|
| AI issue classification | Tested |
| Natural conversation handling | Tested |
| Ticket creation and tracking | Tested |
| Incident escalation | Tested |
| Cloud PostgreSQL storage | Tested |
| Cloud-connected admin dashboard | Tested |
| Signed webhook integration | Tested |
| Cloud WebSocket simulation | Tested |
| Speech-friendly ticket formatting | Tested |
| Automated regression tests | 18 passed |
| Render cloud deployment | Live |
| Actual Twilio phone calls | Pending |

## Security and Privacy

- Credentials are stored in environment variables.
- Secret files and local databases are excluded from Git.
- Twilio webhook and WebSocket signatures are validated.
- Admin dashboard access is restricted to localhost.
- Ticket resolution forms include CSRF validation.
- Synthetic incident data is used during prototype testing.

ResolveAI is a hackathon prototype, not a production-ready
enterprise service desk. Enterprise authentication,
authorization, privacy controls and operational monitoring
would be required before real organizational use.

## Future Enhancements

- Multilingual voice support
- Enterprise authentication and role-based access
- Advanced incident analytics
- Knowledge base integration
- Enterprise ticketing platform integration
- Improved speech recognition and conversational intelligence
- Production-grade hosting and monitoring

## Author

Anush Monika Kantumuchu

Built for the Twilio Voice AI Hackathon.

## License

MIT License. See the LICENSE file for details.

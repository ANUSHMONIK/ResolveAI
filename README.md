# ResolveAI — Intelligent Voice IT Service Desk

ResolveAI is an AI-powered IT service desk prototype designed
to automate common IT support requests, provide troubleshooting
guidance, create support tickets, and identify recurring incidents.

## Problem Statement

Traditional IT help desks handle repetitive requests related to
passwords, VPN connectivity, Wi-Fi, and email access. This can
increase support workload and delay incident resolution.

## Our Solution

ResolveAI combines AI-based issue classification, conversational
support, automated ticket management, and incident escalation.

## Key Features

- AI-powered IT issue classification using Google Gemini
- Automated troubleshooting assistance
- Support ticket creation with unique reference IDs
- Conversational ticket status tracking
- Automatic detection of recurring incidents
- High-priority escalation for repeated issues
- IT administrator dashboard
- Ticket resolution management
- Twilio ConversationRelay integration
- Webhook and WebSocket signature validation

## Technology Stack

- Python
- FastAPI
- Google Gemini API
- Twilio ConversationRelay
- WebSockets
- SQLite
- HTML and CSS
- ngrok

## Architecture

```text
Phone Caller
     |
     v
Twilio ConversationRelay
     |
     v
FastAPI WebSocket Server
     |
     v
Conversation Agent
     |
     +--> Google Gemini - Issue Classification
     |
     +--> Troubleshooting Guidance
     |
     +--> Ticket Management
              |
              +--> Incident Escalation
              |
              v
         SQLite Database
              ^
              |
         Admin Dashboard
```

## Intelligent Incident Escalation

When three or more open tickets belonging to the same
supported category are reported within 30 minutes,
ResolveAI flags them as High Priority for administrator review.

## Local Setup

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and configure your own credentials.

Initialize the database:

```powershell
.\.venv\Scripts\python.exe database.py
```

Run the backend:

```powershell
.\.venv\Scripts\python.exe -m uvicorn server:app --port 8000
```

Run the admin dashboard in a separate terminal:

```powershell
.\.venv\Scripts\python.exe -m uvicorn dashboard:app --port 8001
```

Dashboard: http://127.0.0.1:8001

## Testing

Test Gemini connectivity:

```powershell
.\.venv\Scripts\python.exe test_gemini.py
```

Test the conversational agent locally:

```powershell
.\.venv\Scripts\python.exe voice_agent.py
```

For Twilio webhook and WebSocket integration testing,
configure an HTTPS tunnel to port 8000 and set PUBLIC_BASE_URL
in the .env file.

## Current Development Status

- AI classification: Tested
- Ticket creation and tracking: Tested
- Incident escalation: Tested
- Admin dashboard: Tested
- Signed webhook requests: Tested
- Public WebSocket simulation: Tested
- Live Twilio phone calls: Pending
- Production deployment: Pending

## Security and Privacy

Credentials are stored in environment variables and excluded
from version control. The admin dashboard is intended for local
access during development. Use synthetic incident data when
testing this prototype.

## Future Enhancements

- Multilingual voice support
- Enterprise authentication
- Advanced incident analytics
- Knowledge base integration
- Production cloud deployment

## Author

Anush Monika Kantumuchu

Built for the Twilio Voice AI Hackathon.
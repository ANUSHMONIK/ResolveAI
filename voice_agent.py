import uuid
import re

from ai_helper import classify_problem
from database import save_ticket, get_ticket_status


def understand_answer(message, stage):

    text = message.lower().strip()
    text = text.replace("’", "'")
    text = re.sub(r"[^\w\s']", " ", text)
    text = " ".join(text.split())

    if not text:
        return None

    if re.match(r"^(no|nope|nah)\b", text):
        return "no"

    if stage == "resolved":

        negative_phrases = [
            "not working",
            "doesn't work",
            "does not work",
            "didn't help",
            "still failing",
            "not fixed",
            "not resolved",
            "not yet"
        ]

        if any(phrase in text for phrase in negative_phrases):
            return "no"

        positive_phrases = [
            "it works now",
            "working now",
            "it is fixed",
            "problem solved",
            "issue resolved",
            "that helped"
        ]

        if any(phrase in text for phrase in positive_phrases):
            return "yes"

    if stage == "confirm":

        negative_phrases = [
            "don't create",
            "do not create",
            "don't want",
            "do not want",
            "no ticket",
            "not now",
            "cancel"
        ]

        if any(phrase in text for phrase in negative_phrases):
            return "no"

        if re.match(
            r"^(please )?(create|raise|open) (a |the )?(support )?ticket$",
            text
        ):
            return "yes"

    if re.match(r"^(yes|yeah|yep|sure|okay|ok)\b", text):
        return "yes"

    if text == "go ahead":
        return "yes"

    return None


class VoiceSession:

    def __init__(self):
        self.stage = "issue"
        self.problem = ""
        self.category = "unknown"

    def reply(self, message):

        if not isinstance(message, str) or not message.strip():
            return "I didn't catch that. Could you repeat it?"

        answer = message.lower().strip(" .!?")

        # STEP 1: Understand the issue

        if self.stage == "issue":

            tracking_requests = [
                "check ticket status",
                "check my ticket status",
                "track ticket",
                "track my ticket",
                "ticket status"
            ]

            if answer in tracking_requests:
                self.stage = "track"
                return "Please provide your ticket ID."

            self.problem = message.strip()[:500]
            self.category = classify_problem(self.problem)

            solutions = {
                "vpn": "Reconnect your approved VPN.",
                "password": "Use your official password reset portal.",
                "wifi": "Disconnect and reconnect your WiFi.",
                "email": "Try opening your webmail."
            }

            solution = solutions.get(
                self.category,
                "This issue may require further IT support."
            )

            self.stage = "resolved"

            return solution + " Did that solve your issue?"

        # STEP 2: Track existing ticket

        if self.stage == "track":

            ticket_id = answer.upper()
            ticket_id = re.sub(r"[^A-Z0-9]", "", ticket_id)

            if not re.fullmatch(r"RI[0-9A-F]{6}", ticket_id):
                return "Please provide a valid ticket ID."

            ticket_id = "RI-" + ticket_id[2:]

            status = get_ticket_status(ticket_id)

            self.stage = "issue"

            if status:
                return f"Your ticket status is {status}."

            return "Sorry, I could not find your ticket."

        # STEP 3: Check whether issue is resolved

        if self.stage == "resolved":

            intent = understand_answer(message, self.stage)

            if intent == "yes":

                self.stage = "issue"

                return (
                    "Glad your issue is resolved. "
                    "Is there anything else I can help with?"
                )

            if intent == "no":

                self.stage = "confirm"

                return "Would you like to create a support ticket?"

            return "Could you confirm whether your issue is resolved?"

        # STEP 4: Create ticket after confirmation

        if self.stage == "confirm":

            intent = understand_answer(message, self.stage)

            if intent == "yes":

                ticket_id = "RI-" + uuid.uuid4().hex[:6].upper()

                result = save_ticket(
                    ticket_id,
                    self.problem,
                    "Open",
                    self.category
                )

                self.stage = "issue"

                response = (
                    f"Ticket created. Your reference is {ticket_id}."
                )

                if result["priority"] == "High":

                    response += (
                        " Similar recent issues have been detected. "
                        "Your ticket has been flagged for priority review."
                    )

                return response

            if intent == "no":

                self.stage = "issue"

                return "No ticket created. How else can I help you?"

            return "Would you like me to create a ticket? Please confirm."

        self.stage = "issue"

        return "How can I help you today?"


if __name__ == "__main__":

    agent = VoiceSession()

    print("Welcome to ResolveAI!")

    while True:

        message = input("You: ")

        if message.lower().strip() == "exit":
            break

        response = agent.reply(message)

        print("ResolveAI:", response)
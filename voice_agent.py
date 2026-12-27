import uuid

from ai_helper import classify_problem
from database import save_ticket, get_ticket_status


class VoiceSession:

    def __init__(self):
        self.stage = "issue"
        self.problem = ""
        self.category = "unknown"

    def reply(self, message):

        answer = message.lower().strip(" .!?")

        yes_answers = ["yes", "yes please", "sure", "okay"]
        no_answers = ["no", "no thanks", "not yet", "still not working"]

        if self.stage == "issue" and answer in [
            "check ticket status",
            "track ticket",
            "ticket status"
        ]:

            self.stage = "track"
            return "Please provide your ticket ID."

        if self.stage == "track":

            ticket_id = message.upper().strip(" .!?").replace(" ", "")

            if ticket_id.startswith("RI") and "-" not in ticket_id:
                ticket_id = "RI-" + ticket_id[2:]

            status = get_ticket_status(ticket_id)

            self.stage = "issue"

            if status:
                return f"Your ticket status is {status}."

            return "Ticket not found. Please check your ticket ID."

        if self.stage == "issue":

            self.problem = message[:500]
            self.category = classify_problem(self.problem)

            solutions = {
                "vpn": "Reconnect your approved VPN.",
                "password": "Use your official password reset portal.",
                "wifi": "Disconnect and reconnect your WiFi.",
                "email": "Try opening your webmail."
            }

            solution = solutions.get(
                self.category,
                "Your issue needs further support."
            )

            self.stage = "resolved"

            return solution + " Did that solve your issue?"

        elif self.stage == "resolved":

            if answer in yes_answers:

                self.stage = "issue"

                return "Glad your issue is resolved!"

            elif answer in no_answers:

                self.stage = "confirm"

                return "Would you like to create a support ticket?"

            return "Please answer yes or no."

        elif self.stage == "confirm":

            if answer in yes_answers:

                ticket_id = "RI-" + uuid.uuid4().hex[:6].upper()

                result = save_ticket(
                    ticket_id,
                    self.problem,
                    "Open",
                    self.category
                )

                self.stage = "issue"

                reply = f"Ticket created. Your reference is {ticket_id}."

                if result["priority"] == "High":

                    reply += (
                        " Similar recent issues have been detected."
                        " Your ticket has been flagged for priority review."
                    )

                return reply

            elif answer in no_answers:

                self.stage = "issue"

                return "No ticket created."

            return "Please answer yes or no."


if __name__ == "__main__":

    agent = VoiceSession()

    print("Welcome to ResolveAI!")

    while True:

        message = input("You: ")

        if message.lower() == "exit":
            break

        print("ResolveAI:", agent.reply(message))
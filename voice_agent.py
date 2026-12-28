
import uuid
import re

from ai_helper import classify_problem
from database import save_ticket, get_ticket_status


SPOKEN_CHARACTERS = {
    "zero": "0",
    "oh": "0",
    "o": "0",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "ay": "A",
    "alpha": "A",
    "bee": "B",
    "bravo": "B",
    "see": "C",
    "charlie": "C",
    "dee": "D",
    "delta": "D",
    "ee": "E",
    "echo": "E",
    "eff": "F",
    "ef": "F",
    "foxtrot": "F"
}


PRONUNCIATIONS = {
    "0": "zero",
    "1": "one",
    "2": "two",
    "3": "three",
    "4": "four",
    "5": "five",
    "6": "six",
    "7": "seven",
    "8": "eight",
    "9": "nine",
    "A": "Alpha",
    "B": "Bravo",
    "C": "Charlie",
    "D": "Delta",
    "E": "Echo",
    "F": "Foxtrot"
}


def normalize_ticket_id(message):

    text = message.lower().strip()

    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = " ".join(text.split())

    text = re.sub(
        r"^(my )?ticket (id|number|reference)( is)?\s+",
        "",
        text
    )

    compact = text.replace(" ", "").upper()

    if re.fullmatch(r"RI[0-9A-F]{6}", compact):
        return "RI-" + compact[2:]

    tokens = text.split()

    if not tokens:
        return None

    if tokens[0] == "ri":
        tokens = tokens[1:]

    elif (
        len(tokens) >= 2
        and tokens[0] in ["r", "are", "ar"]
        and tokens[1] in ["i", "eye"]
    ):
        tokens = tokens[2:]

    else:
        return None

    characters = []

    for token in tokens:

        if token in ["dash", "hyphen"]:
            continue

        if token in SPOKEN_CHARACTERS:

            characters.append(
                SPOKEN_CHARACTERS[token]
            )

        elif re.fullmatch(r"[0-9a-f]+", token):

            characters.append(token.upper())

        else:
            return None

    suffix = "".join(characters)

    if not re.fullmatch(r"[0-9A-F]{6}", suffix):
        return None

    return "RI-" + suffix


def spell_ticket_id(ticket_id):

    suffix = ticket_id[3:]

    spoken = ", ".join(
        PRONUNCIATIONS[character]
        for character in suffix
    )

    return "R I, " + spoken


def understand_answer(message, stage):

    text = message.lower().strip()

    text = text.replace("\u2019", "'")
    text = text.replace("â€™", "'")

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
        answer = " ".join(answer.split())

        # STEP 1: Understand the issue

        if self.stage == "issue":

            tracking_requests = [
                "check ticket status",
                "check my ticket status",
                "track ticket",
                "track my ticket",
                "ticket status",
                "what is my ticket status",
                "what is the status of my ticket",
                "i want to track my ticket",
                "can you check my ticket status",
                "please check my ticket status"
            ]

            if answer in tracking_requests:

                self.stage = "track"

                return "Please provide your ticket ID."

            self.problem = message.strip()[:500]

            self.category = classify_problem(
                self.problem
            )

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

            ticket_id = normalize_ticket_id(message)

            if not ticket_id:

                return (
                    "Please provide a valid ticket ID. "
                    "Say R I followed by the six characters."
                )

            status = get_ticket_status(ticket_id)

            self.stage = "issue"

            if status:

                return f"Your ticket status is {status}."

            return "Sorry, I could not find your ticket."

        # STEP 3: Check whether issue is resolved

        if self.stage == "resolved":

            intent = understand_answer(
                message,
                self.stage
            )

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

            intent = understand_answer(
                message,
                self.stage
            )

            if intent == "yes":

                ticket_id = (
                    "RI-" + uuid.uuid4().hex[:6].upper()
                )

                result = save_ticket(
                    ticket_id,
                    self.problem,
                    "Open",
                    self.category
                )

                self.stage = "issue"

                response = (
                    f"Ticket created. Your reference is {ticket_id}. "
                    f"I repeat: {spell_ticket_id(ticket_id)}."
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

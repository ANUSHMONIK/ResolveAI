import uuid
from database import save_ticket
from ai_helper import classify_problem

print("Welcome to ResolveAI!")

problem = input("What is your IT problem? ").strip()

category = classify_problem(problem)

print("AI identified category:", category)

if category == "vpn":
    print("Check your internet and reconnect your VPN.")

elif category == "password":
    print("Use your official password reset portal.")

elif category == "wifi":
    print("Disconnect and reconnect your WiFi.")

elif category == "email":
    print("Check your internet and open your webmail.")

else:
    print("Your issue needs further technical support.")

resolved = input("Is your issue resolved? (yes/no): ").lower().strip()

if resolved == "yes":
    print("Glad your issue is resolved!")

elif resolved == "no":
    confirm = input("Create a support ticket? (yes/no): ").lower().strip()

    if confirm == "yes":
        ticket_id = "RI-" + uuid.uuid4().hex[:6].upper()

        save_ticket(ticket_id, problem, "Open")

        print("Support ticket generated!")
        print("Ticket ID:", ticket_id)
        print("Issue:", problem)
        print("Status: Open")

    else:
        print("No ticket created.")

else:
    print("Please answer yes or no.")
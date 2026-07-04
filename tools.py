from mock_db import tickets, customers

def create_ticket(issue):
    ticket = {
        "id": f"TKT-{len(tickets)+1}",
        "issue": issue,
        "status": "Open"
    }

    tickets.append(ticket)

    return ticket


def get_customer(name):
    for customer in customers:
        if customer["name"].lower() == name.lower():
            return customer

    return None


def get_ticket(ticket_id):
    for ticket in tickets:
        if ticket["id"] == ticket_id:
            return ticket

    return None
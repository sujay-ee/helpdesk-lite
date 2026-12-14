"""Ticket storage and business logic.

Tickets live in a JSON file (data/tickets.json). On first run it is created
from data/seed.json, so every learner starts with the same board.
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, Optional

DATA_DIR = Path(__file__).parent / "data"
DB = DATA_DIR / "tickets.json"
SEED = DATA_DIR / "seed.json"

SEVERITIES = ["critical", "high", "medium", "low"]


def now():
    return datetime.now(timezone.utc)


def reset():
    """Rebuild the board from the seed file. Seed ages are relative to now."""
    seed = json.loads(SEED.read_text())
    tickets = []
    for i, item in enumerate(seed, start=1):
        created = now() - timedelta(minutes=item.pop("age_minutes"))
        tickets.append({"id": i, **item, "created_at": created.isoformat()})
    save(tickets)
    return tickets


def load() -> List[dict]:
    if not DB.exists():
        return reset()
    return json.loads(DB.read_text())


def save(tickets: List[dict]) -> None:
    DB.write_text(json.dumps(tickets, indent=2))


def list_tickets(query: str = "", severity: str = "", status: str = "", sort: str = "newest"):
    tickets = load()
    if query:
        tickets = [t for t in tickets if query in t["title"] or query in t["description"]]
    if severity:
        tickets = [t for t in tickets if t["severity"] == severity]
    if status:
        tickets = [t for t in tickets if t["status"] == status]
    if sort == "severity":
        tickets = sorted(tickets, key=lambda t: t["severity"] or "")
    else:
        tickets = sorted(tickets, key=lambda t: t["created_at"], reverse=True)
    return tickets


def add_ticket(title: str, reporter: str, description: str = "", severity: Optional[str] = None) -> dict:
    tickets = load()
    ticket = {
        "id": len(tickets) + 1,
        "title": title,
        "reporter": reporter,
        "description": description,
        "severity": severity,
        "status": "open",
        "assignee": None,
        "created_at": now().isoformat(),
    }
    tickets.append(ticket)
    save(tickets)
    return ticket


def _find(tickets: List[dict], ticket_id: int) -> dict:
    return next(t for t in tickets if t["id"] == ticket_id)


def assign_ticket(ticket_id: int, assignee: str) -> dict:
    tickets = load()
    ticket = _find(tickets, ticket_id)
    ticket["assignee"] = assignee
    save(tickets)
    return ticket


def resolve_ticket(ticket_id: int) -> dict:
    tickets = load()
    ticket = _find(tickets, ticket_id)
    ticket["status"] = "resolved"
    save(tickets)
    return ticket


def delete_ticket(ticket_id: int) -> None:
    tickets = [t for t in load() if t["id"] != ticket_id]
    save(tickets)

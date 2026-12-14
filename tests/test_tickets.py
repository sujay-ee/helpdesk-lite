import pytest

import tickets


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Every test gets its own empty ticket file."""
    monkeypatch.setattr(tickets, "DB", tmp_path / "tickets.json")
    tickets.save([])


def test_add_and_list():
    tickets.add_ticket("Login page is slow", reporter="ana@example.com", severity="high")
    listed = tickets.list_tickets()
    assert listed[0]["title"] == "Login page is slow"
    assert listed[0]["status"] == "open"


def test_resolve():
    ticket = tickets.add_ticket("Broken link", reporter="ana@example.com", severity="low")
    tickets.resolve_ticket(ticket["id"])
    assert tickets.list_tickets()[0]["status"] == "resolved"

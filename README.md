# HelpDesk Lite

A small support-ticket board, used as the hands-on lab project for the
**Agentic AI – Part 1: Foundations** course.

It is deliberately small enough to understand in a few minutes, and real enough
to practise on: a web UI, a JSON API, file storage and a test suite. It also has
a few problems in it. Finding them is part of the labs.

## Requirements

- Python 3.9 or newer (no other packages needed to run it)
- `pytest` to run the tests: `pip install -r requirements-dev.txt`

## Run it

```bash
python app.py
```

Open <http://localhost:8000>. You'll see a board of open support tickets that
you can search, filter, sort, assign, resolve and delete.

Ticket data is saved to `data/tickets.json`, which is created from
`data/seed.json` the first time you run the app. To put the board back to its
starting state at any time:

```bash
python app.py --reset
```

Port 8000 busy? Use another one: `PORT=8080 python app.py`.

## Run the tests

```bash
pytest -q
```

## What's in the repo

| Path | What it does |
| --- | --- |
| `app.py` | The web server: serves the UI and the `/api/tickets` endpoints |
| `tickets.py` | Ticket storage and business logic: list, filter, sort, add, assign, resolve, delete |
| `static/` | The browser UI (`index.html`, `app.js`, `styles.css`), plain HTML/CSS/JS |
| `data/seed.json` | The starting tickets |
| `tests/` | The test suite (`pytest`) |

## API

| Method | Path | Body |
| --- | --- | --- |
| `GET` | `/api/tickets?q=&severity=&status=&sort=newest\|severity` | |
| `POST` | `/api/tickets` | `{title, reporter, description, severity}` |
| `POST` | `/api/tickets/<id>/assign` | `{assignee}` |
| `POST` | `/api/tickets/<id>/resolve` | |
| `DELETE` | `/api/tickets/<id>` | |

## Working on it in the course

Each lab starts from a fresh branch:

```bash
git checkout main
git checkout -b lab1      # lab2, capstone, ...
```

Your changes stay on your own machine. There is nothing to push back.

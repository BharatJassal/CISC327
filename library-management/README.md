# Library Management System (LMS)

A small Flask REST API for tracking books, members, and loans. Data is stored
**in memory** (plain Python objects, no database) and is reset every time the
app restarts — this project is meant to run before you've covered databases.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete books and members, and check
books in/out:

| Page | Path |
|---|---|
| Home | `/` |
| Books | `/ui/books` |
| Members | `/ui/members` |
| Loans | `/ui/loans` |

This UI is separate from the JSON API below — it's there so you can see the
app working without a REST client, and calls the same in-memory store.

## Entities

- **Book**: `id, title, author, isbn, total_copies, available_copies`
- **Member**: `id, name, email, membership_date`
- **Loan**: `id, book_id, member_id, loan_date, due_date, return_date`

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/books` | List all books |
| POST | `/books` | Create a book |
| GET | `/books/<id>` | Get one book |
| PUT | `/books/<id>` | Update a book |
| DELETE | `/books/<id>` | Delete a book |
| GET | `/members` | List all members |
| POST | `/members` | Create a member |
| GET | `/members/<id>` | Get one member |
| PUT | `/members/<id>` | Update a member |
| DELETE | `/members/<id>` | Delete a member |
| POST | `/loans` | Check out a book (`book_id`, `member_id`). Refused with 400 if the member already has the maximum number of books out |
| PUT | `/loans/<id>/return` | Return a loaned book |
| GET | `/loans?member_id=&book_id=` | Look up loans |
| GET | `/policy` | View library policy (`max_loans_per_member`, default 10) |
| PUT | `/policy` | Change the loan limit (`max_loans_per_member`, whole number of at least 1) |
| GET | `/loans/<id>/fine` | Fine owed on a loan (`loan_id`, `days_overdue`, `fine_amount`), calculated from the late fee policy. A returned loan is charged up to its return date |
| GET | `/policy/late-fees` | View the late fee rules (`fines_enabled`, `grace_period_days`, `daily_rate`, `max_fine`; defaults true, 0, 0.25, null = no cap) |
| PUT | `/policy/late-fees` | Change any of the late fee rules. An invalid value returns 400 and nothing is changed |

## Tests

Unit/integration tests (no server needed):

```bash
pytest --ignore=tests/e2e
```

## End-to-End Tests (Playwright)

Prerequisites: Python 3.13+, and the E2E extras:

```bash
pip install -r requirements-e2e.txt
python -m playwright install chromium
```

The E2E tests drive a real browser against a **running** app on
`http://127.0.0.1:5000`, so start the app first (locally with `python run.py`,
or the Docker container below), then in a second terminal:

```bash
python -m pytest tests/e2e -v --headed
```

Drop `--headed` to run without a visible browser. To test a different address,
set `E2E_BASE_URL` (e.g. `E2E_BASE_URL=http://localhost:8080`).

## Docker

Prerequisite: Docker Desktop (Windows/macOS) or Docker Engine (Linux).
Run these from the `library-management/` folder.

| Step | Command |
|---|---|
| Build | `docker build -t cisc327-a4 .` |
| Run | `docker run --rm -p 5000:5000 cisc327-a4` |
| Stop | `Ctrl+C` in that terminal, or `docker stop <container-id>` (see `docker ps`) |
| Pull from Docker Hub | `docker pull bharatjassal/cisc327-a4:latest` |

The container exposes port **5000**; open `http://127.0.0.1:5000/` in a browser.
Public image: https://hub.docker.com/r/bharatjassal/cisc327-a4 (run it with `docker run --rm -p 5000:5000 bharatjassal/cisc327-a4:latest`).

**Note:** data is kept in memory only, so everything you add is lost when the
container stops (each `docker run` starts with an empty library).
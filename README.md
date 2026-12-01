# OfficeSync

An "In/Out" web board for university departments. Faculty update their availability in one click; students check the live board before walking to a professor's office.

## Features

- **Register**: sign up as a Student or Faculty with an institutional email (allowed domains are set in `.env`).
- **Login / Logout**: secure sessions. Students land on the Board View, faculty on the Status Manager. Logout is a POST request.
- **Board View (students)**: grid of all faculty with name, department, live status icon, room number, "Back at" time, default office hours, and how long ago the status was updated. It refreshes itself every 30 seconds.
- **Status Manager (faculty only)**: one-click status (In-Office, In-Class, On-Break, Out), current room number, and an optional "Back at" time.
- **Profile**: update your name and department; faculty also set their default office hours, which are shown on the board.
- **Search / Filter**: find a professor by name or department, and filter by status.

## Limitations (by design)

- Statuses are updated manually by faculty (no GPS or door sensors).
- No chat or email between students and faculty; this is a status board only.
- Only work-related statuses are shown; nothing is tracked outside school hours.

## Setup

```bash
python -m venv venv
venv\Scripts\activate            # Windows
pip install -r requirements.txt
copy .env.example .env           # then fill in DATABASE_URL
python manage.py migrate
python manage.py seed_data       # optional sample faculty and students
python manage.py runserver
```

`INSTITUTIONAL_EMAIL_DOMAINS` in `.env` controls which email domains can register (default `cit.edu`). Leave it empty to accept any email.

## Tests

```bash
python manage.py test
```
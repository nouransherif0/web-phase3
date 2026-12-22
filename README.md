# EventHub - Web Engineering Phase 3 (Project 1)

## Run
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver
Open http://127.0.0.1:8000/ and sign up as a User or an Administrator.
Tests: `python manage.py test eventsapp`

## AJAX scenarios (plain JavaScript fetch, JSON responses)
| # | Page | Endpoint | What updates | Server checks |
|---|------|----------|--------------|---------------|
| 1 | Sign up | GET /api/check-username/ | Username availability message | Format, uniqueness |
| 2 | Events / Search | GET /api/search-events/ | Event list and count | Logged-in user role, filter values |
| 3 | Register | POST /api/register-event/<id>/ | Success or error message | Role, form, date, seats, duplicate, CSRF |
| 4 | Registrations | POST /api/registration-decision/<id>/ | Status, message, seats left, pending count | Admin role, Pending only, seats, message, CSRF |

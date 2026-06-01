# VelaKorr

A personal life management application built with Django. Covers three domains: personal finance tracking, habit monitoring, and spaced repetition learning — each implemented as a separate Django application sharing a common authentication layer.

## Tech Stack

- **Backend:** Python 3.13, Django 6.0.5
- **Database:** SQLite (development), PostgreSQL-ready
- **Frontend:** Server-side rendered templates, Chart.js for data visualization
- **Static files:** WhiteNoise
- **Configuration:** python-decouple
- **Deployment:** Gunicorn, Docker

## Architecture

The project follows a domain-driven structure where each feature area is an isolated Django application with its own models, views, URLs, and templates. Applications communicate only through shared user context — there are no cross-application model dependencies.

```
lifeos/                         # Project configuration
├── settings.py                 # Environment-aware settings via decouple
├── urls.py                     # Root URL dispatcher
└── auth_views.py               # Registration, login, logout

finances/                       # Financial tracking domain
├── models.py                   # Wydatek, Kategoria, LimitKategorii,
│                               # CelOszczednosciowy, TransakcjaCykliczna
├── views.py                    # Dashboard, CRUD, CSV export
└── forms.py                    # WydatekForm, LimitKategoriiForm, filters

habits/                         # Habit tracking domain
├── models.py                   # Nawyk, WpisNawyku, KategoriaNawyku
└── views.py                    # Streak calculation, productivity tracking

learning/                       # Spaced repetition domain
├── models.py                   # Temat, Fiszka, SesjaPowtorki
└── views.py                    # SRS session management, statistics
```

### Key Design Decisions

**Spaced Repetition System** — `Fiszka.zaplanuj_powtorke()` implements a simplified SM-2 algorithm. Cards are scheduled across 5 difficulty levels with intervals of 1, 3, 7, 14, and 30 days. Session data is tracked in `SesjaPowtorki` to provide accuracy and time metrics per study session.

**Recurring Transactions** — `dodaj_transakcje_cykliczne()` runs on every dashboard request and creates transaction records based on frequency rules (daily, weekly, monthly, yearly) without requiring a task queue. Suitable for a single-user application at this scale.

**Data Isolation** — All views filter querysets by `uzytkownik=request.user`. Cross-user access returns 404, verified by tests across all three domains.

**Session Tracking** — Study sessions use Django's session framework to track card progress within a single review cycle, with a database-backed `SesjaPowtorki` record for historical statistics.

## Features

**Finances**
- Income and expense tracking with categories
- Monthly category spending limits with visual progress
- Savings goals with projected monthly contribution
- Recurring transaction automation
- 7-day spending chart, category breakdown, 6-month trend
- CSV export

**Habits**
- Daily habit check-in with streak tracking
- Best streak persistence
- 7-day visual history per habit
- Productivity percentage logging with notes
- 30-day productivity chart per habit

**Learning**
- Topic-based flashcard organization
- Spaced repetition scheduling (5 levels)
- Text input answer comparison
- Session statistics: cards reviewed, accuracy, duration
- 14-day activity chart, level distribution per topic

## Setup

**Requirements:** Python 3.13, pip

```bash
git clone https://github.com/<username>/velakorr.git
cd velakorr

python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/macOS

pip install -r requirements.txt
```

Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

Fill in the required values:

```dotenv
SECRET_KEY=<generate with: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())">
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

Run migrations and start the server:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Docker

```bash
docker-compose up --build
```

## Tests

92 tests across all three domains covering model logic, view access control, data isolation between users, and edge cases.

```bash
python manage.py test finances habits learning
```

Run a single domain:

```bash
python manage.py test learning -v 2
```

Test coverage includes:
- SRS algorithm boundary conditions (level floor/ceiling)
- Streak calculation continuity and breaks
- Financial limit and goal calculations
- Cross-user data isolation (404 on unauthorized access)
- Recurring transaction scheduling logic
- Session creation and accuracy tracking

## Project Structure

```
velakorr/
├── finances/
│   ├── migrations/
│   ├── templates/finances/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   └── tests.py
├── habits/
│   ├── migrations/
│   ├── templates/habits/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
├── learning/
│   ├── migrations/
│   ├── templates/learning/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── tests.py
├── lifeos/
│   ├── settings.py
│   ├── urls.py
│   └── auth_views.py
├── templates/
│   ├── auth/
│   └── home.html
├── .env.example
├── .gitignore
├── docker-compose.yml
├── dockerfile
├── manage.py
└── requirements.txt
```

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `SECRET_KEY` | Django secret key | required |
| `DEBUG` | Debug mode | `False` |
| `ALLOWED_HOSTS` | Comma-separated allowed hosts | `localhost,127.0.0.1` |

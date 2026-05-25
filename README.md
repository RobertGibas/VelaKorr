# VelaKorr

A personal productivity web application built with Django, designed to consolidate financial tracking, habit management, and spaced repetition learning into a single, self-hosted platform. Built with a dark, minimalist UI and full user authentication — each user's data is completely isolated.

## Overview

VelaKorr was built to solve a practical problem: managing multiple aspects of daily life — spending, habits, and skill development — without relying on third-party SaaS tools that lack flexibility or data ownership. The application runs locally or can be deployed to any cloud provider that supports Docker or Python WSGI applications.

## Features

### Finance Module
- Track income and expenses with category tagging
- Real-time balance calculation across all transactions
- Interactive charts powered by Chart.js (7-day spending trend, category breakdown by doughnut chart)
- Full CRUD operations on transactions
- Data isolated per authenticated user

### Habit Tracker
- Define custom daily habits with automatic streak tracking
- One-click daily check-in system
- Streak resets on missed days to enforce consistency
- Data isolated per authenticated user

### Spaced Repetition Learning
- Topic-based flashcard system with a spaced repetition algorithm
- Cards are scheduled based on performance: correct answers push the next review further out (1, 3, 7, 14, 30 days), incorrect answers reset the interval to 1 day
- User types answers manually — the system evaluates correctness automatically by string comparison
- Session-based progress tracking prevents duplicate reviews within a single session
- Five difficulty levels: New, Hard, Medium, Easy, Mastered
- Data isolated per authenticated user

### User Authentication
- Full registration and login system built on Django's built-in auth framework
- Each user sees only their own data across all modules
- Session-based authentication with secure logout

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.13, Django 6 |
| Database | SQLite (development), PostgreSQL-ready via dj-database-url |
| Frontend | Vanilla HTML/CSS, Chart.js 4.4 |
| Static files | WhiteNoise |
| Production server | Gunicorn |
| Containerisation | Docker, Docker Compose |
| Configuration | python-decouple |
| Version control | Git, GitHub |
| Deployment | Render.com |

## Project Structure

```
velakorr/
├── finances/                   # Finance tracking module
│   ├── models.py               # Kategoria, Wydatek models (per-user)
│   ├── views.py                # Dashboard, CRUD views (login_required)
│   ├── forms.py                # ModelForm for transactions
│   ├── admin.py                # Admin panel configuration
│   └── templates/finances/
│       ├── dashboard.html      # Main finance view with charts
│       ├── edytuj.html         # Edit transaction
│       └── usun.html           # Delete confirmation
├── habits/                     # Habit tracking module
│   ├── models.py               # Nawyk, WpisNawyku models (per-user)
│   ├── views.py                # List, toggle, add, delete views (login_required)
│   ├── admin.py
│   └── templates/habits/
│       └── lista.html
├── learning/                   # Spaced repetition module
│   ├── models.py               # Temat, Fiszka models with SRS scheduling logic
│   ├── views.py                # Topic list, flashcard review, scoring (login_required)
│   ├── admin.py
│   └── templates/learning/
│       ├── lista.html          # Topic list
│       ├── fiszki.html         # Flashcard list per topic
│       ├── powtarzaj.html      # Active review session
│       └── brak_fiszek.html    # Session complete screen
├── lifeos/                     # Project configuration
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── auth_views.py           # Login, register, logout views
├── templates/                  # Global templates
│   ├── home.html               # Landing dashboard
│   └── auth/
│       ├── logowanie.html      # Login page
│       └── rejestracja.html    # Registration page
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env                        # Not committed — see setup instructions
```

## Local Development

### Prerequisites

- Python 3.11+
- pip
- Git
- Docker (optional)

### Setup

Clone the repository:

```bash
git clone https://github.com/RobertGibas/lifeos.git
cd lifeos
```

Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
SECRET_KEY=your-secret-key-here
DEBUG=True
```

Apply migrations and create a superuser:

```bash
python manage.py migrate
python manage.py createsuperuser
```

Run the development server:

```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000`.

### Running with Docker

```bash
docker-compose up --build
```

## Deployment

The application is configured for deployment on Render.com using Gunicorn as the WSGI server and WhiteNoise for static file serving.

Environment variables required in production:

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | Set to `False` in production |
| `ALLOWED_HOSTS` | Comma-separated list of allowed hostnames |

Build command:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
```

Start command:

```bash
gunicorn lifeos.wsgi:application
```

## Architecture Decisions

**Monolithic Django application** — chosen deliberately over microservices given the scope and single-user nature of the project. Django's MTV pattern keeps the codebase organised without unnecessary abstraction.

**Per-user data isolation via ForeignKey** — every model (Wydatek, Nawyk, Temat) has a ForeignKey to Django's built-in User model. All views filter querysets by `request.user`, ensuring complete data separation without a multi-tenant database setup.

**SQLite for development** — zero-configuration, file-based database appropriate for local use. The settings are structured to switch to PostgreSQL in production via `dj-database-url` and the `DATABASE_URL` environment variable.

**Spaced repetition without external libraries** — the SRS algorithm is implemented directly on the Fiszka model using a simple interval progression (1, 3, 7, 14, 30 days). This keeps the dependency count low and makes the logic easy to read and extend.

**Session-based flashcard tracking** — Django's built-in session framework tracks which flashcards have been reviewed in a given session. Simple, effective, no additional infrastructure required.

**WhiteNoise for static files** — eliminates the need for a separate CDN or Nginx configuration for a project of this scale.

**python-decouple for configuration** — separates environment-specific settings from code, making the application easy to configure across development, staging, and production environments.

## Planned Improvements

- PostgreSQL integration for persistent production storage
- REST API layer using Django REST Framework
- Celery + Redis for scheduled reminders and background tasks
- Unit and integration test coverage with pytest-django
- CI/CD pipeline via GitHub Actions
- Mobile-optimised views

## Author

Robert Gibas
Backend Developer — Python / Django
github.com/RobertGibas | robert.mateusz.gibas@gmail.com
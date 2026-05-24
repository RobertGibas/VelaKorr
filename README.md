# LifeOS

A personal productivity web application built with Django, designed to consolidate financial tracking, habit management, and spaced repetition learning into a single, self-hosted platform.

## Overview

LifeOS was built to solve a practical problem: managing multiple aspects of daily life — spending, habits, and skill development — without relying on third-party SaaS tools that lack flexibility or data ownership. The application runs locally or can be deployed to any cloud provider that supports Docker or Python WSGI applications.

## Features

### Finance Module
- Track income and expenses with category tagging
- Real-time balance calculation and monthly summaries
- Interactive charts powered by Chart.js (7-day spending trend, category breakdown)
- Full CRUD operations on transactions

### Habit Tracker
- Define custom daily habits with streak tracking
- One-click daily check-in with automatic streak calculation
- Streak resets on missed days to enforce consistency

### Spaced Repetition Learning
- Flashcard-based learning system with a spaced repetition algorithm
- Cards are scheduled based on performance: correct answers push the next review further out, incorrect answers reset the interval
- Session-based progress tracking to prevent duplicate reviews within a single session
- User types answers manually — the system evaluates correctness automatically

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.13, Django 6, Django REST principles |
| Database | SQLite (development), PostgreSQL-ready via dj-database-url |
| Task scheduling | Native Django ORM queries with date-based filtering |
| Frontend | Vanilla HTML/CSS, Chart.js 4.4 |
| Static files | WhiteNoise |
| Production server | Gunicorn |
| Containerisation | Docker, Docker Compose |
| Version control | Git, GitHub |
| Deployment | Render.com / Railway |

## Project Structure

```
lifeos/
├── finances/               # Finance tracking module
│   ├── models.py           # Kategoria, Wydatek models
│   ├── views.py            # Dashboard, CRUD views
│   ├── forms.py            # ModelForm for transactions
│   └── templates/
├── habits/                 # Habit tracking module
│   ├── models.py           # Nawyk, WpisNawyku models
│   ├── views.py            # List, toggle, add, delete views
│   └── templates/
├── learning/               # Spaced repetition module
│   ├── models.py           # Temat, Fiszka models with SRS logic
│   ├── views.py            # Topic list, flashcard review, scoring
│   └── templates/
├── lifeos/                 # Project configuration
│   ├── settings.py
│   └── urls.py
├── templates/              # Global templates (home page)
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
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

Build command for Render:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
```

Start command:

```bash
gunicorn lifeos.wsgi:application
```

## Architecture Decisions

**Monolithic Django application** — chosen deliberately over microservices given the scope and single-user nature of the project. Django's MTV pattern keeps the codebase organised and readable without unnecessary abstraction.

**SQLite for development** — zero-configuration, file-based database appropriate for local use. The settings are structured to switch to PostgreSQL in production via `dj-database-url` and the `DATABASE_URL` environment variable.

**Session-based flashcard tracking** — rather than introducing Redis or Celery for a personal-use feature, Django's built-in session framework tracks which flashcards have been reviewed in a given session. Simple, effective, no additional infrastructure required.

**WhiteNoise for static files** — eliminates the need for a separate CDN or Nginx configuration for a project of this scale.

## Planned Improvements

- PostgreSQL integration for production deployment
- User authentication and multi-user support
- REST API layer using Django REST Framework
- Celery + Redis for scheduled reminders and background tasks
- Unit and integration test coverage
- CI/CD pipeline via GitHub Actions

## Author

Robert Gibas
Backend Developer — Python / Django
github.com/RobertGibas | robert.mateusz.gibas@gmail.com
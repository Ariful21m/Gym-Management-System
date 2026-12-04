# IronPulse — Gym Management System

A full-stack **Django** web application for running a gym's class timetable: members browse classes and enrol online, and staff manage classes, capacity and enrolments from a dashboard.

Built as the course project for **Web Engineering** (BSc CSE, IUBAT) and later extended into a deployable portfolio project.

**Live demo:** https://ariful21m.pythonanywhere.com  
Demo member: `demo` / `Demo@2026` · Demo staff: `admin` / `Admin@2026`

![Home page](docs/screenshots/home.png)

## Features

**Members**
- Register, log in and log out (POST-only logout with CSRF protection)
- Browse classes with search by name or trainer and a category filter
- See trainer, schedule, level, duration, fee and **live seats left** on every class
- Enrol in or leave a class with one click; "My classes" shows the slots used

**Business rules, enforced on the server**
- A class can't go over its seat limit
- A member can hold at most 3 classes at once (configurable)
- No duplicate enrolments (database unique constraint plus an atomic check using `select_for_update`)

**Staff**
- Separate staff login and a staff-only dashboard
- KPIs: members, active classes, enrolments, seat occupancy and full classes
- Capacity bar for every class, an enrolment list filterable by class, and one-click removal
- Add or edit classes (with optional image upload) without opening the Django admin

| Classes | Staff dashboard |
|---|---|
| ![Classes](docs/screenshots/classes.png) | ![Staff dashboard](docs/screenshots/staff-dashboard.png) |

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12+, Django 5.2 |
| Database | SQLite (any Django-supported database works) |
| Frontend | Django templates, Bootstrap 5.3, Bootstrap Icons, custom CSS |
| Static files | WhiteNoise |
| Tests | Django `TestCase` (11 tests covering enrolment rules and access control) |
| Hosting | PythonAnywhere (free tier) |

## Data model

```
User (django.contrib.auth) 1 ──< Enrollment >── 1 Course
                                  enrolled_at        name, category, level, trainer,
                                  unique(user,course) schedule, duration_minutes,
                                                     enrollment_limit, monthly_fee, image, is_active
```

## Run locally

```bash
git clone https://github.com/Ariful21m/gym-management-system.git
cd gym-management-system
python -m venv .venv
.venv\Scripts\activate          # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo      # demo classes, members and logins
python manage.py runserver
```

Open http://127.0.0.1:8000. To get a private superuser for the Django admin (`/django-admin/`), run `python manage.py createsuperuser`.

Run the tests with `python manage.py test gym`.

## Configuration

Settings are read from environment variables (see `.env.example`):

| Variable | Purpose | Default |
|---|---|---|
| `DJANGO_SECRET_KEY` | Secret key; **set this in production** | dev-only key |
| `DJANGO_DEBUG` | `False` in production | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names | localhost, *.pythonanywhere.com, *.onrender.com |
| `GYM_MAX_CLASSES_PER_MEMBER` | Class limit per member | `3` |

## Project structure

```
gym-management-system/
├── gymms/                  # Django project: settings, urls, wsgi
├── gym/                    # Main app
│   ├── models.py           # Course, Enrollment
│   ├── views.py            # member, staff and auth views
│   ├── forms.py            # registration, login, class form
│   ├── management/commands/seed_demo.py
│   ├── templates/gym/      # Bootstrap templates
│   ├── static/gym/         # CSS and bundled Bootstrap
│   └── tests.py
├── docs/screenshots/
├── requirements.txt
└── manage.py
```

## Author

**Ariful Islam**, BSc CSE, IUBAT · [Portfolio](https://ariful21m.github.io) · [GitHub](https://github.com/Ariful21m)

## License

MIT

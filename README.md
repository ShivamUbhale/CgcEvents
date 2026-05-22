# CGCEventHub — College Event Management Platform

A premium event management web app for CGC University built with Django.

---

## Requirements

- **Python 3.9, 3.10, or higher** — download from https://www.python.org/downloads/
  - ⚠️ Do **not** use Anaconda Python 3.8 — its SQLite build is incompatible with Django migrations.
- **pip** (comes with Python)
- **Internet connection** (first run only, to download packages)

---

## Quick Start (Windows)

Open a terminal (PowerShell or Command Prompt) in the project folder, then run these commands **one by one**:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open your browser and go to: **http://127.0.0.1:8000**

---

## Quick Start (Linux / Mac)

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open your browser and go to: **http://127.0.0.1:8000**

---

## What Each Command Does

| Command | What it does |
|---|---|
| `python -m venv venv` | Creates an isolated Python environment |
| `venv\Scripts\activate` | Activates it (Windows) |
| `source venv/bin/activate` | Activates it (Linux/Mac) |
| `pip install -r requirements.txt` | Installs all required packages |
| `python manage.py migrate` | Sets up the database (creates `db.sqlite3`) |
| `python manage.py createsuperuser` | Creates an admin account (you pick username/password) |
| `python manage.py runserver` | Starts the development server |

---

## Pages

| URL | Description |
|---|---|
| http://127.0.0.1:8000 | Home page |
| http://127.0.0.1:8000/events/ | Browse all events |
| http://127.0.0.1:8000/gallery/ | Photo gallery |
| http://127.0.0.1:8000/alerts/ | Announcements |
| http://127.0.0.1:8000/accounts/login/ | Student login |
| http://127.0.0.1:8000/accounts/register/ | Student registration |
| http://127.0.0.1:8000/dashboard/ | Student / Admin dashboard |
| http://127.0.0.1:8000/admin/ | Django admin panel |

---

## Logging In as Admin

1. Run `python manage.py createsuperuser` and set a username and password.
2. Go to http://127.0.0.1:8000/accounts/login/ and log in.
3. You will be redirected to the **Admin Dashboard** automatically.

---

## Stopping the Server

Press **Ctrl + C** in the terminal.

---

## Running Again Later

You do not need to repeat all the steps every time. After the first setup, just do:

**Windows:**
```
venv\Scripts\activate
python manage.py runserver
```

**Linux/Mac:**
```
source venv/bin/activate
python manage.py runserver
```

---

## Troubleshooting

**"python is not recognized"**
→ Python is not installed or not added to PATH. Download from https://www.python.org and check "Add Python to PATH" during install.

**"No module named django"**
→ You forgot to activate the virtual environment. Run `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Linux/Mac) first.

**"near REFERENCES: syntax error" during migrate**
→ You are using Anaconda Python 3.8. Install Python 3.10 from https://www.python.org instead and create a new venv with it.

**Port 8000 already in use**
→ Run on a different port: `python manage.py runserver 8080`

**Uploaded images not showing**
→ A `media/` folder is created automatically. Make sure you are running in DEBUG mode (default for development).

---

## Project Structure

```
CGCEventHub/
├── apps/
│   ├── accounts/       # User registration, login, profiles
│   ├── events/         # Event creation and management
│   ├── registrations/  # Event registration by students
│   ├── gallery/        # Photo gallery
│   ├── alerts/         # Announcements and alerts
│   └── dashboard/      # Student and admin dashboards
├── templates/          # HTML templates
├── static/             # CSS, JS, images
├── media/              # Uploaded files (auto-created)
├── CGCEventHub/        # Project settings and URLs
├── manage.py
└── requirements.txt
```

---

## Tech Stack

- **Backend:** Django 4.2
- **Database:** SQLite (built-in, no setup needed)
- **Frontend:** Bootstrap 5, Bootstrap Icons, AOS animations
- **Static files:** WhiteNoise

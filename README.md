# OpportuNest – Internship and Opportunity Board for Students

Software Design and Architecture mini-project, 2PI 2025/2026, HIDE.

OpportuNest is one platform where students find internships, hackathons and scholarships,
save them, apply and track their applications. Club members publish listings and manage their applicants;
admins review listings, verify club accounts and handle reported listings.

The app follows the **use case diagram v3** and the **class diagram v3** in `docs/diagrams/`.

## How to run the project (Windows)

You need **Python 3.10 or newer** (https://www.python.org/downloads/, tick **"Add python.exe to PATH"** during the
install) and **XAMPP** (for MySQL).

1. Open the **XAMPP Control Panel** and click **Start** next to **MySQL** (it turns green).
2. Open this folder in **VS Code** and open a terminal (**Terminal → New Terminal**).
3. Run these commands one by one:

```
cd backend
py -m pip install -r requirements.txt
py setup_db.py
py app.py
```

- `py -m pip install -r requirements.txt` downloads the 2 libraries (Flask, PyMySQL). Only needed the first time.
- `py setup_db.py` creates the database `opportunest`, the tables and the test data.
  Run it again any time you want to reset the data.
- `py app.py` starts the server. (On macOS / Linux use `python3` instead of `py`.)

4. Open **http://localhost:3000** in your browser.

**Shortcut:** with MySQL started, double-click `backend/reset_database.bat` once (creates the database), then
double-click `backend/start.bat` (installs the libraries, starts the server and opens the browser).

To stop the server, click in the terminal and press **Ctrl + C**.

### Demo accounts

| Role | Email | Password |
|---|---|---|
| Student | student@opportunest.tn | student123 |
| Student | student2@opportunest.tn | student123 |
| Club member (verified) | club@opportunest.tn | club123 |
| Club member (waiting for verification: login refused until the admin verifies it) | club2@opportunest.tn | club123 |
| Admin (admin accounts are only created by the setup script) | admin@opportunest.tn | admin123 |

If MySQL has a password on your PC, put it in `backend/config.py` (`"password": ""`).

## Technologies

| Tier | Technology | Why |
|---|---|---|
| Presentation | HTML, CSS, JavaScript (no framework) | Simple, runs in every browser, nothing to build |
| Business logic | Python + Flask | Python is easy to read and widely taught; Flask makes a REST API in a few lines |
| Data | MySQL / MariaDB (XAMPP) | Free relational database, easy to install, phpMyAdmin to look at the data |

Security: passwords are hashed with **scrypt** (Python `hashlib`), logins use a signed **JWT** token, every route checks
the user's **role**, and all SQL uses `?` placeholders (no SQL injection).

## Architecture: 3-tier, layered

```
Browser (HTML pages + api.js)  →  Flask API: controllers → services → repositories  →  MySQL
     presentation tier                       business logic tier                          data tier
```

## Repository structure

```
opportunest/
├── frontend/           presentation tier: HTML pages, css/style.css, js/api.js, js/auth.js, js/layout.js
├── backend/            business logic tier (Python + Flask)
│   ├── app.py          entry point: builds the layers and attaches the observers
│   ├── config.py       port, database login, JWT secret
│   ├── setup_db.py     creates the database (runs database/schema.sql and seed.sql)
│   ├── requirements.txt  Python libraries: Flask, PyMySQL
│   ├── controllers/    HTTP routes (/api/...), one Flask Blueprint per resource
│   ├── services/       business rules
│   ├── repositories/   SQL queries (persistence layer)
│   ├── models/         Opportunity hierarchy, User and Application rules
│   ├── factories/      Factory Method pattern
│   ├── observers/      Observer pattern
│   ├── db/database.py  Singleton pattern
│   ├── middleware/     login and role checks (@require_auth, @require_role)
│   ├── utils/          password hashing, JWT, errors
│   └── uploads/cvs/    uploaded CV files (created at run time, not in git)
├── database/           data tier: schema.sql, seed.sql
└── docs/diagrams/      UML diagrams v3 (draw.io, Mermaid and SVG sources + PNG)
```

## Design patterns

| Pattern | Type | Where | Problem it solves |
|---|---|---|---|
| **Factory Method** | Creational | `backend/factories/opportunity_factory.py`, `backend/models/opportunity.py` | Create the right kind of opportunity without if/else, so new types can be added without modifying existing code (Open/Closed Principle) |
| **Observer** | Behavioral | `backend/observers/subject.py` (extended by `ApplicationService` and `OpportunityService`), `backend/observers/` | New applicant alert, listing decision and status notification reach all observers (in-app bell, email through the Email Service) automatically, without the services knowing them |
| **Singleton** (bonus) | Creational | `backend/db/database.py` | Only one database connection pool for the whole app, with one global access point |

## Implemented use cases (use case diagram v3)

| Package | Use case | Actor | Status |
|---|---|---|---|
| Account | Register, Log in, Manage profile, Upload CV | User / Student | ✅ |
| Account | Reset password | User | 🕓 planned |
| Browsing | Browse, Filter, View opportunity details, Bookmark, View saved opportunities, Remove bookmark | Student | ✅ |
| Browsing | View recommended opportunities, Report listing | Student | 🕓 planned |
| Applications | Apply to opportunity (profile must be complete), Track applications, Add notes to an application | Student | ✅ |
| Applications | Withdraw application | Student | 🕓 planned |
| Listings | Add listing (internship / hackathon / scholarship), Edit, Resubmit rejected listing, Close, Delete, View my listings | Club Member | ✅ |
| Listings | View listing statistics | Club Member | 🕓 planned |
| Applicant management | View applicants (with CV), Update application status | Club Member | ✅ |
| Applicant management | Export applicants list | Club Member | 🕓 planned |
| Club accounts | Request club account / Verify club account | Club Member / Admin | ✅ |
| Administration | Review listing: Validate / Reject (with a comment), Handle reported listings | Admin | ✅ |
| Administration | Manage users | Admin | 🕓 planned |
| Notifications | Receive new applicant alert, Receive listing decision, Receive status notification (+ Send email notification) | Club Member / Student | ✅ (email simulated in the terminal) |
| Notifications | Receive deadline alert | Student | 🕓 planned |

Rules from the diagram notes: a new listing is **Pending** and hidden until an admin validates it (also for admins);
a rejected listing goes back to its owner with the admin's comment; only the club member who owns a listing sets
the application status (the student only tracks it); club accounts can log in only after an admin verifies them.

## API endpoints

| Method | Route | Who |
|---|---|---|
| POST | /api/auth/register (student, or club account request), /api/auth/login | anyone |
| GET, PUT | /api/users/me | logged in |
| POST, GET | /api/users/me/cv | student |
| GET | /api/opportunities?type=&field=&location=&deadline=&q=, /api/opportunities/:id | logged in |
| GET | /api/opportunities/mine | club member, admin |
| POST, PUT, DELETE | /api/opportunities(/:id) | club member, admin (owner) |
| POST | /api/opportunities/:id/close | owner |
| GET | /api/opportunities/:id/applicants | owner |
| GET | /api/opportunities/pending | admin |
| POST | /api/opportunities/:id/validate, /api/opportunities/:id/reject {comment} | admin |
| GET, POST, DELETE | /api/bookmarks(/:opportunityId) | student |
| GET, POST | /api/applications (track, apply {opportunityId, message}) | student |
| POST | /api/applications/:id/notes {text} | student |
| PATCH | /api/applications/:id/status {status} | owner of the listing |
| GET | /api/applications/:id/cv | owner of the listing |
| GET, POST | /api/admin/club-requests, /api/admin/club-requests/:id/verify | admin |
| GET, POST | /api/admin/reports, /api/admin/reports/:id/handle {action, comment} | admin |
| GET, POST | /api/notifications, /api/notifications/read | logged in |

## Team

| Member | Scrum role |
|---|---|
| Wajih Romdhani | Product Owner |
| Mouadh Khmiri | Scrum Master |
| Ibrahim ben Amira | Developer (backend) |
| Ahmed Aziz ben Romdhane | Developer (backend) |
| Anas Ghodhbani | Developer (frontend) |
| Ahmed Aziz Abed | Developer (database, testing) |

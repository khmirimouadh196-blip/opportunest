# OpportuNest – Internship and Opportunity Board for Students

Software Design and Architecture mini-project, 2PI 2025/2026, HIDE.

OpportuNest is one platform where students find internships, hackathons and scholarships,
save them, apply and follow their applications. Verified club members publish listings and manage applicants;
admins review listings, handle reports, verify club accounts and manage users.

## How to run the project (Windows)

You need **Node.js** and **XAMPP** (for MySQL).

1. Open the **XAMPP Control Panel** and click **Start** next to **MySQL** (it turns green).
2. Open this folder in **VS Code** and open a terminal (**Terminal → New Terminal**).
3. Run these commands one by one:

```
cd backend
npm install
npm run setup
npm start
```

- `npm install` downloads the 2 libraries (express, mysql2). Only needed the first time.
- `npm run setup` creates the database `opportunest`, the tables and the test data.
  Run it again any time you want to reset the data.
- `npm start` starts the server.

4. Open **http://localhost:3000** in your browser.

To stop the server, click in the terminal and press **Ctrl + C**.

### Demo accounts

| Role | Email | Password |
|---|---|---|
| Student | student@opportunest.tn | student123 |
| Club member | club@opportunest.tn | club123 |
| Admin | admin@opportunest.tn | admin123 |
| Club member waiting for verification (cannot log in yet) | newclub@opportunest.tn | club123 |

If MySQL has a password on your PC, put it in `backend/config.js` (`password: ''`).

## Technologies

| Tier | Technology | Why |
|---|---|---|
| Presentation | HTML, CSS, JavaScript (no framework) | Simple, runs in every browser, nothing to build |
| Business logic | Node.js + Express | One language (JavaScript) for the whole project; Express makes a REST API in a few lines |
| Data | MySQL / MariaDB (XAMPP) | Free relational database, easy to install, phpMyAdmin to look at the data |

Security: passwords are hashed with **scrypt**, logins use a signed **JWT** token, every route checks
the user's **role**, and all SQL uses `?` placeholders (no SQL injection).

## Architecture: 3-tier, layered

```
Browser (HTML pages + api.js)  →  Express API: controllers → services → repositories  →  MySQL
     presentation tier                       business logic tier                          data tier
```

## Repository structure

```
opportunest/
├── frontend/           presentation tier: HTML pages, css/style.css, js/api.js, js/auth.js, js/layout.js
├── backend/            business logic tier
│   ├── server.js       entry point: builds the layers and attaches the observers
│   ├── controllers/    HTTP routes (/api/...)
│   ├── services/       business rules
│   ├── repositories/   SQL queries (persistence layer)
│   ├── models/         Opportunity, Internship, Hackathon, Scholarship
│   ├── factories/      Factory Method pattern
│   ├── observers/      Observer pattern (Subject, NotificationObserver, InAppNotifier, EmailNotifier)
│   ├── uploads/cv/     uploaded CVs (PDF, never committed to git)
│   ├── db/Database.js  Singleton pattern
│   ├── middleware/     login and role checks
│   └── utils/          password hashing, JWT, errors
├── database/           data tier: schema.sql, seed.sql
└── docs/diagrams/      UML diagrams (draw.io files)
```

## Design patterns

| Pattern | Type | Where | Problem it solves |
|---|---|---|---|
| **Factory Method** | Creational | `backend/factories/OpportunityFactory.js`, `backend/models/Opportunity.js` | Create the right kind of opportunity without if/else, so new types can be added without modifying existing code (Open/Closed Principle) |
| **Observer** | Behavioral | `backend/observers/Subject.js`; `ApplicationService` and `AdminService` extend it; `backend/observers/` | When something happens (new applicant, status change, listing reviewed, club verified, listing closed after a report), all observers (in-app notification, email) are notified automatically, without the service knowing them |
| **Singleton** (bonus) | Creational | `backend/db/Database.js` | Only one database connection pool for the whole app, with one global access point |

## Implemented features

| # | Functional requirement | Status |
|---|---|---|
| FR1 | Student account and profile (field, level, up to 5 interests, CV upload as PDF ≤ 2 MB); club account request with verification by an admin | ✅ Implemented |
| FR2 | Browse and filter opportunities (type, field, location, deadline, keyword); view details; report a listing | ✅ Implemented |
| FR3 | Bookmark opportunities | ✅ Implemented |
| FR4 | Apply to an opportunity (profile must be complete), follow the status, add personal notes, withdraw | ✅ Implemented |
| FR5 | Club member: add, edit (resubmit), close, delete listings; view applicants and their CV; set status INTERVIEW / ACCEPTED / REJECTED | ✅ Implemented |
| FR6 | Admin: validate or reject listings (comment required to reject), handle reports, verify club accounts, block / unblock users | ✅ Implemented |
| FR7 | Notifications | ⚠️ Partly: in-app notifications for every event above; emails are simulated (printed in the terminal); automatic deadline reminders are future work |

Statuses — listing: `PENDING → VALIDATED / REJECTED`, `VALIDATED → CLOSED`, an edit sends it back to `PENDING`.
Application: `APPLIED → INTERVIEW → ACCEPTED / REJECTED`, or `WITHDRAWN` by the student while still active.

Planned (in the diagrams, not built): reset password, recommended opportunities, listing statistics,
export of the applicant list, deadline reminders.

## API endpoints

| Method | Route | Who |
|---|---|---|
| POST | /api/auth/register (student), /api/auth/request-club, /api/auth/login | anyone |
| GET, PUT | /api/users/me | logged in |
| GET, PUT | /api/cv · GET /api/cv/file | student |
| GET | /api/opportunities?type=&field=&location=&deadline=&q= · /api/opportunities/:id | logged in |
| GET | /api/opportunities/mine | club member |
| POST, PUT, DELETE | /api/opportunities(/:id) · PATCH /api/opportunities/:id/close | club member (owner) |
| GET | /api/opportunities/:id/applicants | club member (owner) |
| POST | /api/opportunities/:id/reports | student |
| GET, POST | /api/applications · PATCH /api/applications/:id/withdraw · GET, POST /api/applications/:id/notes | student |
| PATCH | /api/applications/:id/status · GET /api/applications/:id/cv | club member (owner) |
| GET, PATCH | /api/admin/listings/pending · /api/admin/listings/:id/review | admin |
| GET, PATCH | /api/admin/reports · /api/admin/reports/:id | admin |
| GET, PATCH | /api/admin/clubs/pending · /api/admin/clubs/:id/verify | admin |
| GET, PATCH | /api/admin/users · /api/admin/users/:id/block | admin |
| GET, POST | /api/bookmarks · DELETE /api/bookmarks/:opportunityId | student |
| GET, POST | /api/notifications, /api/notifications/read | logged in |

A blocked account, or a club account not verified yet, cannot log in, and its old token stops working.

## Team

| Member | Scrum role |
|---|---|
| Wajih Romdhani | Product Owner |
| Mouadh Khmiri | Scrum Master |
| Ibrahim ben Amira | Developer (backend) |
| Ahmed Aziz ben Romdhane | Developer (backend) |
| Anas Ghodhbani | Developer (frontend) |
| Ahmed Aziz Abed | Developer (database, testing) |

# OpportuNest – Internship and Opportunity Board for Students

Software Design and Architecture mini-project, 2PI 2025/2026, HIDE.

OpportuNest is one platform where students find internships, hackathons and scholarships,
save them, and track their applications. Club members publish listings and admins validate them.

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
│   ├── observers/      Observer pattern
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
| **Observer** | Behavioral | `backend/services/ApplicationService.js` (Subject), `backend/observers/` | When an application status changes, all observers (in-app notification, email) are notified automatically, without the service knowing them |
| **Singleton** (bonus) | Creational | `backend/db/Database.js` | Only one database connection pool for the whole app, with one global access point |

## Implemented features

| # | Functional requirement | Status |
|---|---|---|
| FR1 | Create an account and a profile (field, level, interests) | ✅ Implemented |
| FR2 | Browse and filter opportunities (type, field, location, deadline, keyword) | ✅ Implemented |
| FR3 | Bookmark opportunities | ✅ Implemented |
| FR4 | Track applications (to apply, applied, interview, accepted, rejected) | ✅ Implemented |
| FR5 | Admin or club member: add, edit, delete listings | ✅ Implemented |
| FR6 | Admin: validate listings | ✅ Implemented — manage users: ❌ not implemented |
| FR7 | Receive deadline alerts by email or notification | ⚠️ Partly: in-app notifications on status change; emails are simulated (printed in the terminal); automatic deadline reminders are future work |

## API endpoints

| Method | Route | Who |
|---|---|---|
| POST | /api/auth/register, /api/auth/login | anyone |
| GET, PUT | /api/users/me | logged in |
| GET | /api/opportunities?type=&field=&location=&deadline=&q= | logged in |
| GET | /api/opportunities/:id | logged in |
| GET | /api/opportunities/mine | club member, admin |
| POST, PUT, DELETE | /api/opportunities(/:id) | club member, admin |
| GET | /api/opportunities/pending | admin |
| PATCH | /api/opportunities/:id/status | admin |
| GET, POST, DELETE | /api/bookmarks(/:opportunityId) | student |
| GET, POST, PATCH, DELETE | /api/applications(/:id) | student |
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

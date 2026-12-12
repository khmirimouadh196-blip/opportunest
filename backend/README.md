# Backend – business logic tier

Node.js + Express REST API. See the main README for how to run it.

Layers (each one only calls the next one):

1. `controllers/` – receive HTTP requests, check login/role, call a service
2. `services/` – business rules (validation, who can do what, statuses)
3. `repositories/` – SQL queries, through the `Database` Singleton
4. MySQL database

Design patterns:
- Factory Method: `factories/OpportunityFactory.js` + `models/Opportunity.js`, used in `services/OpportunityService.js`
- Observer: `observers/Subject.js` (Subject base class), extended by `services/ApplicationService.js` and `services/AdminService.js`; `observers/NotificationObserver.js` (interface), `InAppNotifier`, `EmailNotifier`; observers are attached in `server.js`
- Singleton: `db/Database.js`

Uploaded CVs are saved in `uploads/cv/` (PDF only, 2 MB maximum). This folder is ignored by git.

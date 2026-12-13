# Backend – business logic tier

Node.js + Express REST API. See the main README for how to run it.

Layers (each one only calls the next one):

1. `controllers/` – receive HTTP requests, check login/role, call a service
   (auth, cv, opportunity, bookmark, application, admin, notification)
2. `services/` – business rules (validation, who can do what, statuses)
3. `repositories/` – SQL queries, through the `Database` Singleton
4. MySQL database

`models/` holds the domain rules of the class diagram: `Opportunity` hierarchy (Factory Method products),
`User` (interests [0..5], isProfileComplete) and `Application` (allowed status changes).

Design patterns:
- Factory Method: `factories/OpportunityFactory.js` + `models/Opportunity.js`, used in `services/OpportunityService.js`
- Observer: `observers/Subject.js` is extended by `ApplicationService` and `OpportunityService`;
  `observers/NotificationObserver.js` is the interface, `InAppNotifier` (bell) and `EmailNotifier` (Email Service, simulated)
  are attached in `server.js`
- Singleton: `db/Database.js`

Uploaded CVs are saved in `backend/uploads/cvs/` (not in git).

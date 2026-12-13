# Backend – business logic tier (Python + Flask)

Python + Flask REST API with MySQL (PyMySQL). See the main README for how to run it:

```
py -m pip install -r requirements.txt
py setup_db.py
py app.py
```

Layers (each one only calls the next one):

1. `controllers/` – Flask Blueprints: receive HTTP requests, check login/role (`middleware/auth.py`), call a service
   (auth, cv, opportunity, bookmark, application, admin, notification)
2. `services/` – business rules (validation, who can do what, statuses)
3. `repositories/` – SQL queries with `%s` placeholders, through the `Database` Singleton
4. MySQL database

`app.py` is the composition root: it creates the repositories, services and controllers (dependency injection),
attaches the observers, serves `frontend/` and turns every error into a JSON `{"error": "..."}`.

`models/` holds the domain rules of the class diagram: the `Opportunity` hierarchy (Factory Method products,
abstract class with `abc.ABC`), `user.py` (interests [0..5], is_profile_complete) and `application.py`
(allowed status changes).

Design patterns:
- Factory Method: `factories/opportunity_factory.py` + `models/opportunity.py`, used in `services/opportunity_service.py`
- Observer: `observers/subject.py` is extended by `ApplicationService` and `OpportunityService`;
  `observers/notification_observer.py` is the interface, `InAppNotifier` (bell) and `EmailNotifier`
  (Email Service, simulated) are attached in `app.py`
- Singleton: `db/database.py` (one instance, a pool of up to 10 MySQL connections)

Passwords use scrypt with the same settings as before, so the hashes in `database/seed.sql` still work.
Uploaded CVs are saved in `backend/uploads/cvs/` (not in git).

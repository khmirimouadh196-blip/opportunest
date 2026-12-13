# OpportuNest – Project Report

Software Design and Architecture mini-project · HIDE · Dec 13, 2026

## 1. Introduction

OpportuNest is one web platform where engineering students find internships, hackathons and scholarships, save them, apply and follow every application. Club members publish listings and manage their applicants; admins review listings, verify club accounts and handle reported listings.

### 1.1 Problem

- Opportunities are scattered across Facebook groups, club pages, emails and company sites, so students miss many of them.
- Deadlines pass unnoticed, because no single place shows all the dates.
- Students track applications in notes or spreadsheets, or not at all.
- Clubs have no simple way to publish an offer, collect applicants and answer them.
- Nobody checks whether a published offer is real or still valid.

### 1.2 Target users

| User | Role in the system |
| --- | --- |
| Student | Browses and filters opportunities, saves them, applies, tracks applications, uploads a CV |
| Club member | Requests a club account, publishes internships, hackathons and scholarships, views applicants and updates their status |
| Admin | Validates or rejects listings, verifies club accounts, handles reported listings (inherits all club member rights) |
| Email Service | External system that delivers the email copy of every notification |

### 1.3 Objectives

1. Gather all student opportunities in one searchable catalogue, filtered by type, field, location, deadline and keyword.
2. Let students apply in one click and follow each application from *Applied* to *Accepted* or *Rejected*.
3. Give clubs a tool to publish listings, see applicants with their CV and answer them.
4. Guarantee quality: every listing is checked by an admin before students can see it, and club accounts are verified.
5. Keep every user informed through in-app notifications and emails.
6. Apply the course concepts end to end: requirements, UML design, a justified architecture and at least two design patterns.

## 2. Development methodology: Scrum

The team chose **Scrum**, an Agile framework, because the requirements changed during the project (the use case diagram went through three versions and the backend moved from Node.js to Python), and Scrum is built to absorb change in short, reviewed iterations.

### 2.1 Why Scrum and not Waterfall

| Criterion | Waterfall | Scrum (chosen) |
| --- | --- | --- |
| Changing requirements | Costly: requirements are frozen at the start | Expected: the backlog is re-prioritised every sprint |
| Working software | Only at the end | A usable increment at the end of each sprint |
| Feedback | Late, after testing | At every Sprint Review |
| Team of 6 students | Long phases, one person blocked waits for another | Small daily tasks, everyone works in parallel |
| Risk | Problems appear late | Problems appear in the first sprints |

### 2.2 Scrum roles in the team

| Member | Scrum role |
| --- | --- |
| Wajih Romdhani | Product Owner: writes and orders the Product Backlog |
| Mouadh Khmiri | Scrum Master: organises the events, removes blockers |
| Ibrahim ben Amira | Developer (backend) |
| Ahmed Aziz ben Romdhane | Developer (backend) |
| Anas Ghodhbani | Developer (frontend) |
| Ahmed Aziz Abed | Developer (database, testing) |

### 2.3 How Scrum is applied

- **Product Backlog:** the functional requirements (section 3) written as user stories, for example *"As a student, I want to filter opportunities by deadline so that I apply in time"*.
- **Sprints:** short iterations, each ending with a working increment.
  1. Sprint 1: topic, requirements, use case and class diagrams.
  2. Sprint 2: architecture (3-tier, layered), database schema, login and browsing.
  3. Sprint 3: listings (Factory Method), applications and notifications (Observer), admin review.
  4. Sprint 4: use cases v3 (CV, club verification, reports), Python backend, tests, report and presentation.
- **Events:** Sprint Planning (choose stories), Daily Scrum (15 minutes: done, next, blockers), Sprint Review (demo of the increment), Sprint Retrospective (what to improve).
- **Artifacts:** Product Backlog, Sprint Backlog, and the Increment, kept in the GitHub repository with one branch and pull request per feature.
- **Definition of Done:** the feature works in the browser for the right roles, follows the layered architecture, and its diagrams are updated.

## 3. Requirements

The system has 12 functional requirements, grouped by the packages of the use case diagram, and 8 non-functional requirements.

### 3.1 Functional requirements

| # | Requirement | Actor |
| --- | --- | --- |
| FR1 | Create an account (student) or request a club account (club member, verified by an admin); log in; manage the profile (field, level, up to 5 interests) | User |
| FR2 | Upload a CV (PDF or Word, 2 MB max) | Student |
| FR3 | Browse opportunities and filter them by type, field, location, deadline and keyword; view details | Student |
| FR4 | Bookmark opportunities, view saved ones, remove a bookmark | Student |
| FR5 | Apply to an opportunity with an optional message (profile must be complete) | Student |
| FR6 | Track applications and add personal notes to each one | Student |
| FR7 | Add internships, hackathons and scholarships; edit, close, delete them; resubmit a rejected listing | Club member |
| FR8 | View the applicants of a listing (profile, message, CV) and update each application status | Club member |
| FR9 | Review listings: validate, or reject with a comment | Admin |
| FR10 | Verify club accounts; handle reported listings | Admin |
| FR11 | Receive notifications (new applicant, listing decision, status change), in the app and by email | All |
| FR12 | Report a listing, reset password, withdraw an application, recommendations, statistics, export, manage users, deadline alerts | Planned |

### 3.2 Non-functional requirements

| # | Category | Requirement | How it is met |
| --- | --- | --- | --- |
| NFR1 | Security | Passwords are never stored in clear text | scrypt hash with a random salt per user |
| NFR2 | Security | Only logged-in users with the right role can use each feature | Signed JWT token (8 hours) + role check on every API route |
| NFR3 | Security | No SQL injection, no XSS | SQL with placeholders only; all text escaped before display |
| NFR4 | Usability | Simple pages that work on a laptop or a phone | Clean responsive CSS, clear messages, demo accounts on the login page |
| NFR5 | Performance | Search answers in under 1 second for the demo data | Indexed primary and foreign keys, one SQL query per search, connection pool |
| NFR6 | Maintainability | Adding a new opportunity type or notification channel changes no existing class | Factory Method and Observer patterns (Open/Closed Principle) |
| NFR7 | Portability | Runs on any Windows, macOS or Linux PC | Python + Flask + MySQL (XAMPP), no build step |
| NFR8 | Data integrity | No duplicate bookmarks or applications, no orphan data | UNIQUE keys and foreign keys with ON DELETE CASCADE |

## 4. Object-oriented design

The design is described by a use case diagram (version 3), a class diagram of the core domain and four sequence diagrams. All diagrams are in `docs/diagrams/` and match the code.

### 4.1 Use case diagram

Four actors use the system and one external system receives its emails.

- **User** is the abstract parent actor: Register, Log in, Manage profile (+ Upload CV as an «extend»), Reset password (planned).
- **Student**, **Club Member** and **Admin** inherit User. Admin also inherits Club Member, so an admin can publish listings too.
- **Email Service** is an external actor linked to *Send email notification*.

Key modelling decisions:

- **Generalization of use cases:** *Add internship*, *Add hackathon* and *Add scholarship* specialise *Add listing*; *Validate listing* and *Reject listing* specialise *Review listing*; the four *Receive …* use cases specialise the abstract *Receive notifications*.
- **«include»:** every notification, *Update application status*, *Validate listing* and *Reject listing* include *Send email notification*, the shared delivery step.
- **«extend» with conditions:** *Resubmit rejected listing* extends *Edit listing* [listing rejected]; *Handle reported listings* extends *Review listing* [listing reported]; *Report listing* extends *View opportunity details* [outdated or suspicious].
- **Log in is a precondition**, not an «include», because almost every use case would need it.
- Use cases are grouped in packages (Browsing, Account, Listings, Applications, Applicant management, Club accounts, Notifications, Administration), and planned ones are drawn dashed.

### 4.2 Class diagram (core domain model)

- **User** is abstract, with a `{disjoint}{complete}` generalization into **Student**, **ClubMember** and **Admin** (Admin is a ClubMember). `accountStatus` uses the enumeration **AccountStatus** (PENDING_VERIFICATION, ACTIVE, BLOCKED); `/isActive` is derived.
- **Opportunity** is abstract, with a `{disjoint}{incomplete}` generalization into **Internship**, **Hackathon** and **Scholarship**: incomplete because new types can be added. `getType()` is abstract; `/isExpired`, `/daysLeft` and `/applicantCount` are derived attributes.
- **Application** and **Bookmark** are **association classes** on the two Student–Opportunity associations (*applies to*, *bookmarks*): they carry the data of the link (status, message, dates).
- **Composition:** a Student has 0..1 **CV**, an Application has 0..* **Note**s; deleting the whole deletes the parts.
- **ClubMember 1 — 0..* Opportunity** (*publishes*), and a reflexive *verifies* association: a club member is verified by 0..1 admin.
- **OpportunityType** is a «Metaclass»: Internship, Hackathon and Scholarship are its instances.
- Four enumerations type the statuses: Role, AccountStatus, ListingStatus (PENDING, VALIDATED, REJECTED, CLOSED) and ApplicationStatus (APPLIED, INTERVIEW, ACCEPTED, REJECTED, WITHDRAWN).

In the database, each hierarchy is stored in one table (single-table inheritance): `users.role` and `opportunities.type` say which subclass a row is.

### 4.3 Sequence diagrams

| Diagram | Scenario | What it shows |
| --- | --- | --- |
| 3 · Log in | A user logs in | Layer by layer call (page → AuthController → AuthService → UserRepository → MySQL) and the `alt` fragment: wrong password (401), club not verified or account blocked (403), success (JWT token) |
| 4 · Browse, filter, bookmark | A student filters, then saves an opportunity | The filtered SQL query, then `is_visible_to_students()` before the bookmark is saved |
| 5 · Update status (Observer) | A club member moves an application to INTERVIEW | Owner and status checks, then `notify_observers()` and the `loop` over InAppNotifier and EmailNotifier |
| 6 · Add listing (Factory Method) | A club member publishes a hackathon | `_factory_for(type)` picks HackathonFactory, `publish()` creates and validates the product, the listing is saved as PENDING, then reviewed by the admin |

## 5. Software architecture

OpportuNest uses a **3-tier client–server architecture whose middle tier is layered** (controllers → services → repositories). The browser never talks to the database: it calls a REST API, and only the API runs SQL.

### 5.1 The tiers and the layers

| Tier | Runs on | Content | Layers inside |
| --- | --- | --- | --- |
| 1 · Presentation | Web browser | 7 HTML pages, CSS, `api.js`, `auth.js`, `layout.js` | UI pages |
| 2 · Business logic | Python + Flask, port 3000 | REST API `/api/...` | Controllers (HTTP + role checks) → Services (business rules) → Repositories (SQL) |
| 3 · Data | MySQL / MariaDB (XAMPP), port 3306 | Database `opportunest`, 9 tables | — |

Each layer only calls the layer just below it (closed layers). Example: to bookmark an opportunity, `opportunities.html` calls `POST /api/bookmarks` → `bookmark_controller` checks the login and the STUDENT role → `BookmarkService.add()` checks the listing is visible → `BookmarkRepository.insert()` runs `INSERT IGNORE INTO bookmarks`.

### 5.2 Why this style fits the project

| Requirement or constraint | How 3-tier + layers answers it |
| --- | --- |
| Security (NFR1–3) | The database is reachable only from the server; every route checks the JWT and the role in one place (middleware) |
| Several kinds of users on different devices | A thin browser client: nothing to install, one server for everyone |
| Maintainability (NFR6) | Separation of concerns: a business rule changes in `services/` only, SQL in `repositories/` only |
| Team of 6 working in parallel | Frontend, backend and database developers each own one tier |
| Change of technology | Proven in practice: the backend moved from Node.js to Python without touching the pages or the database |
| Small student project | Simpler than microservices or SOA: one server, one database, no network between services, easy to run with XAMPP |

Alternatives considered: **microservices** and **SOA** were rejected as too heavy for the size of the project (many services to deploy, distributed data); a **2-tier** design (browser straight to the database) was rejected because it is insecure.

The cost of this choice: two programs to start (MySQL and the API) and one extra network hop per request, which is negligible for this app.

### 5.3 Component diagram

The component diagram shows the three tiers as frames:

- **Presentation:** UI Pages, `layout.js` (navbar and notification bell), `auth.js` (stores the JWT) and `api.js` (ApiClient that adds the token to every request).
- **Business logic:** `app.py` (composition root that wires all objects), then one row per resource: Controller → Service → Repository (Auth, CV, Opportunity, Bookmark, Application, Admin, Notification). OpportunityService contains the OpportunityFactory component.
- **Shared components:** `utils/` (JWT, scrypt passwords, AppError), `middleware/auth.py` (`@require_auth`, `@require_role`), Observers (InAppNotifier, EmailNotifier) and `db/database.py` (Singleton).
- **Interfaces:** the UI and the API are connected by two assembly connectors (HTTP pages and REST `/api/*` JSON); the two Subjects require the `NotificationObserver.update()` interface that the Observers component provides; `db/database.py` connects to MySQL through an SQL port on TCP 3306.

### 5.4 Deployment diagram

- **User PC / phone** («device») → web browser («executionEnvironment») with the HTML pages, the JS files and `localStorage` (token).
- **Application server** → Python 3 runtime with `app.py`, the backend modules, the Python packages (Flask, PyMySQL), `config.py`, the static `frontend/` files and the `uploads/cvs/` storage.
- **Database server** → MySQL / MariaDB with the `opportunest` schema, created by `schema.sql` + `seed.sql`.
- **Communication paths:** HTTP on port 3000 (0..* browsers to 1 server) and TCP/IP on port 3306 (SQL via PyMySQL).

For the demo, the three nodes are the same Windows laptop. Because the tiers only talk over the network, each node can move to its own machine by changing `config.py`.

### 5.5 Additional architecture diagrams

The package diagram shows how the backend is split into packages and which depends on which; the N-layer and 3-tier diagrams show the chosen style; the activity and state machine diagrams describe the process view; the 4+1 view model maps every diagram to its view.

## 6. Technologies

The stack is HTML/CSS/JavaScript in the browser, Python 3 with Flask for the API, and MySQL for the data: free tools that every team member can install on Windows in a few minutes.

| Tier / need | Technology | Why it was chosen |
| --- | --- | --- |
| Presentation | HTML5, CSS3, JavaScript (no framework) | Runs in every browser with nothing to build; the team already knows it; `fetch()` is enough to call a REST API |
| Business logic language | Python 3.10+ | Easy to read and widely taught; classes, abstract classes (`abc`) and decorators make the patterns and the role checks clear |
| Web framework | Flask 3 | A REST API in a few lines; Blueprints map one-to-one to our controllers; serves the frontend files too |
| Database | MySQL / MariaDB (XAMPP) | Free relational database; foreign keys and UNIQUE keys enforce the class diagram; phpMyAdmin to inspect data |
| Database driver | PyMySQL | Pure Python, installs with pip on any PC, safe `%s` placeholders |
| Security | `hashlib.scrypt`, a hand-written JWT (HMAC-SHA256) | Built into Python, no extra library; strong password hashing and signed, expiring login tokens |
| UML and architecture diagrams | draw.io, Mermaid, a Python SVG script | draw.io for the use case and class diagrams, Mermaid text files for sequence diagrams, `make_diagrams.py` for the architecture diagrams, so diagrams are versioned with the code |
| Version control and teamwork | Git + GitHub (branches, pull requests), GitHub Desktop | Every feature is reviewed in a pull request; history keeps old versions |
| Editor | Visual Studio Code | Free, with Python and draw.io extensions |

Only two libraries are installed (`requirements.txt`: Flask, PyMySQL); everything else comes with Python.

## 7. Implemented functionalities

FR1 to FR11 are implemented and work end to end; the use cases of FR12 are designed (dashed in the use case diagram) but not built. Emails are simulated: the Email Service prints each email in the server terminal.

| Requirement | Use cases implemented | Page | API routes | Status |
| --- | --- | --- | --- | --- |
| FR1 | Register, Request club account, Log in, Manage profile | `index.html`, `profile.html` | `/api/auth/register`, `/api/auth/login`, `/api/users/me` | Implemented |
| FR2 | Upload CV | `profile.html` | `/api/users/me/cv` | Implemented |
| FR3 | Browse, Filter, View opportunity details | `opportunities.html` | `GET /api/opportunities`, `/api/opportunities/:id` | Implemented |
| FR4 | Bookmark, View saved opportunities, Remove bookmark | `opportunities.html`, `bookmarks.html` | `/api/bookmarks` | Implemented |
| FR5 | Apply to opportunity (+ message, profile check) | `opportunities.html` | `POST /api/applications` | Implemented |
| FR6 | Track applications, Add notes | `applications.html` | `GET /api/applications`, `/api/applications/:id/notes` | Implemented |
| FR7 | Add / Edit / Close / Delete listing, Resubmit rejected listing, View my listings | `manage.html` | `/api/opportunities`, `/api/opportunities/:id/close`, `/api/opportunities/mine` | Implemented |
| FR8 | View applicants (+ CV), Update application status | `manage.html` | `/api/opportunities/:id/applicants`, `/api/applications/:id/status`, `/api/applications/:id/cv` | Implemented |
| FR9 | Review listing: Validate, Reject with comment | `admin.html` | `/api/opportunities/pending`, `/validate`, `/reject` | Implemented |
| FR10 | Verify club account, Handle reported listings | `admin.html` | `/api/admin/club-requests`, `/api/admin/reports` | Implemented |
| FR11 | Receive new applicant alert, listing decision, status notification; Send email notification | bell on every page | `/api/notifications` | Implemented (email simulated) |
| FR12 | Report listing, Reset password, Withdraw, Recommendations, Statistics, Export, Manage users, Deadline alerts | — | — | Planned |

Business rules taken from the diagram notes and enforced by the services:

- A new listing is **Pending** and hidden from students until an admin validates it.
- A rejected listing goes back to its owner with the admin's comment; editing it sends it back to the admin.
- Only the club member who owns a listing can see its applicants and change their status; the student only follows it.
- A student can apply only with a complete profile (field and level), once per listing, and only to a validated listing whose deadline has not passed.
- A club account can log in only after an admin verifies it; admin accounts are created only by the setup script.

## 8. Design patterns

Three GoF patterns are implemented: **Factory Method** (creational) and **Observer** (behavioral) as the two required patterns, plus **Singleton** (creational) as a bonus.

| Pattern | Type | Problem solved | Classes involved |
| --- | --- | --- | --- |
| Factory Method | Creational | Create the right kind of opportunity without if/else on the type | `OpportunityFactory` (Creator), `InternshipFactory`, `HackathonFactory`, `ScholarshipFactory` (Concrete Creators), `Opportunity` (Product), `Internship`, `Hackathon`, `Scholarship` (Concrete Products), `OpportunityService` (client) |
| Observer | Behavioral | Notify users (bell + email) when something happens, without coupling the services to the notification channels | `Subject`, `ApplicationService` and `OpportunityService` (Concrete Subjects), `NotificationObserver` (Observer interface), `InAppNotifier`, `EmailNotifier` (Concrete Observers) |
| Singleton | Creational | Share one database connection pool across all repositories | `Database` |

### 8.1 Factory Method

**Problem.** The app creates three kinds of opportunities, each with its own fields and validation rules: an internship lasts 1 to 12 months, a hackathon must happen after its registration deadline, a scholarship amount cannot be negative. A single function with `if type == ...` would grow with each new type and break the **Open/Closed Principle**.

**Why this pattern.** Factory Method lets a subclass decide which product to instantiate, while the shared creation steps (create, then validate) stay in one place. To add a new type, such as *Training*, we **add** a `Training` class and a `TrainingFactory`; no existing class changes.

**Structure in the code** (`backend/factories/opportunity_factory.py`):

```python
class OpportunityFactory(ABC):            # Creator (abstract)
    @abstractmethod
    def create_opportunity(self, data):   # THE factory method
        ...

    def publish(self, data):              # shared logic that uses the factory method
        opportunity = self.create_opportunity(data)  # 1. the subclass creates the product
        opportunity.validate()            # 2. the product checks its own data
        return opportunity

class HackathonFactory(OpportunityFactory):  # Concrete Creator
    def create_opportunity(self, data):
        return Hackathon(data)
```

The products (`backend/models/opportunity.py`) share an abstract base class; each one redefines `get_type()` and adds its own rule to `validate()`:

```python
class Opportunity(ABC):                   # Product (abstract)
    @abstractmethod
    def get_type(self): ...

class Hackathon(Opportunity):             # Concrete Product
    def get_type(self):
        return "HACKATHON"

    def validate(self):
        super().validate()                # common rules: title, organization, deadline
        event = _parse_date(self.event_date) if self.event_date else None
        if event and event < _parse_date(self.deadline):
            raise AppError(400, "The hackathon must happen after the registration deadline")
```

The client (`backend/services/opportunity_service.py`) only picks a factory from a dictionary and calls `publish()`:

```python
self.factories = {"INTERNSHIP": InternshipFactory(),
                  "HACKATHON": HackathonFactory(),
                  "SCHOLARSHIP": ScholarshipFactory()}

def create(self, type_, data, user):      # Add listing
    opportunity = self._factory_for(type_).publish(data)
    new_id = self.repo.insert(opportunity.to_row(), "PENDING", user["id"])
```

**How it respects the pattern.** The Creator declares the factory method as abstract (`@abstractmethod`), so it cannot be instantiated; each Concrete Creator overrides only that method; the template step `publish()` works with the abstract `Opportunity` and never names a concrete class. This follows the CarFactory example of the course (`deliverCar()` ↔ `publish()`).

### 8.2 Observer

**Problem.** Many use cases end with a notification: a club member receives a *new applicant alert*, a club member receives a *listing decision*, a student receives a *status notification*, and each one also sends an email. If `ApplicationService` and `OpportunityService` called the bell code and the email code directly, they would be tightly coupled to them, and adding a channel (SMS, for example) would mean changing every service.

**Why this pattern.** Observer defines a one-to-many dependency: when a subject changes state, all its observers are notified automatically. The services only say *something happened*; the observers decide what to do.

**Structure in the code.** The Subject (`backend/observers/subject.py`):

```python
class Subject:
    def __init__(self):
        self._observers = []

    def attach(self, observer):
        self._observers.append(observer)

    def detach(self, observer):
        self._observers = [o for o in self._observers if o is not observer]

    def notify_observers(self, event):    # event = {"user_id", "email", "message"}
        for observer in self._observers:
            observer.update(event)
```

The Observer interface and the two Concrete Observers:

```python
class NotificationObserver(ABC):          # Observer interface
    @abstractmethod
    def update(self, event): ...

class InAppNotifier(NotificationObserver):   # saves a notification for the bell
    def update(self, event):
        self.notification_repository.create(event["user_id"], event["message"][:255])

class EmailNotifier(NotificationObserver):   # Email Service (simulated)
    def update(self, event):
        print(f"[Email Service] (simulated) To: {event['email']} | {event['message']}")
```

A Concrete Subject changes state, then notifies (`backend/services/application_service.py`):

```python
class ApplicationService(Subject):
    def update_status(self, application_id, user, status):  # Update application status
        ...                                                  # owner check + allowed transition
        self.applications.update_status(application_id, status)
        self.notify_observers({"user_id": application["student_id"],
                               "email": application["email"],
                               "message": f'Your application for "{application["title"]}" is now {status}.'})
```

The observers are attached once, in the composition root (`backend/app.py`):

```python
in_app = InAppNotifier(notification_repo)
email = EmailNotifier()
for subject in (application_service, opportunity_service):
    subject.attach(in_app)
    subject.attach(email)
```

**How it respects the pattern.** The subjects know observers only through the `NotificationObserver` interface; observers can be attached or detached at run time; adding an SMS channel means one new class and one `attach()` line, with no change to any service. It follows the IndeedPortal / JobSeeker example of the course.

### 8.3 Singleton (bonus)

**Problem.** Eight repositories need the database. If each opened its own connections, resources would be wasted and access would be hard to control.

**Solution** (`backend/db/database.py`): one instance kept in a class attribute, a protected constructor and one global access point. The instance holds a pool of up to 10 reusable MySQL connections.

```python
class Database:
    _instance = None
    _creating = False

    def __init__(self):
        if not Database._creating:        # Database() called directly → refused
            raise RuntimeError("Database is a Singleton: use Database.get_instance()")

    @classmethod
    def get_instance(cls):                # the global access point
        with cls._lock:                   # thread-safe: Flask serves requests in parallel
            if cls._instance is None:
                cls._creating = True
                cls._instance = Database()
                cls._creating = False
        return cls._instance              # always the SAME object
```

Every repository calls `Database.get_instance()` in its constructor, so the whole app shares one pool.

## 9. How to run the application

The app needs Python 3.10 or newer and XAMPP (MySQL); it opens at http://localhost:3000. Source code: [github.com/khmirimouadh196-blip/opportunest](https://github.com/khmirimouadh196-blip/opportunest).

1. Start **MySQL** in the XAMPP Control Panel (it turns green).
2. Open a terminal in the `backend` folder.
3. First time only, install the libraries and create the database with the demo data:

```
py -m pip install -r requirements.txt
py setup_db.py
```

4. Start the server, then open http://localhost:3000:

```
py app.py
```

Shortcut on Windows: double-click `backend/reset_database.bat` once, then `backend/start.bat`. Stop the server with **Ctrl + C**. If MySQL has a password, write it in `backend/config.py`.

### Demo accounts

| Role | Email | Password |
| --- | --- | --- |
| Student (complete profile) | student@opportunest.tn | student123 |
| Student | student2@opportunest.tn | student123 |
| Club member (verified) | club@opportunest.tn | club123 |
| Club member (waiting for verification: login refused) | club2@opportunest.tn | club123 |
| Admin | admin@opportunest.tn | admin123 |

The demo data contains 14 fictional opportunities in every status (validated, pending, rejected with a comment, closed, expired), applications with notes and one reported listing.

## 10. Conclusion and future work

OpportuNest delivers a working 3-tier, layered web application that covers 11 of its 12 functional requirements and applies three design patterns. Students find, save, apply to and track opportunities; clubs publish listings and manage applicants; admins keep the content trustworthy.

What the project taught the team:

- How requirements drive the UML design, and how the design must be updated when requirements change (three versions of the use case diagram).
- How a layered architecture limits the cost of change: the whole backend was rewritten from Node.js to Python without changing the pages or the database.
- How Factory Method and Observer make the code open to extension (new opportunity types, new notification channels) without modifying existing classes.

Future work, in priority order:

1. Real emails through an SMTP server, and automatic deadline alerts (a scheduled job).
2. The planned student use cases: Report listing, Withdraw application, Reset password.
3. Recommendations based on the student's field and interests.
4. Listing statistics and applicant export for club members; Manage users (block / unblock) for admins.
5. Deployment on a real server with HTTPS.

## 11. Presentation plan (10 minutes)

The plan follows the five points required by the guidelines and ends with a 3-minute live demo.

| Time | Part | Content | Speaker |
| --- | --- | --- | --- |
| 0:00–1:00 | Context and objectives | The problem (scattered offers, missed deadlines), the users, the 6 objectives | Product Owner |
| 1:00–2:00 | Requirements and methodology | Main FRs and NFRs; why Scrum, roles and sprints | Scrum Master |
| 2:00–3:30 | Object-oriented design | Use case diagram (actors, include/extend), class diagram (hierarchies, association classes), one sequence diagram | Developer |
| 3:30–5:00 | Architecture | 3-tier + layers, why it fits, component and deployment diagrams | Developer |
| 5:00–7:00 | Technologies and design patterns | Stack and justification; Factory Method and Observer with code excerpts | Developers |
| 7:00–10:00 | Live demo | See the script below | Frontend developer |

### Demo script (3 minutes)

1. **Student** (`student@opportunest.tn`): *upload a CV in Profile; filter by type Hackathon, bookmark AI for Health Challenge, apply with a message*; open *My applications* and add a note.
2. **Club member** (`club@opportunest.tn`): bell shows the new applicant alert; open *My listings* → *Applicants*, view the CV, set the status to *Interview* (the simulated email appears in the terminal). Add a new hackathon: it is *Pending*.
3. **Admin** (`admin@opportunest.tn`): validate the new listing, reject another with a comment, verify the club account request.
4. **Club member waiting for verification** (`club2@opportunest.tn`): login is refused before verification, accepted after.
5. Back to the **student**: the bell shows *Your application … is now INTERVIEW*.

Before the presentation: run `py setup_db.py` to reset the demo data, and keep the terminal visible to show the simulated emails.
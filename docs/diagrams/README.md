# OpportuNest – Architecture diagrams (Chapter 4: Software Architecture)

These diagrams follow the course chapter "Software Architecture" (4+1 view model, component and
deployment diagrams, architecture styles). They are drawn from the code in the repository
(`frontend/`, `backend/`, `database/`). Each diagram comes as an `.svg` file (vector, sharp at any zoom)
and a `.png` file (for Word or PowerPoint).

| File | Diagram | 4+1 view | Course slides |
|---|---|---|---|
| `14_4plus1_view_model` | 4+1 view model for OpportuNest: which diagram belongs to which view, and for which stakeholders | all | 7–10 |
| `9_package_diagram` | Package diagram: backend packages and their dependencies | Logical | 9 |
| `7_component_diagram` | Component diagram: components, provided/required interfaces (lollipop/socket), ports, assembly connectors, dependencies | Development | 11–15 |
| `12_n_layer_architecture` | N-layer style: presentation, business, persistence and database layers, with a bookmark example | Development | 27–33 |
| `10_activity_diagram_publish_listing` | Activity diagram with swimlanes: club member publishes a listing, the admin validates it | Process | 10 |
| `11_state_machine_diagrams` | State machines: listing status and application status | Process | 10 |
| `8_deployment_diagram` | Deployment diagram: nodes, execution environments, artifacts, artifact dependencies, communication paths | Physical | 16–19 |
| `13_3_tier_architecture` | 3-tier style: client / application server / database server, with advantages and disadvantages | Physical | 38–43 |

## draw.io diagrams (v3)

| File | Diagram |
|---|---|
| `1_use_case_diagram.drawio` | Use case diagram v3 (actors User, Student, Club Member, Admin, Scheduler, Email Service) |
| `2_class_diagram.drawio` | Class diagram 1/3: core domain model v3 |
| `3_sequence_login.drawio` | Sequence: log in |
| `4_sequence_search_filter_bookmark.drawio` | Sequence: search, filter, bookmark |
| `5_sequence_update_status_observer.drawio` | Sequence: club member updates an application status (Observer) |
| `6_sequence_add_listing_factory.drawio` | Sequence: club member adds a listing (Factory Method) |
| `OpportuNest_all_diagrams.drawio` | The 6 diagrams above, one per page |

Open them in draw.io (app.diagrams.net or the desktop app). To get a picture: **File → Export as → PNG**.
The PNG files of diagrams 1, 2, 5 and 6 were removed because they showed the old version; export new ones from draw.io.

### Corrections in v3

Use case diagram:
- the generalization arrows of Student, Club Member and Admin now end on the User actor;
- Admin inherits User (not Club Member): only club members publish listings;
- Register belongs to Student only; Request club account to Club Member;
- the "Receive … notification" use cases are replaced by one "View notifications" (User) and one shared
  "Send notification" step, included by Apply, Update application status, Review listing and Verify club account,
  and linked to the Email Service actor;
- Validate listing and Reject listing specialise Review listing; Handle reported listings is a direct Admin use case;
- Withdraw application and Manage users are implemented now; Upload CV extends Manage profile, Report listing extends
  View opportunity details, Resubmit extends Edit listing, View applicant CV extends View applicants.

Class diagram:
- multiplicity is written after the type (`interests : String [0..5]`);
- Admin inherits User directly, with the association Admin 0..1 — verifies — 0..* ClubMember (no self-association);
- new classes ListingReport, ReviewDecision and Notification, with enumerations ReportStatus and Decision;
- ListingStatus has CLOSED; ApplicationStatus is APPLIED, INTERVIEW, ACCEPTED, REJECTED, WITHDRAWN;
- resetPassword is marked {planned}; OpportunityType stays a «Metaclass» with «instanceOf» links.

The SVG diagrams 7, 9, 10 and 11 were also updated for v3 (new controllers and services, Subject /
NotificationObserver, admin review flow, new statuses).

## Changes to the existing diagrams

The old `7_component_diagram` and `8_deployment_diagram` showed technologies the project does not use:
React SPA, Axios, bcrypt, a node-cron DeadlineAlertJob, a real SMTP server, Nginx, port 5000/5173 and `.env`.
The new versions match the code:

- plain HTML/CSS/JS pages served by Express on port 3000
- scrypt passwords and a hand-written JWT
- simulated email (printed in the console)
- settings in `config.js`

These two new files replace the old ones. The old draw.io sources are deleted (they are still in the git history).

To regenerate the SVG files: `python make_diagrams.py .` (run inside docs/diagrams).

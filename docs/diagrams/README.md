# OpportuNest – UML and architecture diagrams (version 3)

All diagrams follow the **use case diagram v3** and the **class diagram v3 (1/3: core domain model)**,
and they match the code in `frontend/`, `backend/` and `database/`.

| File | Diagram | 4+1 view | Source (to edit) |
|---|---|---|---|
| `1_use_case_diagram` | Use case diagram v3: Student, Club Member, Admin, User, Email Service | scenarios (+1) | `1_use_case_diagram.drawio` |
| `2_class_diagram` | Class diagram 1/3: core domain model v3 | Logical | `2_class_diagram.drawio` |
| `3_sequence_login` | Log in with the account status check (pending club / blocked) | Process | `3_sequence_login.mmd` |
| `4_sequence_search_filter_bookmark` | Browse, filter and bookmark an opportunity | Process | `.mmd` |
| `5_sequence_update_status_observer` | Club member updates an application status (Observer pattern) | Process | `.mmd` |
| `6_sequence_add_listing_factory` | Add listing (Factory Method), Pending, review by the admin | Process | `.mmd` |
| `7_component_diagram` | Components, provided/required interfaces, ports | Development | `make_diagrams.py` |
| `8_deployment_diagram` | Nodes, execution environments, artifacts | Physical | `make_diagrams.py` |
| `9_package_diagram` | Backend packages and dependencies | Logical | `make_diagrams.py` |
| `10_activity_diagram_publish_listing` | Publish, review (validate / reject with comment) and resubmit a listing | Process | `make_diagrams.py` |
| `11_state_machine_diagrams` | ListingStatus, ApplicationStatus, AccountStatus | Process | `make_diagrams.py` |
| `12_n_layer_architecture` | N-layer style (presentation, business, persistence, database) | Development | `make_diagrams.py` |
| `13_3_tier_architecture` | 3-tier style with advantages and disadvantages | Physical | `make_diagrams.py` |
| `14_4plus1_view_model` | Which diagram belongs to which view | all | `make_diagrams.py` |

`OpportuNest_all_diagrams.drawio` contains the two draw.io pages (use case v3 and class diagram v3).

## What changed in version 3

- **Use cases:** Apply to opportunity (instead of "track"), Add notes, Upload CV, Request / Verify club account,
  Close listing, Resubmit rejected listing, View applicants, Update application status (now done by the club member),
  Review listing (Validate / Reject with a comment), Handle reported listings, the abstract "Receive notifications"
  with its children, and the external actor **Email Service** («include» Send email notification).
- **Planned (dashed) use cases** are not built yet: Report listing (student side), Reset password, View recommended
  opportunities, Withdraw application, View listing statistics, Export applicants list, Manage users, Receive deadline alert.
- **Classes:** Admin inherits ClubMember; AccountStatus (PENDING_VERIFICATION / ACTIVE / BLOCKED); ListingStatus
  gets CLOSED; ApplicationStatus is APPLIED / INTERVIEW / ACCEPTED / REJECTED / WITHDRAWN; new CV and Note classes;
  Application and Bookmark are association classes; ReviewDecision and ListingReport are kept in their own tables.
- The old draw.io sequence diagrams were replaced by Mermaid sources (`.mmd`), which are plain text and easy to change.
- The backend is written in **Python + Flask** (it was Node.js + Express): the component, deployment, package,
  N-layer, 3-tier and 4+1 diagrams and the sequence diagrams use the Python file and method names.
  The old files are still in the git history.

## How to regenerate

- Diagrams 7–14: `python make_diagrams.py .` (writes the `.svg` files; convert to `.png` with any SVG tool,
  e.g. `pip install cairosvg` then `cairosvg 7_component_diagram.svg -o 7_component_diagram.png -s 2`).
- Sequence diagrams: `npx @mermaid-js/mermaid-cli -i 3_sequence_login.mmd -o 3_sequence_login.png -w 1900 -s 2 -b white`.
- Use case and class diagrams: open the `.drawio` file in draw.io (or the VS Code extension "Draw.io Integration")
  and export as PNG.

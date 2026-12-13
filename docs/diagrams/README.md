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

The sequence diagrams `3`–`6` (process) also exist in the repository.

`1_use_case_diagram.drawio` (scenarios) and `2_class_diagram.drawio` (logical, part 1 of 3) are version 3.
Version 3 includes features that are not in the code of this repository yet (for example CV upload,
listing reports, club account verification and blocking users). Their `.png` files and the pages in
`OpportuNest_all_diagrams.drawio` still show the previous version.

## Changes to the existing diagrams

The old `7_component_diagram` and `8_deployment_diagram` showed technologies the project does not use:
React SPA, Axios, bcrypt, a node-cron DeadlineAlertJob, a real SMTP server, Nginx, port 5000/5173 and `.env`.
The new versions match the code:

- plain HTML/CSS/JS pages served by Express on port 3000
- scrypt passwords and a hand-written JWT
- simulated email (printed in the console)
- settings in `config.js`

These two new files replace the old ones. The old draw.io sources are deleted (they are still in the git history).
The pages for the component and deployment diagrams in `OpportuNest_all_diagrams.drawio` are the old versions.

To regenerate the SVG files: `python make_diagrams.py .` (run inside docs/diagrams).

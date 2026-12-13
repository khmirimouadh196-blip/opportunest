# Frontend – presentation tier

Plain HTML, CSS and JavaScript pages, served by the backend at http://localhost:3000.
Each page matches use cases of the use case diagram v3 (`docs/diagrams/1_use_case_diagram.png`).

| Page | Who | Use cases |
|---|---|---|
| index.html | everyone | Log in, Register (student), Request club account |
| opportunities.html | everyone (actions for students) | Browse, Filter, View opportunity details, Bookmark opportunity, Apply to opportunity |
| bookmarks.html | student | View saved opportunities, Remove bookmark |
| applications.html | student | Track applications, Add notes to an application |
| manage.html | club member, admin | Add listing, Edit listing, Resubmit rejected listing, Close listing, Delete listing, View my listings, View applicants (with CV), Update application status |
| admin.html | admin | Review listing (Validate / Reject with a comment), Verify club account, Handle reported listings |
| profile.html | everyone | Manage profile, Upload CV (student) |

All users get the notification bell (Receive new applicant alert, Receive listing decision, Receive status notification).

Shared code: `js/api.js` (calls the API with the token, downloads files), `js/auth.js` (stores the token), `js/layout.js` (navigation bar + notification bell).

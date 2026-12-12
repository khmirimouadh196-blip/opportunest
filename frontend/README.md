# Frontend – presentation tier

Plain HTML, CSS and JavaScript pages, served by the backend at http://localhost:3000.

| Page | Who | What |
|---|---|---|
| index.html | everyone | log in / create a student account / request a club account |
| opportunities.html | everyone | search and filter, details; students: bookmark, apply, report a listing |
| bookmarks.html | student | saved opportunities |
| applications.html | student | my applications: status, personal notes, withdraw |
| profile.html | everyone | edit profile; students upload their CV (PDF) |
| manage.html | club member | my listings: add, edit / resubmit, close, delete; admin comment on rejected listings |
| applicants.html | club member | applicants of one listing: message, CV, change the status |
| admin.html | admin | review pending listings, handle reports, verify club accounts, block / unblock users |

Shared code: `js/api.js` (calls the API with the token), `js/auth.js` (stores the token), `js/layout.js` (navigation bar + notification bell).

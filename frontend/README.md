# Frontend – presentation tier

Plain HTML, CSS and JavaScript pages, served by the backend at http://localhost:3000.

| Page | Who | What |
|---|---|---|
| index.html | everyone | log in / create an account |
| opportunities.html | everyone | search and filter, details, bookmark, track application |
| bookmarks.html | student | saved opportunities |
| applications.html | student | application tracker (status + notes) |
| manage.html | club member, admin | add / edit / delete listings; admin validates pending listings |
| profile.html | everyone | edit profile |

Shared code: `js/api.js` (calls the API with the token), `js/auth.js` (stores the token), `js/layout.js` (navigation bar + notification bell).

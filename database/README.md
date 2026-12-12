# Database – data tier

- `schema.sql` creates the database `opportunest` and 9 tables: users, opportunities, cvs, bookmarks, applications,
  application_notes, review_decisions, listing_reports, notifications.
- `seed.sql` adds 4 test accounts (student, admin, verified club member, club member waiting for verification)
  and 14 example opportunities in every status (all organizations are fictional).

The easiest way to run both files is `npm run setup` in the `backend` folder.
You can also import them in phpMyAdmin (http://localhost/phpmyadmin → Import): first schema.sql, then seed.sql.

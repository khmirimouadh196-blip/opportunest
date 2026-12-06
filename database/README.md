# Database – data tier

- `schema.sql` creates the database `opportunest` and the 5 tables: users, opportunities, bookmarks, applications, notifications.
- `seed.sql` adds 3 test accounts and 12 example opportunities (all organizations are fictional).

The easiest way to run both files is `npm run setup` in the `backend` folder.
You can also import them in phpMyAdmin (http://localhost/phpmyadmin → Import): first schema.sql, then seed.sql.

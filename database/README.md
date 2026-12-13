# Database – data tier

- `schema.sql` creates the database `opportunest` and the 9 tables of the class diagram v3:
  users (Student / ClubMember / Admin), cvs, opportunities, review_decisions, listing_reports,
  bookmarks, applications, notes, notifications.
- `seed.sql` adds 5 test accounts (2 students, 1 verified club member, 1 club member waiting for verification,
  1 admin), 14 example opportunities in every status, applications, notes and one reported listing.
  All organizations are fictional.

The easiest way to run both files is `py setup_db.py` in the `backend` folder (it also resets the data).
You can also import them in phpMyAdmin (http://localhost/phpmyadmin → Import): first schema.sql, then seed.sql.

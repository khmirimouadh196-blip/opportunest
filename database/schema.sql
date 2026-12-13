-- OpportuNest database schema (data tier) – matches the class diagram v3 (docs/diagrams/2_class_diagram).
-- Works with MySQL 8 and with MariaDB (the database included in XAMPP).
-- Running this file deletes the old tables and creates them again.

CREATE DATABASE IF NOT EXISTS opportunest CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; -- creates the database if missing; utf8mb4 = supports every character
USE opportunest;                                    -- all next commands work inside this database

SET FOREIGN_KEY_CHECKS = 0;                         -- lets us drop the tables in any order
DROP TABLE IF EXISTS notifications;                 -- delete the old tables
DROP TABLE IF EXISTS notes;
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS bookmarks;
DROP TABLE IF EXISTS listing_reports;
DROP TABLE IF EXISTS review_decisions;
DROP TABLE IF EXISTS opportunities;
DROP TABLE IF EXISTS cvs;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;                         -- turns the foreign key checks back on

-- Users: ONE table for the 3 subclasses of User (Student, ClubMember, Admin). The "role" column says which one.
-- Admin inherits ClubMember in the class diagram, so admins can also use the club member columns.
CREATE TABLE users (
  id             INT AUTO_INCREMENT PRIMARY KEY,    -- unique number, given automatically (1, 2, 3...)
  full_name      VARCHAR(100) NOT NULL,             -- the person's name (required)
  email          VARCHAR(150) NOT NULL UNIQUE,      -- login email; UNIQUE = two users cannot have the same email
  password_hash  VARCHAR(255) NOT NULL,             -- "salt:hash" made by scrypt; never the real password
  role           ENUM('STUDENT', 'CLUB_MEMBER', 'ADMIN') NOT NULL DEFAULT 'STUDENT', -- enumeration Role
  account_status ENUM('PENDING_VERIFICATION', 'ACTIVE', 'BLOCKED') NOT NULL DEFAULT 'ACTIVE', -- enumeration AccountStatus
  -- Student only
  field          VARCHAR(100),                      -- field of study
  level          VARCHAR(50),                       -- e.g. "2nd year engineering"
  interests      VARCHAR(255),                      -- up to 5 interests, separated by commas: interests [0..5]
  -- ClubMember (and Admin) only
  club_name      VARCHAR(150),                      -- the club this member represents
  proof_document VARCHAR(255),                      -- proofDocument [0..1]: link to a document that proves the membership
  verified_at    TIMESTAMP NULL,                    -- verifiedAt [0..1]: when an admin verified the club account
  verified_by    INT NULL,                          -- the "verifies" association: the admin (verifier 0..1) who verified it
  created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- filled automatically with the creation date and time
  FOREIGN KEY (verified_by) REFERENCES users(id) ON DELETE SET NULL
);

-- CV: a student has 0..1 CV (composition: deleting the student deletes the CV)
CREATE TABLE cvs (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  student_id  INT NOT NULL UNIQUE,                  -- UNIQUE = at most one CV per student (0..1)
  file_name   VARCHAR(255) NOT NULL,                -- the original name, e.g. "my_cv.pdf"
  path        VARCHAR(255) NOT NULL,                -- where the file is stored on the server (backend/uploads/cvs/...)
  uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, -- updated when the CV is replaced
  FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Opportunities: ONE table for the 3 types (Internship, Hackathon, Scholarship).
-- The columns at the end are only used by one type each (the others stay NULL).
CREATE TABLE opportunities (
  id              INT AUTO_INCREMENT PRIMARY KEY,   -- unique number
  type            ENUM('INTERNSHIP', 'HACKATHON', 'SCHOLARSHIP') NOT NULL, -- which subclass it is
  title           VARCHAR(150) NOT NULL,            -- required title
  description     TEXT,                             -- long text
  organization    VARCHAR(150) NOT NULL,            -- who offers it (required)
  field           VARCHAR(100),                     -- field of study
  location        VARCHAR(100),                     -- city or "Online"
  deadline        DATE NOT NULL,                    -- last day to apply (required)
  link            VARCHAR(255),                     -- official page
  status          ENUM('PENDING', 'VALIDATED', 'REJECTED', 'CLOSED') NOT NULL DEFAULT 'PENDING', -- enumeration ListingStatus
  created_by      INT,                              -- the "publishes" association: the owner (a ClubMember or an Admin)
  created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- creation date, automatic
  duration_months INT NULL,                         -- Internship only: length in months
  paid            BOOLEAN NULL,                     -- Internship only: paid or not
  event_date      DATE NULL,                        -- Hackathon only: day of the event
  max_team_size   INT NULL,                         -- Hackathon only: maximum team size
  country         VARCHAR(100) NULL,                -- Scholarship only: country of study
  amount          DECIMAL(10, 2) NULL,              -- Scholarship only: amount of money (2 decimals)
  FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
);

-- ReviewDecision: what an admin decided about a listing (validate or reject, with a comment)
CREATE TABLE review_decisions (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  opportunity_id INT NOT NULL,                      -- the reviewed listing (its history = all its decisions)
  admin_id       INT,                               -- the admin who made the decision
  decision       ENUM('VALIDATED', 'REJECTED') NOT NULL,
  comment        VARCHAR(500),                      -- why (required when the listing is rejected)
  decided_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE,
  FOREIGN KEY (admin_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ListingReport: a student reports an outdated or suspicious listing; an admin handles it
CREATE TABLE listing_reports (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  opportunity_id INT NOT NULL,                      -- the reported listing
  student_id     INT,                               -- the reporter
  reason         VARCHAR(500) NOT NULL,             -- what is wrong
  status         ENUM('OPEN', 'DISMISSED', 'LISTING_REJECTED') NOT NULL DEFAULT 'OPEN', -- OPEN until an admin handles it
  created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  handled_by     INT NULL,                          -- the admin who handled it
  handled_at     TIMESTAMP NULL,
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE,
  FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE SET NULL,
  FOREIGN KEY (handled_by) REFERENCES users(id) ON DELETE SET NULL
);

-- Bookmark: association class between Student and Opportunity ("bookmarks")
CREATE TABLE bookmarks (
  id             INT AUTO_INCREMENT PRIMARY KEY,    -- unique number
  student_id     INT NOT NULL,                      -- who saved it
  opportunity_id INT NOT NULL,                      -- what was saved
  saved_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- savedAt, automatic
  UNIQUE (student_id, opportunity_id),              -- the same student cannot save the same opportunity twice
  FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE
);

-- Application: association class between Student and Opportunity ("applies to")
CREATE TABLE applications (
  id             INT AUTO_INCREMENT PRIMARY KEY,    -- unique number
  student_id     INT NOT NULL,                      -- the applicant
  opportunity_id INT NOT NULL,                      -- appliedTo
  status         ENUM('APPLIED', 'INTERVIEW', 'ACCEPTED', 'REJECTED', 'WITHDRAWN') NOT NULL DEFAULT 'APPLIED', -- enumeration ApplicationStatus
  message        VARCHAR(1000) NULL,                -- message [0..1]: a short motivation message
  applied_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- appliedAt
  updated_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, -- updatedAt: changes at every update
  UNIQUE (student_id, opportunity_id),              -- one application per student per opportunity
  FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE
);

-- Note: an application has 0..* notes (composition: deleting the application deletes its notes)
CREATE TABLE notes (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  application_id INT NOT NULL,
  text           VARCHAR(500) NOT NULL,
  created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE CASCADE
);

-- Notifications: messages shown in the notification bell (the email copy goes to the Email Service)
CREATE TABLE notifications (
  id       INT AUTO_INCREMENT PRIMARY KEY,          -- unique number
  user_id  INT NOT NULL,                            -- who receives it
  message  VARCHAR(255) NOT NULL,                   -- the text
  is_read  BOOLEAN NOT NULL DEFAULT FALSE,          -- false until the user opens the bell
  sent_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,     -- when, automatic
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

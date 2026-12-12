-- OpportuNest database schema (data tier) – version 3
-- Works with MySQL 8 and with MariaDB (the database included in XAMPP).
-- Running this file deletes the old tables and creates them again.

CREATE DATABASE IF NOT EXISTS opportunest CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; -- creates the database if missing; utf8mb4 = supports every character
USE opportunest;                                    -- all next commands work inside this database

DROP TABLE IF EXISTS notifications;                 -- delete old tables (children first, because of the foreign keys)
DROP TABLE IF EXISTS listing_reports;
DROP TABLE IF EXISTS review_decisions;
DROP TABLE IF EXISTS application_notes;
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS bookmarks;
DROP TABLE IF EXISTS cvs;
DROP TABLE IF EXISTS opportunities;
DROP TABLE IF EXISTS users;

-- Users: students, club members and admins (class User and its subclasses, single table)
CREATE TABLE users (
  id             INT AUTO_INCREMENT PRIMARY KEY,    -- unique number, given automatically
  full_name      VARCHAR(100) NOT NULL,             -- the person's name
  email          VARCHAR(150) NOT NULL UNIQUE,      -- login email; two users cannot share it
  password_hash  VARCHAR(255) NOT NULL,             -- "salt:hash" made by scrypt; never the real password
  role           ENUM('STUDENT', 'CLUB_MEMBER', 'ADMIN') NOT NULL DEFAULT 'STUDENT',              -- enumeration Role
  account_status ENUM('PENDING_VERIFICATION', 'ACTIVE', 'BLOCKED') NOT NULL DEFAULT 'ACTIVE',     -- enumeration AccountStatus
  field          VARCHAR(100),                      -- Student only: field of study
  level          VARCHAR(50),                       -- Student only: e.g. "2nd year engineering"
  interests      VARCHAR(255),                      -- Student only: up to 5 interests, separated by commas
  club_name      VARCHAR(150),                      -- ClubMember only: name of the club
  proof_document VARCHAR(255),                      -- ClubMember only: link to a proof that the person belongs to the club
  verified_at    DATETIME NULL,                     -- ClubMember only: when an admin verified the account
  verified_by    INT NULL,                          -- ClubMember only: the admin who verified it (association "verifies")
  created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- creation date, automatic
  FOREIGN KEY (verified_by) REFERENCES users(id) ON DELETE SET NULL
);

-- Opportunities: ONE table for the 3 types (Internship, Hackathon, Scholarship)
CREATE TABLE opportunities (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  type            ENUM('INTERNSHIP', 'HACKATHON', 'SCHOLARSHIP') NOT NULL, -- which subclass it is
  title           VARCHAR(150) NOT NULL,
  description     TEXT,
  organization    VARCHAR(150) NOT NULL,
  field           VARCHAR(100),
  location        VARCHAR(100),
  deadline        DATE NOT NULL,                    -- last day to apply
  link            VARCHAR(255),
  status          ENUM('PENDING', 'VALIDATED', 'REJECTED', 'CLOSED') NOT NULL DEFAULT 'PENDING', -- enumeration ListingStatus
  created_by      INT,                              -- the club member who published it (association "publishes")
  created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  duration_months INT NULL,                         -- Internship only
  paid            BOOLEAN NULL,                     -- Internship only
  event_date      DATE NULL,                        -- Hackathon only
  max_team_size   INT NULL,                         -- Hackathon only
  country         VARCHAR(100) NULL,                -- Scholarship only
  amount          DECIMAL(10, 2) NULL,              -- Scholarship only
  FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
);

-- CV: one per student (composition Student 1 ◆— 0..1 CV)
CREATE TABLE cvs (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  student_id  INT NOT NULL UNIQUE,                  -- UNIQUE = at most one CV per student
  file_name   VARCHAR(255) NOT NULL,                -- original name of the PDF
  path        VARCHAR(255) NOT NULL,                -- where the file is saved on the server
  uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Bookmarks: association class between Student and Opportunity ("bookmarks")
CREATE TABLE bookmarks (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  student_id     INT NOT NULL,
  opportunity_id INT NOT NULL,
  saved_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (student_id, opportunity_id),              -- one bookmark per student per opportunity
  FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE
);

-- Applications: association class between Student and Opportunity ("applies to")
CREATE TABLE applications (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  student_id     INT NOT NULL,
  opportunity_id INT NOT NULL,
  status         ENUM('APPLIED', 'INTERVIEW', 'ACCEPTED', 'REJECTED', 'WITHDRAWN') NOT NULL DEFAULT 'APPLIED', -- enumeration ApplicationStatus
  message        VARCHAR(1000),                     -- optional message sent with the application
  applied_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE (student_id, opportunity_id),              -- one application per student per opportunity
  FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE
);

-- Notes: private notes of the student on an application (composition Application 1 ◆— 0..* Note)
CREATE TABLE application_notes (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  application_id INT NOT NULL,
  text           VARCHAR(500) NOT NULL,
  created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE CASCADE -- delete the application → delete its notes
);

-- Review decisions: each time an admin validates or rejects a listing
CREATE TABLE review_decisions (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  opportunity_id INT NOT NULL,
  admin_id       INT,
  decision       ENUM('VALIDATED', 'REJECTED') NOT NULL,
  comment        VARCHAR(500),
  decided_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE,
  FOREIGN KEY (admin_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Listing reports: a student reports an outdated or suspicious listing
CREATE TABLE listing_reports (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  opportunity_id INT NOT NULL,
  student_id     INT,
  reason         VARCHAR(500) NOT NULL,
  status         ENUM('OPEN', 'HANDLED') NOT NULL DEFAULT 'OPEN', -- enumeration ReportStatus
  created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE,
  FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Notifications: messages shown in the notification bell
CREATE TABLE notifications (
  id       INT AUTO_INCREMENT PRIMARY KEY,
  user_id  INT NOT NULL,
  message  VARCHAR(255) NOT NULL,
  is_read  BOOLEAN NOT NULL DEFAULT FALSE,
  sent_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

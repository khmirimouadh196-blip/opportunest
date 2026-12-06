-- OpportuNest database schema (data tier)
-- Works with MySQL 8 and with MariaDB (the database included in XAMPP).
-- Running this file deletes the old tables and creates them again.

CREATE DATABASE IF NOT EXISTS opportunest CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE opportunest;

DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS bookmarks;
DROP TABLE IF EXISTS opportunities;
DROP TABLE IF EXISTS users;

-- Users: students, club members and admins (the "role" column)
CREATE TABLE users (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  full_name     VARCHAR(100) NOT NULL,
  email         VARCHAR(150) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role          ENUM('STUDENT', 'CLUB_MEMBER', 'ADMIN') NOT NULL DEFAULT 'STUDENT',
  field         VARCHAR(100),
  level         VARCHAR(50),
  interests     VARCHAR(255),
  created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Opportunities: one table for the 3 types (Internship, Hackathon, Scholarship).
-- The columns at the end are only used by one type each.
CREATE TABLE opportunities (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  type            ENUM('INTERNSHIP', 'HACKATHON', 'SCHOLARSHIP') NOT NULL,
  title           VARCHAR(150) NOT NULL,
  description     TEXT,
  organization    VARCHAR(150) NOT NULL,
  field           VARCHAR(100),
  location        VARCHAR(100),
  deadline        DATE NOT NULL,
  link            VARCHAR(255),
  status          ENUM('PENDING', 'VALIDATED', 'REJECTED', 'ARCHIVED') NOT NULL DEFAULT 'PENDING',
  created_by      INT,
  created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  -- Internship only
  duration_months INT NULL,
  paid            BOOLEAN NULL,
  -- Hackathon only
  event_date      DATE NULL,
  max_team_size   INT NULL,
  -- Scholarship only
  country         VARCHAR(100) NULL,
  amount          DECIMAL(10, 2) NULL,
  FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
);

-- Bookmarks: a student saves an opportunity
CREATE TABLE bookmarks (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  student_id     INT NOT NULL,
  opportunity_id INT NOT NULL,
  saved_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (student_id, opportunity_id),
  FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE
);

-- Applications: a student tracks an application and its status
CREATE TABLE applications (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  student_id     INT NOT NULL,
  opportunity_id INT NOT NULL,
  status         ENUM('TO_APPLY', 'APPLIED', 'INTERVIEW', 'ACCEPTED', 'REJECTED') NOT NULL DEFAULT 'TO_APPLY',
  notes          VARCHAR(255),
  updated_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE (student_id, opportunity_id),
  FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (opportunity_id) REFERENCES opportunities(id) ON DELETE CASCADE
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

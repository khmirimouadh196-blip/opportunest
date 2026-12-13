-- OpportuNest test data (all organizations below are fictional examples for the demo)
USE opportunest;                                    -- work inside our database

-- 5 test accounts. Passwords are stored hashed (scrypt), never in clear text.
--   student@opportunest.tn  / student123   (Student, complete profile)
--   student2@opportunest.tn / student123   (Student, complete profile)
--   club@opportunest.tn     / club123      (Club member, ACTIVE: verified by the admin)
--   club2@opportunest.tn    / club123      (Club member, PENDING_VERIFICATION: cannot log in until the admin verifies it)
--   admin@opportunest.tn    / admin123     (Admin: admin accounts are only created by this setup script)
INSERT INTO users (full_name, email, password_hash, role, account_status, field, level, interests, club_name, proof_document) VALUES
-- user id 1: the test STUDENT
('Sami Student', 'student@opportunest.tn',
 '5ab6e3fc757b0fa4d8d88a7b48bc778a:7b4c9b400230101cc404f2818c5d592bbf37f75f6ea104efb63a060fa1455011c20ab906668d1983e37bf9c5d6d3e87598a9f56afa6dfb9102f186a37b534e99',
 'STUDENT', 'ACTIVE', 'Computer Science', '2nd year engineering', 'web development, AI, cybersecurity', NULL, NULL),
-- user id 2: the test CLUB MEMBER (verified)
('Ines Club', 'club@opportunest.tn',
 '6ee1e42245535b0e97dc430ed7e3b2be:4de60be2104444e85be11a946da52b38a4cbc54bed7ba304ed7b66f983bdcc6d25376cecb880743736716f5bb8cb6d4535ac0e516bacea385f983e214faa6526',
 'CLUB_MEMBER', 'ACTIVE', NULL, NULL, NULL, 'HIDE Innovation Club', 'https://example.com/proof/hide-innovation-club'),
-- user id 3: the test ADMIN
('Admin HIDE', 'admin@opportunest.tn',
 'add0518cf79d362e9aa2d8aabf2fa127:962ea27b0e5f20d6bdb538a76e6dbf85e47f248d06764321edbbf952f27e925d38057c91bc432be2e839b53f705c3eca70cd07c652b1349f24d865fc622d925b',
 'ADMIN', 'ACTIVE', NULL, NULL, NULL, 'HIDE Administration', NULL),
-- user id 4: a CLUB MEMBER who requested an account and waits for verification
('Youssef Robotics', 'club2@opportunest.tn',
 '0871000e929e253709af51cbcbccff19:a3a1854a91f84420066ad9d1b2630b7f7fe459a427d3f5bafa6fea421b4dac6fbf487d01e6d66ec4c084638667bbc13fdce9c46f6aa36d57c19df608cb4c62b7',
 'CLUB_MEMBER', 'PENDING_VERIFICATION', NULL, NULL, NULL, 'HIDE Robotics Club', 'https://example.com/proof/robotics-club-letter'),
-- user id 5: a second STUDENT, so the club member sees more than one applicant
('Lina Student', 'student2@opportunest.tn',
 'c375ca018e1483a8bc58e7f73184d39b:def7e42f875576ca8db5ac1313cf6f5365d65d2dc6d297c700a9d4f5296792d3d48f54624cf47bf4214a9a03eeae5bc204ed6ddbfbb75ec99d1dd84638e4c7ba',
 'STUDENT', 'ACTIVE', 'Data Science', '3rd year engineering', 'machine learning, health, hackathons', NULL, NULL);

-- The "verifies" association: the admin (id 3) verified the club member (id 2)
UPDATE users SET verified_at = CURRENT_TIMESTAMP, verified_by = 3 WHERE id = 2;

-- Deadlines are relative to today, so the demo data never expires.
-- DATE_ADD(CURDATE(), INTERVAL 20 DAY) = today + 20 days; DATE_SUB(...) = in the past.
-- The last 6 values are the type-only columns: internships fill the first 2, hackathons the next 2, scholarships the last 2.
INSERT INTO opportunities
 (type, title, description, organization, field, location, deadline, link, status, created_by,
  duration_months, paid, event_date, max_team_size, country, amount) VALUES
-- id 1-4: internships published by the admin (created_by = 3), VALIDATED
('INTERNSHIP', 'Web Developer Summer Internship',
 'Build features for a React and Node.js web platform with a mentor. Good for 2nd year students.',
 'Carthage Tech Labs', 'Computer Science', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 20 DAY),
 'https://example.com/carthage-web-internship', 'VALIDATED', 3,
 2, TRUE, NULL, NULL, NULL, NULL),

('INTERNSHIP', 'Data Analyst Intern',
 'Clean and analyse sales data with Python and build dashboards for the business team.',
 'Medina Analytics', 'Data Science', 'Sousse', DATE_ADD(CURDATE(), INTERVAL 35 DAY),
 'https://example.com/medina-data-intern', 'VALIDATED', 3,
 3, TRUE, NULL, NULL, NULL, NULL),

('INTERNSHIP', 'Network Security Internship (PFE)',
 'Final-year project on securing a company network: firewall rules, monitoring and audits.',
 'Atlas CyberDefense', 'Cybersecurity', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 45 DAY),
 'https://example.com/atlas-security-pfe', 'VALIDATED', 3,
 6, TRUE, NULL, NULL, NULL, NULL),

('INTERNSHIP', 'Embedded Systems Intern',
 'Program STM32 boards and test sensors for a smart agriculture prototype.',
 'Olive Robotics', 'Electrical Engineering', 'Sfax', DATE_ADD(CURDATE(), INTERVAL 12 DAY),
 'https://example.com/olive-embedded', 'VALIDATED', 3,
 2, FALSE, NULL, NULL, NULL, NULL),

-- id 5-7: hackathons published by the club member (created_by = 2), VALIDATED by the admin
('HACKATHON', 'Smart City Hackathon 2027',
 '48 hours to build an app that improves transport, energy or waste management in the city.',
 'HIDE Innovation Club', 'Computer Science', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 15 DAY),
 'https://example.com/smart-city-hackathon', 'VALIDATED', 2,
 NULL, NULL, DATE_ADD(CURDATE(), INTERVAL 30 DAY), 4, NULL, NULL),

('HACKATHON', 'AI for Health Challenge',
 'Use machine learning to help doctors detect diseases earlier. Datasets are provided.',
 'Jasmine AI Community', 'Data Science', 'Online', DATE_ADD(CURDATE(), INTERVAL 8 DAY),
 'https://example.com/ai-health-challenge', 'VALIDATED', 2,
 NULL, NULL, DATE_ADD(CURDATE(), INTERVAL 21 DAY), 5, NULL, NULL),

('HACKATHON', 'Cyber Capture The Flag',
 'A one-day security competition: web exploitation, cryptography and forensics challenges.',
 'HIDE Security Club', 'Cybersecurity', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 25 DAY),
 'https://example.com/hide-ctf', 'VALIDATED', 2,
 NULL, NULL, DATE_ADD(CURDATE(), INTERVAL 40 DAY), 3, NULL, NULL),

-- id 8-10: scholarships published by the admin, VALIDATED
('SCHOLARSHIP', 'Master Scholarship in Software Engineering',
 'Full tuition and monthly allowance for a 2-year master in software engineering.',
 'Mediterranean Education Fund', 'Computer Science', 'Abroad', DATE_ADD(CURDATE(), INTERVAL 60 DAY),
 'https://example.com/med-fund-master', 'VALIDATED', 3,
 NULL, NULL, NULL, NULL, 'France', 12000.00),

('SCHOLARSHIP', 'Women in Tech Excellence Award',
 'Award for female engineering students with strong results and a tech project.',
 'Future Engineers Foundation', 'Computer Science', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 30 DAY),
 'https://example.com/women-in-tech-award', 'VALIDATED', 3,
 NULL, NULL, NULL, NULL, 'Tunisia', 3000.00),

('SCHOLARSHIP', 'Exchange Semester Grant',
 'One semester abroad in a partner university, travel and housing included.',
 'Erasmus-style Partner Network', 'Engineering', 'Abroad', DATE_ADD(CURDATE(), INTERVAL 50 DAY),
 'https://example.com/exchange-grant', 'VALIDATED', 3,
 NULL, NULL, NULL, NULL, 'Germany', 6000.00),

-- id 11: PENDING, waiting for admin validation (published by the club member)
('HACKATHON', 'Robotics Weekend Challenge',
 'Build and program a small robot in teams. Components are provided by the club.',
 'HIDE Innovation Club', 'Electrical Engineering', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 18 DAY),
 'https://example.com/robotics-weekend', 'PENDING', 2,
 NULL, NULL, DATE_ADD(CURDATE(), INTERVAL 28 DAY), 4, NULL, NULL),

-- id 12: expired (deadline passed): not visible to students
('INTERNSHIP', 'Mobile App Intern (expired)',
 'Flutter internship. The deadline has passed.',
 'Carthage Tech Labs', 'Computer Science', 'Tunis', DATE_SUB(CURDATE(), INTERVAL 5 DAY),
 'https://example.com/closed-mobile', 'VALIDATED', 3,
 2, TRUE, NULL, NULL, NULL, NULL),

-- id 13: REJECTED by the admin: the club member can edit it and resubmit it
('HACKATHON', 'Game Jam Night',
 'Make a game in one night.',
 'HIDE Innovation Club', 'Computer Science', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 22 DAY),
 '', 'REJECTED', 2,
 NULL, NULL, DATE_ADD(CURDATE(), INTERVAL 23 DAY), 3, NULL, NULL),

-- id 14: CLOSED by the club member: no more applications
('HACKATHON', 'UI/UX Design Sprint',
 'Two days to redesign the website of a local association.',
 'HIDE Innovation Club', 'Design', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 10 DAY),
 'https://example.com/ux-sprint', 'CLOSED', 2,
 NULL, NULL, DATE_ADD(CURDATE(), INTERVAL 14 DAY), 4, NULL, NULL);

-- Review decisions of the admin (the review history of the club listings)
INSERT INTO review_decisions (opportunity_id, admin_id, decision, comment) VALUES
(5, 3, 'VALIDATED', NULL),
(6, 3, 'VALIDATED', NULL),
(7, 3, 'VALIDATED', NULL),
(14, 3, 'VALIDATED', NULL),
(13, 3, 'REJECTED', 'Please add a full description, the registration link and the prizes.');

-- Saved opportunities (Bookmark)
INSERT INTO bookmarks (student_id, opportunity_id) VALUES (1, 1), (1, 5), (1, 8);

-- Applications (status is set by the club member who owns the listing; the student only tracks it)
INSERT INTO applications (student_id, opportunity_id, status, message) VALUES
(1, 5, 'INTERVIEW', 'I built a bus tracking app last year and I would like to join with my team.'), -- id 1
(5, 5, 'APPLIED',   'I am interested in the energy track.'),                                         -- id 2
(5, 6, 'APPLIED',   'I work on medical image classification in my studies.'),                        -- id 3
(1, 1, 'APPLIED',   NULL);                                                                           -- id 4

-- Notes of the student on his applications
INSERT INTO notes (application_id, text) VALUES
(1, 'Interview on Monday at 10:00, prepare a demo.'),
(4, 'CV sent by email too.');

-- A report filed by a student (handled by the admin in "Handle reported listings")
INSERT INTO listing_reports (opportunity_id, student_id, reason) VALUES
(10, 5, 'The official link does not open and the partner network does not answer emails.');

-- Notifications in the bell
INSERT INTO notifications (user_id, message) VALUES
(1, 'Welcome to OpportuNest! Save opportunities, apply and track your applications here.'),
(1, 'Your application for "Smart City Hackathon 2027" is now INTERVIEW.'),
(2, 'New applicant: Lina Student applied to "AI for Health Challenge".'),
(2, 'Your listing "Game Jam Night" was rejected: Please add a full description, the registration link and the prizes.');

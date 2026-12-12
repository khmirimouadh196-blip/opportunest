-- OpportuNest test data – version 3 (all organizations below are fictional examples for the demo)
USE opportunest;                                    -- work inside our database

-- 4 test accounts. Passwords are stored hashed (scrypt), never in clear text.
--   student@opportunest.tn / student123   (STUDENT, profile complete)
--   club@opportunest.tn    / club123      (CLUB_MEMBER, verified = ACTIVE)
--   admin@opportunest.tn   / admin123     (ADMIN, created by this script)
--   newclub@opportunest.tn / club123      (CLUB_MEMBER, waiting for verification = PENDING_VERIFICATION)
-- Each row = (full_name, email, password_hash, role, account_status, field, level, interests, club_name, proof_document, verified_at, verified_by)
INSERT INTO users (full_name, email, password_hash, role, account_status, field, level, interests, club_name, proof_document, verified_at, verified_by) VALUES
-- user id 1: the test STUDENT
('Sami Student', 'student@opportunest.tn',
 '5ab6e3fc757b0fa4d8d88a7b48bc778a:7b4c9b400230101cc404f2818c5d592bbf37f75f6ea104efb63a060fa1455011c20ab906668d1983e37bf9c5d6d3e87598a9f56afa6dfb9102f186a37b534e99',
 'STUDENT', 'ACTIVE', 'Computer Science', '2nd year engineering', 'web development, AI, cybersecurity', NULL, NULL, NULL, NULL),
-- user id 2: the test ADMIN (no student or club fields)
('Admin HIDE', 'admin@opportunest.tn',
 'add0518cf79d362e9aa2d8aabf2fa127:962ea27b0e5f20d6bdb538a76e6dbf85e47f248d06764321edbbf952f27e925d38057c91bc432be2e839b53f705c3eca70cd07c652b1349f24d865fc622d925b',
 'ADMIN', 'ACTIVE', NULL, NULL, NULL, NULL, NULL, NULL, NULL),
-- user id 3: the verified CLUB MEMBER (verified by the admin, user 2)
('Ines Club', 'club@opportunest.tn',
 '6ee1e42245535b0e97dc430ed7e3b2be:4de60be2104444e85be11a946da52b38a4cbc54bed7ba304ed7b66f983bdcc6d25376cecb880743736716f5bb8cb6d4535ac0e516bacea385f983e214faa6526',
 'CLUB_MEMBER', 'ACTIVE', NULL, NULL, NULL, 'HIDE Innovation Club', 'https://example.com/hide-innovation-club-letter.pdf', NOW(), 2),
-- user id 4: a CLUB MEMBER who just requested an account (the admin can verify it in the demo)
('Yassine Robotics', 'newclub@opportunest.tn',
 '4fd61f3bb9b136f7d722f8a89bbd11c9:7eacd126461b45376b8b8d4a899e696feb8e31557956f8ab71decffb28f4372ad502ce3a78dbac374acf2eca96e7a58d2521bc62f3b06fa4f0e07f81a540b1f5',
 'CLUB_MEMBER', 'PENDING_VERIFICATION', NULL, NULL, NULL, 'HIDE Robotics Club', 'https://example.com/robotics-club-proof.pdf', NULL, NULL);

-- Deadlines are relative to today, so the demo data never expires.
-- DATE_ADD(CURDATE(), INTERVAL 20 DAY) = today + 20 days; DATE_SUB(...) = in the past.
-- All listings are published by the club member (created_by = 3). The last 6 values are the type-only columns.
INSERT INTO opportunities
 (type, title, description, organization, field, location, deadline, link, status, created_by,
  duration_months, paid, event_date, max_team_size, country, amount) VALUES
-- id 1–4: internships, VALIDATED
('INTERNSHIP', 'Web Developer Summer Internship',
 'Build features for a web platform with a mentor. Good for 2nd year students.',
 'Carthage Tech Labs', 'Computer Science', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 20 DAY),
 'https://example.com/carthage-web-internship', 'VALIDATED', 3, 2, TRUE, NULL, NULL, NULL, NULL),
('INTERNSHIP', 'Data Analyst Intern',
 'Clean and analyse sales data with Python and build dashboards for the business team.',
 'Medina Analytics', 'Data Science', 'Sousse', DATE_ADD(CURDATE(), INTERVAL 35 DAY),
 'https://example.com/medina-data-intern', 'VALIDATED', 3, 3, TRUE, NULL, NULL, NULL, NULL),
('INTERNSHIP', 'Network Security Internship (PFE)',
 'Final-year project on securing a company network: firewall rules, monitoring and audits.',
 'Atlas CyberDefense', 'Cybersecurity', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 45 DAY),
 'https://example.com/atlas-security-pfe', 'VALIDATED', 3, 6, TRUE, NULL, NULL, NULL, NULL),
('INTERNSHIP', 'Embedded Systems Intern',
 'Program STM32 boards and test sensors for a smart agriculture prototype.',
 'Olive Robotics', 'Electrical Engineering', 'Sfax', DATE_ADD(CURDATE(), INTERVAL 12 DAY),
 'https://example.com/olive-embedded', 'VALIDATED', 3, 2, FALSE, NULL, NULL, NULL, NULL),
-- id 5–7: hackathons, VALIDATED
('HACKATHON', 'Smart City Hackathon 2027',
 '48 hours to build an app that improves transport, energy or waste management in the city.',
 'HIDE Innovation Club', 'Computer Science', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 15 DAY),
 'https://example.com/smart-city-hackathon', 'VALIDATED', 3, NULL, NULL, DATE_ADD(CURDATE(), INTERVAL 30 DAY), 4, NULL, NULL),
('HACKATHON', 'AI for Health Challenge',
 'Use machine learning to help doctors detect diseases earlier. Datasets are provided.',
 'Jasmine AI Community', 'Data Science', 'Online', DATE_ADD(CURDATE(), INTERVAL 8 DAY),
 'https://example.com/ai-health-challenge', 'VALIDATED', 3, NULL, NULL, DATE_ADD(CURDATE(), INTERVAL 21 DAY), 5, NULL, NULL),
('HACKATHON', 'Cyber Capture The Flag',
 'A one-day security competition: web exploitation, cryptography and forensics challenges.',
 'HIDE Security Club', 'Cybersecurity', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 25 DAY),
 'https://example.com/hide-ctf', 'VALIDATED', 3, NULL, NULL, DATE_ADD(CURDATE(), INTERVAL 40 DAY), 3, NULL, NULL),
-- id 8–10: scholarships, VALIDATED
('SCHOLARSHIP', 'Master Scholarship in Software Engineering',
 'Full tuition and monthly allowance for a 2-year master in software engineering.',
 'Mediterranean Education Fund', 'Computer Science', 'Abroad', DATE_ADD(CURDATE(), INTERVAL 60 DAY),
 'https://example.com/med-fund-master', 'VALIDATED', 3, NULL, NULL, NULL, NULL, 'France', 12000.00),
('SCHOLARSHIP', 'Women in Tech Excellence Award',
 'Award for female engineering students with strong results and a tech project.',
 'Future Engineers Foundation', 'Computer Science', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 30 DAY),
 'https://example.com/women-in-tech-award', 'VALIDATED', 3, NULL, NULL, NULL, NULL, 'Tunisia', 3000.00),
('SCHOLARSHIP', 'Exchange Semester Grant',
 'One semester abroad in a partner university, travel and housing included.',
 'Partner University Network', 'Engineering', 'Abroad', DATE_ADD(CURDATE(), INTERVAL 50 DAY),
 'https://example.com/exchange-grant', 'VALIDATED', 3, NULL, NULL, NULL, NULL, 'Germany', 6000.00),
-- id 11: waiting for admin validation (hidden from students)
('HACKATHON', 'Robotics Weekend Challenge',
 'Build and program a small robot in teams. Components are provided by the club.',
 'HIDE Robotics Club', 'Electrical Engineering', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 18 DAY),
 'https://example.com/robotics-weekend', 'PENDING', 3, NULL, NULL, DATE_ADD(CURDATE(), INTERVAL 28 DAY), 4, NULL, NULL),
-- id 12: rejected by the admin (the club member can edit and resubmit it)
('INTERNSHIP', 'Marketing Intern',
 'Help the team with social media.',
 'Sahel Media', NULL, 'Monastir', DATE_ADD(CURDATE(), INTERVAL 22 DAY),
 NULL, 'REJECTED', 3, NULL, FALSE, NULL, NULL, NULL, NULL),
-- id 13: expired: does not appear in the student search
('INTERNSHIP', 'Mobile App Intern (expired)',
 'Flutter internship. The deadline has passed.',
 'Carthage Tech Labs', 'Computer Science', 'Tunis', DATE_SUB(CURDATE(), INTERVAL 5 DAY),
 'https://example.com/closed-mobile', 'VALIDATED', 3, 2, TRUE, NULL, NULL, NULL, NULL),
-- id 14: closed by the club member (no longer accepts applications)
('SCHOLARSHIP', 'Research Grant (closed)',
 'Grant for a research project. Closed early because all places were taken.',
 'Mediterranean Education Fund', 'Engineering', 'Tunis', DATE_ADD(CURDATE(), INTERVAL 10 DAY),
 NULL, 'CLOSED', 3, NULL, NULL, NULL, NULL, 'Tunisia', 2000.00);

-- Admin decisions (one validation and one rejection with a comment)
INSERT INTO review_decisions (opportunity_id, admin_id, decision, comment) VALUES
(1, 2, 'VALIDATED', 'Complete and clear.'),
(12, 2, 'REJECTED', 'Please add the field of study, a link to the official page and a longer description.');

-- Demo activity of the student (user 1)
INSERT INTO bookmarks (student_id, opportunity_id) VALUES (1, 1), (1, 5);          -- saved opportunities 1 and 5
INSERT INTO applications (student_id, opportunity_id, status, message) VALUES       -- 2 applications
(1, 1, 'APPLIED', 'I built two web projects in React and Node.js and would love to join your team.'),
(1, 5, 'INTERVIEW', 'Our team of 3 is ready for the Smart City Hackathon.');
INSERT INTO application_notes (application_id, text) VALUES                         -- private notes of the student
(1, 'CV sent with the application.'),
(2, 'Interview on Monday at 10:00, prepare the demo.');
INSERT INTO listing_reports (opportunity_id, student_id, reason) VALUES             -- one open report for the admin
(4, 1, 'The official link does not work anymore.');
INSERT INTO notifications (user_id, message) VALUES
(1, 'Welcome to OpportuNest! Apply to opportunities and track your applications here.'),
(1, 'Your application for "Smart City Hackathon 2027" is now INTERVIEW.'),
(3, 'New applicant for "Web Developer Summer Internship": Sami Student.'),
(3, 'Your listing "Marketing Intern" was rejected: Please add the field of study, a link to the official page and a longer description.');

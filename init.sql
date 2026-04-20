-- News Portal - Complete Database Setup
-- Run: mysql -u root -proot < init.sql

CREATE DATABASE IF NOT EXISTS news_portal CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE news_portal;

DROP TABLE IF EXISTS stories;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS story_likes;
DROP TABLE IF EXISTS story_saves;
DROP TABLE IF EXISTS story_hidden;

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(80) NOT NULL UNIQUE,
  email VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) CHARACTER SET utf8mb4;

CREATE TABLE stories (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(220) NOT NULL,
  snippet VARCHAR(320) NOT NULL,
  content TEXT NOT NULL,
  category VARCHAR(80) NOT NULL,
  image_url VARCHAR(500),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  author_id INT DEFAULT NULL 
);

CREATE TABLE story_likes (
  user_id INT NOT NULL,
  story_id INT NOT NULL,
  PRIMARY KEY (user_id, story_id)
) CHARACTER SET utf8mb4;

CREATE TABLE story_saves (
  user_id INT NOT NULL,
  story_id INT NOT NULL,
  PRIMARY KEY (user_id, story_id)
) CHARACTER SET utf8mb4;

CREATE TABLE story_hidden (
  user_id INT NOT NULL,
  story_id INT NOT NULL,
  PRIMARY KEY (user_id, story_id)
) CHARACTER SET utf8mb4;

CREATE INDEX idx_stories_created_at ON stories(created_at);
CREATE INDEX idx_stories_category ON stories(category);

-- Insert sample users
INSERT INTO users (username, email, password_hash, created_at) VALUES
('alice', 'alice@example.com', 'pbkdf2:sha256:600000$dummy$dummy', '2026-03-01 10:00:00'),
('bob', 'bob@example.com', 'pbkdf2:sha256:600000$dummy$dummy', '2026-03-02 11:00:00'),
('charlie', 'charlie@example.com', 'pbkdf2:sha256:600000$dummy$dummy', '2026-03-03 12:00:00'),
('diana', 'diana@example.com', 'pbkdf2:sha256:600000$dummy$dummy', '2026-03-04 13:00:00'),
('eve', 'eve@example.com', 'pbkdf2:sha256:600000$dummy$dummy', '2026-03-05 14:00:00');

INSERT INTO stories (title, snippet, content, category, image_url, created_at) VALUES
('City Council Approves Downtown Transit Overhaul', 'A multi-year transit redesign will add bus-only lanes, safer crossings, and expanded service hours.', 'The city council voted 9-2 to approve a three-phase transit overhaul focused on reducing commute times and improving rider safety. Phase one starts this summer with dedicated bus lanes and traffic-signal priority on major corridors. Officials say the full plan will be funded through a mix of state grants and local bonds, while business groups are requesting implementation support for affected streets.', 'Local', 'https://picsum.photos/seed/news1/900/500', '2026-03-06 08:10:00'),
('New AI Chip Startup Announces Midwest Manufacturing Site', 'A semiconductor startup selected a former logistics campus for a planned high-volume packaging facility.', 'Company leaders said the project is expected to create more than 800 jobs over five years, with production focused on AI accelerator packaging and testing. State officials confirmed incentive packages tied to hiring and workforce training benchmarks. Construction is scheduled to begin in late 2026 pending final environmental approvals.', 'Business', 'https://picsum.photos/seed/news2/900/500', '2026-03-05 14:25:00'),
('University Researchers Publish Breakthrough Battery Cooling Method', 'A new thermal-management design could improve battery life and charging consistency in electric vehicles.', 'Researchers published peer-reviewed results showing a layered cooling architecture that reduces peak battery temperatures during fast charging. The team reported improved cycle durability in lab tests and is now working with industry partners to validate performance at scale. Analysts say manufacturing complexity will determine how quickly the approach reaches production vehicles.', 'Technology', 'https://picsum.photos/seed/news3/900/500', '2026-03-05 09:40:00'),
('State Health Agency Expands Mobile Clinic Program', 'Officials launched six additional mobile clinics aimed at preventative care in underserved communities.', 'The expanded program will provide screenings, vaccinations, and chronic-condition monitoring at schools, libraries, and faith centers. Public health leaders cited strong turnout in pilot regions and said appointment wait times dropped by 28 percent. The next phase adds bilingual outreach staff and an online scheduling portal.', 'Health', 'https://picsum.photos/seed/news4/900/500', '2026-03-04 16:15:00'),
('Severe Storm Preparedness Drills Scheduled Across County', 'Emergency managers are coordinating neighborhood drills before peak spring weather arrives.', 'The county emergency office announced a two-week preparedness campaign including shelter identification workshops and volunteer training sessions. Utility providers will also test outage-response protocols and update restoration maps. Residents are encouraged to review household plans and sign up for localized alert notifications.', 'Weather', 'https://picsum.photos/seed/news5/900/500', '2026-03-04 11:30:00'),
('Women''s Basketball Team Advances to Conference Final', 'A late defensive stand sealed a narrow semifinal win and a spot in this weekend''s title game.', 'The team closed the game on an 11-3 run, forcing key turnovers in the final three minutes. Coaches credited bench depth and disciplined defensive rotations after a difficult start to the first quarter. The conference final tips off Saturday evening, with postseason seeding implications on the line.', 'Sports', 'https://picsum.photos/seed/news6/900/500', '2026-03-03 21:05:00'),
('Regional Rail Adds Early-Morning Service for Commuters', 'Transit officials say added departures respond to rider demand from healthcare and manufacturing workers.', 'The agency announced four new weekday departures beginning next month, including two before 5:30 a.m. Ridership surveys showed persistent overcrowding on the first existing morning trains. Service planners said they will monitor on-time performance and evaluate weekend frequency changes later this year.', 'Local', 'https://picsum.photos/seed/news7/900/500', '2026-03-03 07:55:00'),
('Independent Film Festival Sets Record Submissions', 'Organizers received entries from 42 countries, with documentaries leading growth this year.', 'Festival directors reported a 31 percent increase in total submissions, driven by short-form documentary and animation categories. Programming committees are finalizing selections for a ten-day run in April, including expanded student showcases and filmmaker workshops. Local venues will host community screenings in parallel with the main lineup.', 'Culture', 'https://picsum.photos/seed/news8/900/500', '2026-03-02 13:20:00'),
('Federal Grant Targets Rural Broadband Upgrades', 'A new infrastructure award will fund fiber expansion and last-mile connectivity in three counties.', 'Regional development agencies said grant funds will prioritize neighborhoods with limited service options and high outage rates. Buildout contracts include reliability standards, public reporting requirements, and discount tiers for qualifying households. Construction planning begins this quarter, with phased deployment through 2027.', 'Business', 'https://picsum.photos/seed/news9/900/500', '2026-03-02 10:05:00'),
('School District Pilots AI Tutoring Assistant', 'Two high schools are testing an AI study tool for math and science support after class hours.', 'District officials said the pilot includes guardrails on data usage, teacher oversight, and usage analytics tied to academic outcomes. Students can access guided hints, practice quizzes, and multilingual explanations, but final grading remains teacher-managed. The district board will review performance metrics before deciding on expansion.', 'Education', 'https://picsum.photos/seed/news10/900/500', '2026-03-01 15:45:00'),
('Farmers Report Strong Winter Produce Output', 'Mild early-season conditions and irrigation upgrades contributed to above-forecast yields.', 'Regional agriculture groups said spinach, lettuce, and greenhouse tomato volumes exceeded preseason projections. Distributors expect short-term wholesale price relief, though transportation costs remain elevated. Producers are now preparing contingency plans as late-spring weather variability increases.', 'Economy', 'https://picsum.photos/seed/news11/900/500', '2026-03-01 09:10:00'),
('Airport Unveils Contactless Security Lanes', 'The terminal''s redesigned screening area aims to cut peak wait times with automated bin return systems.', 'Airport leadership said initial rollout data shows average queue reductions of 18 percent during morning rush periods. The upgrade also includes accessibility-focused lane design and expanded staff training. Full deployment across all checkpoints is expected by early summer.', 'Travel', 'https://picsum.photos/seed/news12/900/500', '2026-02-28 18:00:00');

-- Insert sample likes for some stories
INSERT INTO story_likes (user_id, story_id) VALUES
(1, 1), (2, 1), (3, 1), -- Story 1: 3 likes
(1, 2), (4, 2), -- Story 2: 2 likes
(2, 3), (3, 3), (4, 3), (5, 3), -- Story 3: 4 likes
(1, 4), (2, 4), -- Story 4: 2 likes
(3, 5), (5, 5), -- Story 5: 2 likes
(1, 6), (2, 6), (3, 6), (4, 6), (5, 6), -- Story 6: 5 likes
(2, 7), -- Story 7: 1 like
(1, 8), (3, 8), (4, 8), -- Story 8: 3 likes
(2, 9), (5, 9), -- Story 9: 2 likes
(1, 10), (2, 10), (3, 10), -- Story 10: 3 likes
(4, 11), -- Story 11: 1 like
(1, 12), (2, 12), (3, 12), (4, 12), (5, 12); -- Story 12: 5 likes

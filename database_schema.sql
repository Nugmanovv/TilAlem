-- TilAlem SQLite schema. Data is initialized by app/db.py.
PRAGMA foreign_keys = ON;

CREATE TABLE attempts(
          id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
          lesson_id INTEGER NOT NULL REFERENCES lessons(id), score INTEGER NOT NULL,
          total INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE completions(
          user_id INTEGER NOT NULL REFERENCES users(id), lesson_id INTEGER NOT NULL REFERENCES lessons(id),
          PRIMARY KEY(user_id,lesson_id));

CREATE TABLE courses(
          id INTEGER PRIMARY KEY, title TEXT NOT NULL, language TEXT NOT NULL,
          level TEXT NOT NULL, description TEXT NOT NULL,
          price INTEGER NOT NULL CHECK(price>=0), weeks INTEGER NOT NULL CHECK(weeks>0),
          active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)),
          hero_badge TEXT NOT NULL DEFAULT '', hero_title TEXT NOT NULL DEFAULT '',
          hero_caption TEXT NOT NULL DEFAULT '');

CREATE TABLE enrollments(
          user_id INTEGER NOT NULL REFERENCES users(id), course_id INTEGER NOT NULL REFERENCES courses(id),
          price_at_enrollment INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          PRIMARY KEY(user_id,course_id));

CREATE TABLE lessons(
          id INTEGER PRIMARY KEY, course_id INTEGER NOT NULL REFERENCES courses(id),
          title TEXT NOT NULL, content TEXT NOT NULL, position INTEGER NOT NULL);

CREATE TABLE login_attempts(ip TEXT NOT NULL, attempted INTEGER NOT NULL);

CREATE TABLE orders(
          id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
          course_id INTEGER NOT NULL REFERENCES courses(id),
          price_at_order INTEGER NOT NULL CHECK(price_at_order>=0),
          status TEXT NOT NULL DEFAULT 'new' CHECK(status IN ('new','confirmed','cancelled')),
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE password_resets(
          token_hash TEXT PRIMARY KEY,
          user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          expires INTEGER NOT NULL);

CREATE TABLE questions(
          id INTEGER PRIMARY KEY, lesson_id INTEGER NOT NULL REFERENCES lessons(id),
          prompt TEXT NOT NULL, options TEXT NOT NULL,
          answer INTEGER NOT NULL CHECK(answer BETWEEN 0 AND 3), explanation TEXT NOT NULL);

CREATE TABLE recovery_attempts(
          ip TEXT NOT NULL, identity_hash TEXT NOT NULL, attempted INTEGER NOT NULL);

CREATE TABLE recovery_requests(
          user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
          requested_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE sessions(
          token_hash TEXT PRIMARY KEY, csrf TEXT NOT NULL,
          user_id INTEGER REFERENCES users(id) ON DELETE CASCADE, expires INTEGER NOT NULL);

CREATE TABLE users(
          id INTEGER PRIMARY KEY, name TEXT NOT NULL,
          email TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL,
          role TEXT NOT NULL DEFAULT 'student' CHECK(role IN ('student','admin')),
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, username TEXT COLLATE NOCASE);

CREATE INDEX idx_attempts_user ON attempts(user_id);

CREATE INDEX idx_lessons_course ON lessons(course_id);

CREATE INDEX idx_login_attempts ON login_attempts(ip,attempted);

CREATE UNIQUE INDEX idx_orders_pending ON orders(user_id,course_id) WHERE status='new';

CREATE INDEX idx_orders_user ON orders(user_id);

CREATE INDEX idx_password_resets_user ON password_resets(user_id);

CREATE INDEX idx_recovery_attempts ON recovery_attempts(attempted);

CREATE UNIQUE INDEX idx_users_username ON users(username COLLATE NOCASE);

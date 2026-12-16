import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(os.getenv('TILALEM_DB', str(Path(__file__).resolve().parent.parent / 'data' / 'tilalem.db')))

@contextmanager
def db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys = ON')
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

def init_db():
    with db() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY, name TEXT NOT NULL,
          email TEXT NOT NULL UNIQUE COLLATE NOCASE, password_hash TEXT NOT NULL,
          role TEXT NOT NULL DEFAULT 'student' CHECK(role IN ('student','admin')),
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS sessions(
          token_hash TEXT PRIMARY KEY, csrf TEXT NOT NULL,
          user_id INTEGER REFERENCES users(id) ON DELETE CASCADE, expires INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS courses(
          id INTEGER PRIMARY KEY, title TEXT NOT NULL, language TEXT NOT NULL,
          level TEXT NOT NULL, description TEXT NOT NULL,
          price INTEGER NOT NULL CHECK(price>=0), weeks INTEGER NOT NULL CHECK(weeks>0),
          active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)));
        CREATE TABLE IF NOT EXISTS lessons(
          id INTEGER PRIMARY KEY, course_id INTEGER NOT NULL REFERENCES courses(id),
          title TEXT NOT NULL, content TEXT NOT NULL, position INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS questions(
          id INTEGER PRIMARY KEY, lesson_id INTEGER NOT NULL REFERENCES lessons(id),
          prompt TEXT NOT NULL, options TEXT NOT NULL,
          answer INTEGER NOT NULL CHECK(answer BETWEEN 0 AND 3), explanation TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS enrollments(
          user_id INTEGER NOT NULL REFERENCES users(id), course_id INTEGER NOT NULL REFERENCES courses(id),
          price_at_enrollment INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          PRIMARY KEY(user_id,course_id));
        CREATE TABLE IF NOT EXISTS attempts(
          id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
          lesson_id INTEGER NOT NULL REFERENCES lessons(id), score INTEGER NOT NULL,
          total INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS completions(
          user_id INTEGER NOT NULL REFERENCES users(id), lesson_id INTEGER NOT NULL REFERENCES lessons(id),
          PRIMARY KEY(user_id,lesson_id));
        CREATE TABLE IF NOT EXISTS login_attempts(ip TEXT NOT NULL, attempted INTEGER NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_login_attempts ON login_attempts(ip,attempted);
        CREATE TABLE IF NOT EXISTS password_resets(
          token_hash TEXT PRIMARY KEY,
          user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          expires INTEGER NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_password_resets_user ON password_resets(user_id);
        CREATE TABLE IF NOT EXISTS recovery_requests(
          user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
          requested_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS recovery_attempts(
          ip TEXT NOT NULL, identity_hash TEXT NOT NULL, attempted INTEGER NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_recovery_attempts ON recovery_attempts(attempted);
        CREATE INDEX IF NOT EXISTS idx_lessons_course ON lessons(course_id);
        CREATE INDEX IF NOT EXISTS idx_attempts_user ON attempts(user_id);
        CREATE TABLE IF NOT EXISTS orders(
          id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
          course_id INTEGER NOT NULL REFERENCES courses(id),
          price_at_order INTEGER NOT NULL CHECK(price_at_order>=0),
          status TEXT NOT NULL DEFAULT 'new' CHECK(status IN ('new','confirmed','cancelled')),
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id);
        CREATE UNIQUE INDEX IF NOT EXISTS idx_orders_pending ON orders(user_id,course_id) WHERE status='new';
        ''')
        # Safe migration: preserve existing accounts and their email logins.
        if 'username' not in {row['name'] for row in c.execute('PRAGMA table_info(users)')}:
            c.execute('ALTER TABLE users ADD COLUMN username TEXT COLLATE NOCASE')
        c.execute('UPDATE users SET username=email WHERE username IS NULL')
        c.execute('CREATE UNIQUE INDEX IF NOT EXISTS idx_users_username ON users(username COLLATE NOCASE)')
        # Editable copy for the homepage course cards and carousel.
        course_columns = {row['name'] for row in c.execute('PRAGMA table_info(courses)')}
        for column in ('hero_badge', 'hero_title', 'hero_caption'):
            if column not in course_columns:
                c.execute(f"ALTER TABLE courses ADD COLUMN {column} TEXT NOT NULL DEFAULT ''")
        if c.execute('SELECT COUNT(*) FROM courses').fetchone()[0] == 0:
            from .seed import seed
            seed(c)

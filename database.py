import sqlite3
import sys
from contextlib import contextmanager
from pathlib import Path

# Determine the correct database location
if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
    DB_DIR = APP_DIR / "database"
    DB_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH = DB_DIR / "savings_system.db"
else:
    DB_PATH = Path(_file_).resolve().parent / "savings_system.db"


@contextmanager
def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("PRAGMA busy_timeout = 5000")
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def initialize_database():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT NOT NULL UNIQUE COLLATE NOCASE
            CHECK(length(trim(username)) > 0),
          password_hash TEXT NOT NULL,
          role TEXT NOT NULL CHECK(role IN ('administrator','treasurer','student')),
          active INTEGER NOT NULL DEFAULT 1,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS students(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL UNIQUE REFERENCES users(id),
          full_name TEXT NOT NULL CHECK(length(trim(full_name)) > 0),
          student_number TEXT NOT NULL UNIQUE CHECK(length(trim(student_number)) > 0),
          email TEXT NOT NULL CHECK(length(trim(email)) > 0),
          phone TEXT DEFAULT '',
          registration_status TEXT NOT NULL DEFAULT 'pending'
            CHECK(registration_status IN ('pending','approved','rejected')),
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS accounts(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          student_id INTEGER NOT NULL REFERENCES students(id),
          account_number TEXT NOT NULL UNIQUE CHECK(length(trim(account_number)) > 0),
          account_type TEXT NOT NULL CHECK(account_type IN ('regular','fixed')),
          balance REAL NOT NULL DEFAULT 0 CHECK(balance >= 0),
          status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','closed')),
          opened_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS requests(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          student_id INTEGER NOT NULL REFERENCES students(id),
          account_id INTEGER NOT NULL REFERENCES accounts(id),
          request_type TEXT NOT NULL CHECK(request_type IN ('deposit','withdrawal')),
          amount REAL NOT NULL CHECK(amount > 0),
          note TEXT DEFAULT '',
          status TEXT NOT NULL DEFAULT 'pending'
            CHECK(status IN ('pending','approved','rejected')),
          reviewed_by INTEGER REFERENCES users(id),
          reviewed_at TEXT,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS transactions(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          account_id INTEGER NOT NULL REFERENCES accounts(id),
          request_id INTEGER NOT NULL UNIQUE REFERENCES requests(id),
          transaction_type TEXT NOT NULL CHECK(transaction_type IN ('deposit','withdrawal')),
          amount REAL NOT NULL CHECK(amount > 0),
          balance_after REAL NOT NULL CHECK(balance_after >= 0),
          recorded_by INTEGER NOT NULL REFERENCES users(id),
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS audit_logs(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER REFERENCES users(id),
          action TEXT NOT NULL,
          details TEXT DEFAULT '',
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TRIGGER IF NOT EXISTS students_nonempty_name_insert
        BEFORE INSERT ON students
        WHEN NEW.full_name IS NULL OR length(trim(NEW.full_name)) = 0
        BEGIN
          SELECT RAISE(ABORT, 'Student name cannot be empty.');
        END;

        CREATE TRIGGER IF NOT EXISTS students_nonempty_name_update
        BEFORE UPDATE OF full_name ON students
        WHEN NEW.full_name IS NULL OR length(trim(NEW.full_name)) = 0
        BEGIN
          SELECT RAISE(ABORT, 'Student name cannot be empty.');
        END;

        CREATE INDEX IF NOT EXISTS idx_students_status
        ON students(registration_status);

        CREATE INDEX IF NOT EXISTS idx_requests_status
        ON requests(status);

        CREATE INDEX IF NOT EXISTS idx_transactions_account
        ON transactions(account_id);
        """)
import sqlite3
import tempfile
import unittest
from pathlib import Path

import database as db
from cli import TerminalApp
from accounts import (
    DepositRequest,
    FixedSavingsAccount,
    RegularSavingsAccount,
    WithdrawalRequest,
)
from bank import ManagementService, TransactionService
from database import connect, initialize_database
from users import (
    Administrator,
    AuthService,
    Person,
    Student,
    Treasurer,
)


class OOPModelTests(unittest.TestCase):
    def test_person_is_abstract(self):
        with self.assertRaises(TypeError):
            Person("Someone")

    def test_inheritance_and_roles(self):
        self.assertIsInstance(Student("A Student", "S001"), Person)
        self.assertEqual(Administrator("Admin", "admin").describe_role(), "Administrator")
        self.assertEqual(Treasurer("Teller", "teller").describe_role(), "Treasurer")

    def test_polymorphic_transactions(self):
        regular = RegularSavingsAccount("A1", 100)
        requests = (DepositRequest(25), WithdrawalRequest(20))
        balances = [request.apply(regular) for request in requests]
        self.assertEqual(balances, [125, 105])

    def test_fixed_account_restricts_withdrawal(self):
        fixed = FixedSavingsAccount("F1", 100)
        with self.assertRaises(ValueError):
            WithdrawalRequest(10).apply(fixed)

    def test_validation(self):
        with self.assertRaises(ValueError):
            Student(" ", "S001")
        with self.assertRaises(ValueError):
            Student(None, "S001")
        with self.assertRaises(ValueError):
            DepositRequest(-1)
        with self.assertRaises(ValueError):
            DepositRequest(-0.001)
        with self.assertRaises(ValueError):
            RegularSavingsAccount("A2", -1)
        with self.assertRaises(ValueError):
            RegularSavingsAccount(" ", 0)
        with self.assertRaises(ValueError):
            DepositRequest(float("inf"))
        with self.assertRaises(ValueError):
            DepositRequest(float("nan"))

    def test_account_state_is_read_only_and_cannot_overdraw(self):
        account = RegularSavingsAccount("A3", 25)
        with self.assertRaises(AttributeError):
            account.balance = 100
        with self.assertRaises(ValueError):
            account.withdraw(26)
        self.assertEqual(account.balance, 25)

    def test_deposit_overflow_does_not_corrupt_balance(self):
        account = RegularSavingsAccount("A4", 1e308)
        with self.assertRaises(ValueError):
            account.deposit(1e308)
        self.assertEqual(account.balance, 1e308)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        db.DB_PATH = Path(self.temp.name) / "test.sqlite"
        initialize_database()
        AuthService.ensure_default_admin()
        self.admin = AuthService.login("admin", "Admin@12345")
        AuthService.register_student(
            "student1", "Student@123", "Test Student", "S001", "test@example.com"
        )
        with connect() as con:
            self.student = dict(
                con.execute("SELECT * FROM users WHERE username='student1'").fetchone()
            )
            self.student_id = con.execute(
                "SELECT id FROM students WHERE user_id=?", (self.student["id"],)
            ).fetchone()[0]

    def tearDown(self):
        self.temp.cleanup()

    def test_admin_can_register_student_pending_approval(self):
        student_id = ManagementService.register_student(
            "created1",
            "Created@123",
            "Created Student",
            "S002",
            "created@example.com",
            "555-0100",
            self.admin,
        )
        with connect() as con:
            row = con.execute(
                """SELECT s.registration_status,u.username FROM students s
                   JOIN users u ON u.id=s.user_id WHERE s.id=?""",
                (student_id,),
            ).fetchone()
        self.assertEqual(row["username"], "created1")
        self.assertEqual(row["registration_status"], "pending")

    def test_student_cannot_register_another_student(self):
        with self.assertRaises(PermissionError):
            ManagementService.register_student(
                "created1",
                "Created@123",
                "Created Student",
                "S002",
                "created@example.com",
                "",
                self.student,
            )

    def test_admin_can_reset_student_password_and_reset_is_audited(self):
        with self.assertRaises(PermissionError):
            ManagementService.reset_student_password(
                "student1", "Changed@123", self.student
            )

        ManagementService.reset_student_password(
            "student1", "Changed@123", self.admin
        )

        self.assertIsNone(AuthService.login("student1", "Student@123"))
        self.assertEqual(
            AuthService.login("student1", "Changed@123")["role"], "student"
        )
        with connect() as connection:
            audit = connection.execute(
                """SELECT action,details FROM audit_logs
                   WHERE action='Student password reset'"""
            ).fetchone()
        self.assertEqual(audit["details"], "Student username student1")
        self.assertNotIn("Changed@123", audit["details"])

    def test_registration_rejects_missing_names(self):
        with self.assertRaises(ValueError):
            AuthService.register_student(
                "emptyname", "Student@123", None, "S002", "empty@example.com"
            )
        with self.assertRaises(ValueError):
            ManagementService.register_student(
                "emptyname",
                "Student@123",
                "   ",
                "S002",
                "empty@example.com",
                "",
                self.admin,
            )

    def test_approval_account_deposit_withdrawal_flow(self):
        ManagementService.review_student(self.student_id, "approved", self.admin)
        ManagementService.open_account(self.student_id, "regular", self.admin)
        account = TransactionService.student_accounts(self.student["id"])[0]
        TransactionService.submit_request(
            self.student["id"], account["id"], "deposit", 500, "test"
        )
        with connect() as con:
            request_id = con.execute("SELECT id FROM requests").fetchone()[0]
            self.assertEqual(con.execute("SELECT balance FROM accounts").fetchone()[0], 0)
        treasurer = {"id": self.admin["id"], "role": "treasurer"}
        TransactionService.review_request(request_id, "approved", treasurer)
        with connect() as con:
            self.assertEqual(con.execute("SELECT balance FROM accounts").fetchone()[0], 500)
        TransactionService.submit_request(
            self.student["id"], account["id"], "withdrawal", 100, ""
        )
        with connect() as con:
            request_id = con.execute(
                "SELECT id FROM requests ORDER BY id DESC"
            ).fetchone()[0]
        TransactionService.review_request(request_id, "approved", treasurer)
        with connect() as con:
            self.assertEqual(con.execute("SELECT balance FROM accounts").fetchone()[0], 400)
            self.assertEqual(con.execute("SELECT COUNT(*) FROM transactions").fetchone()[0], 2)

    def test_student_cannot_approve_registration(self):
        with self.assertRaises(PermissionError):
            ManagementService.review_student(self.student_id, "approved", self.student)

    def test_student_cannot_access_other_students_account(self):
        ManagementService.review_student(self.student_id, "approved", self.admin)
        ManagementService.open_account(self.student_id, "regular", self.admin)
        with connect() as con:
            account_id = con.execute("SELECT id FROM accounts").fetchone()[0]
        with self.assertRaises(PermissionError):
            TransactionService.submit_request(9999, account_id, "deposit", 10)

    def test_database_constraints_preserve_account_integrity(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with connect() as con:
                con.execute(
                    "UPDATE students SET full_name='   ' WHERE id=?",
                    (self.student_id,),
                )
        with self.assertRaises(sqlite3.IntegrityError):
            with connect() as con:
                con.execute(
                    """INSERT INTO accounts(student_id,account_number,account_type,balance)
                       VALUES(?,?,?,?)""",
                    (self.student_id, "NEGATIVE", "regular", -1),
                )
        with self.assertRaises(sqlite3.IntegrityError):
            with connect() as con:
                con.execute(
                    """INSERT INTO accounts(student_id,account_number,account_type)
                       VALUES(?,?,?)""",
                    (9999, "ORPHAN", "regular"),
                )

    def test_approval_cannot_overdraw_after_balance_changes(self):
        ManagementService.review_student(self.student_id, "approved", self.admin)
        ManagementService.open_account(self.student_id, "regular", self.admin)
        account = TransactionService.student_accounts(self.student["id"])[0]
        TransactionService.submit_request(
            self.student["id"], account["id"], "deposit", 100
        )
        with connect() as con:
            deposit_id = con.execute(
                "SELECT id FROM requests ORDER BY id DESC"
            ).fetchone()["id"]
        TransactionService.review_request(deposit_id, "approved", self.admin)

        for _ in range(2):
            TransactionService.submit_request(
                self.student["id"], account["id"], "withdrawal", 60
            )
        with connect() as con:
            withdrawal_ids = [
                row["id"]
                for row in con.execute(
                    "SELECT id FROM requests WHERE request_type='withdrawal' ORDER BY id"
                )
            ]

        TransactionService.review_request(withdrawal_ids[0], "approved", self.admin)
        with self.assertRaises(ValueError):
            TransactionService.review_request(withdrawal_ids[1], "approved", self.admin)

        with connect() as con:
            balance = con.execute(
                "SELECT balance FROM accounts WHERE id=?", (account["id"],)
            ).fetchone()["balance"]
            status = con.execute(
                "SELECT status FROM requests WHERE id=?", (withdrawal_ids[1],)
            ).fetchone()["status"]
        self.assertEqual(balance, 40)
        self.assertEqual(status, "pending")


class LegacySchemaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        db.DB_PATH = Path(self.temp.name) / "legacy.sqlite"

    def tearDown(self):
        self.temp.cleanup()

    def test_initialization_guards_names_in_an_existing_database(self):
        connection = sqlite3.connect(db.DB_PATH)
        try:
            connection.executescript(
                """
                CREATE TABLE users(
                  id INTEGER PRIMARY KEY,
                  username TEXT NOT NULL,
                  password_hash TEXT NOT NULL,
                  role TEXT NOT NULL,
                  active INTEGER NOT NULL DEFAULT 1,
                  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE students(
                  id INTEGER PRIMARY KEY,
                  user_id INTEGER NOT NULL REFERENCES users(id),
                  full_name TEXT NOT NULL,
                  student_number TEXT NOT NULL,
                  email TEXT NOT NULL,
                  phone TEXT DEFAULT '',
                  registration_status TEXT NOT NULL DEFAULT 'pending',
                  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                INSERT INTO users(username,password_hash,role)
                VALUES('legacy_student','hash','student');
                INSERT INTO students(user_id,full_name,student_number,email)
                VALUES(1,'Legacy Student','LS001','legacy@example.com');
                """
            )
        finally:
            connection.close()

        initialize_database()
        with self.assertRaises(sqlite3.IntegrityError):
            with connect() as connection:
                connection.execute(
                    "UPDATE students SET full_name=' ' WHERE id=1"
                )


class TerminalAppTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        db.DB_PATH = Path(self.temp.name) / "terminal.sqlite"

    def tearDown(self):
        self.temp.cleanup()

    def test_admin_registered_pending_student_cannot_sign_in(self):
        initialize_database()
        AuthService.ensure_default_admin()
        admin = AuthService.login("admin", "Admin@12345")
        ManagementService.register_student(
            "terminal_student",
            "Terminal@123",
            "Terminal Student",
            "TS001",
            "terminal@example.com",
            "",
            admin,
        )
        inputs = iter(("2", "terminal_student", "0"))
        passwords = iter(("Terminal@123",))
        output = []

        def read_input(prompt):
            output.append(prompt)
            return next(inputs)

        def read_password(prompt):
            output.append(prompt)
            return next(passwords)

        app = TerminalApp(
            input_fn=read_input,
            password_fn=read_password,
            output_fn=output.append,
        )

        app.run()

        self.assertIn(
            "Sign-in unavailable: student registration is not approved.", output
        )
        self.assertFalse(any("Register as a student" in line for line in output))
        with connect() as connection:
            status = connection.execute(
                """SELECT s.registration_status FROM students s
                   JOIN users u ON u.id=s.user_id
                   WHERE u.username='terminal_student'"""
            ).fetchone()["registration_status"]
        self.assertEqual(status, "pending")

    def test_approved_student_can_sign_in_from_student_option(self):
        initialize_database()
        AuthService.ensure_default_admin()
        AuthService.register_student(
            "approved_student",
            "Student@123",
            "Approved Student",
            "AS001",
            "approved@example.com",
        )
        with connect() as connection:
            student_id = connection.execute(
                """SELECT s.id FROM students s JOIN users u ON u.id=s.user_id
                   WHERE u.username='approved_student'"""
            ).fetchone()["id"]
        admin = AuthService.login("admin", "Admin@12345")
        ManagementService.review_student(student_id, "approved", admin)

        inputs = iter(("2", "approved_student", "0", "0"))
        output = []

        def read_input(prompt):
            output.append(prompt)
            return next(inputs)

        app = TerminalApp(
            input_fn=read_input,
            password_fn=lambda _prompt: "Student@123",
            output_fn=output.append,
        )

        app.run()

        self.assertIn("Signed in as approved_student (student).", output)
        self.assertIn("\nStudent menu", output)

    def test_admin_can_reset_student_password_from_terminal(self):
        initialize_database()
        AuthService.ensure_default_admin()
        AuthService.register_student(
            "reset_student",
            "Initial@123",
            "Reset Student",
            "RS001",
            "reset@example.com",
        )

        inputs = iter(
            (
                "1",
                "admin",
                "9",
                "reset_student",
                "9",
                "reset_student",
                "0",
                "0",
            )
        )
        passwords = iter(
            (
                "Admin@12345",
                "NewPass@123",
                "DoesNotMatch@123",
                "NewPass@123",
                "NewPass@123",
            )
        )
        output = []

        def read_input(prompt):
            output.append(prompt)
            return next(inputs)

        def read_password(prompt):
            output.append(prompt)
            return next(passwords)

        app = TerminalApp(
            input_fn=read_input,
            password_fn=read_password,
            output_fn=output.append,
        )

        app.run()

        self.assertIn("Passwords do not match. Password was not changed.", output)
        self.assertIn(
            "Student password reset. The student can now sign in with the new password.",
            output,
        )
        self.assertIsNone(AuthService.login("reset_student", "Initial@123"))
        self.assertIsNotNone(AuthService.login("reset_student", "NewPass@123"))


if __name__ == "__main__":
    unittest.main()
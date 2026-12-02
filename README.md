# Student Savings Management System

## Project title

**Student Savings Management System (SSMS)**

SSMS is a menu-driven Python application that runs in the terminal.
Administrators register and approve students, while students request savings
transactions and administrators or treasurers manage approval workflows. Python
classes model people, accounts, and transaction requests, while SQLite stores
users and financial records.

## Problem statement

Student savings activity needs a clear way to register account holders, record
deposit and withdrawal requests, control who may approve them, and preserve an
accurate balance and transaction history. Updating balances directly makes it
hard to verify who requested or approved a change. SSMS uses an approval
workflow: submitting a request does not change the balance; an authorized
administrator or treasurer reviews it, and an approved request updates the
balance and creates a transaction record.

## Scope and limitations

### Included

- Administrator-managed student registration and approval.
- Regular and fixed savings accounts.
- Deposit and withdrawal requests, with administrator or treasurer review.
- Student, administrator, and treasurer terminal menus.
- SQLite persistence, role checks, audit records, and integrity constraints.
- UML and object-oriented demonstrations for encapsulation, abstraction,
  inheritance, and polymorphism.

### Not currently implemented

- Interest calculation or interest rates.
- Overdraft limits; withdrawals cannot exceed the current balance.
- Transfers between accounts.
- A time-based lock-in period; fixed accounts currently disallow withdrawals.
- A dedicated `Transaction` Python class or a custom
  `InsufficientFundsError` exception.
- Loan applications, ATM features, or a graphical interface as the active
  application.

The `loan.py` file is only an outline. Ideas such as interest-bearing accounts,
overdraft limits, same-account transfer checks, and time-based lock-in periods
are future extensions, not current features.

## What the application does

- Students can sign in after approval, view their profile and savings
  information, and submit deposit or withdrawal requests.
- Administrators can approve or reject student registrations, open regular or
  fixed savings accounts, create treasurer logins, and review transaction
  requests.
- Administrators and treasurers can approve or reject transaction requests and
  view transaction history.
- Approved transactions update the account balance and create a transaction
  record. Submitting a request by itself does not change the balance.
- Fixed savings accounts do not permit withdrawals.
- Role checks, account ownership checks, and database constraints protect
  sensitive workflows and records.

## Requirements

- Python 3
- No third-party Python packages

Check that Python is available:

```powershell
python --version
```

## Run in the terminal

Open PowerShell or the VS Code integrated terminal in the project directory and
run:

```powershell
python main.py
```

The program displays text menus in the terminal; it does not open the Tkinter
window. Menu options depend on the signed-in role. Use `0` to sign out or exit.
Choose **1** to sign in as an administrator or treasurer, **2** to sign in as a
student, or **0** to exit. Student accounts are registered by an administrator
from the administrator menu and can sign in only after approval.

At startup, `main.py` initializes the SQLite schema and creates the initial
administrator account if one does not already exist:

| Username | Password |
| --- | --- |
| `admin` | `Admin@12345` |

There are no default student or treasurer accounts. An administrator registers
students and must approve their registration before they can sign in. An
approved student needs an account opened by an administrator before submitting
savings requests.

Typical first-run workflow:

1. Choose **1** to sign in as the administrator using the default credentials
   below.
2. Choose **Register a student** in the administrator menu and enter the
   student's login and profile details.
3. Choose **Review student registrations** and approve that student.
4. Choose **Open a savings account** and select `regular` or `fixed`.
5. The student chooses **2** at the main menu to sign in and submit a deposit
   or withdrawal request.
6. An administrator or treasurer approves or rejects the request.

The default administrator password is fixed in the source, and the application
does not provide an administrator password-change or recovery screen. An
administrator can reset a student's password from option **9** in the
administrator menu; the new password must be entered twice. The reset does not
approve a pending registration or reactivate an inactive account. Do not use
the default credentials for a real deployment or expose the application with
them unchanged.

## Roles

### Student

- View the savings dashboard, profile, requests, and completed transactions.
- Request deposits or withdrawals for their own active accounts.
- Track requests while they are pending, approved, or rejected.

Students cannot update their balance directly. Management must review and
approve a request before the balance changes.

### Administrator

- Review and approve or reject student registrations.
- Open a regular or fixed savings account for an approved student.
- Create treasurer accounts.
- Reset a student's password using the student username and a confirmed new
  password. The reset is audit-logged without storing the password in the log.
- Review transaction requests and view transaction history.

### Treasurer

- Review and approve or reject transaction requests.
- View transaction history.

Passwords must contain at least eight characters. Passwords are stored as
PBKDF2-HMAC-SHA256 hashes with randomly generated salts, not as plain text.

## Data storage and integrity

In a normal source-code run, the database is stored at
`savings_system.db` in the project directory. A packaged/frozen application
stores it in a `database` subdirectory next to the executable. The database
contains user accounts and savings records; keep it private and make backups
before replacing or moving it.

The schema includes:

- `users`: login names, password hashes, roles, and active status.
- `students`: student details and registration status.
- `accounts`: account numbers, account types, balances, and status.
- `requests`: deposit and withdrawal requests and their review status.
- `transactions`: approved account changes and resulting balances.
- `audit_logs`: records of management actions.

SQLite foreign keys, `CHECK` constraints, and indexes enforce data rules such as
valid roles and account types, positive transaction amounts, non-negative
balances, non-empty names, and valid references between records. Withdrawal
amounts are checked both when a request is submitted and when it is approved,
so a stale pending request cannot overdraw an account. Database operations
commit on success and roll back if an error occurs.

## Project files

| File | Purpose |
| --- | --- |
| `main.py` | Application entry point; starts the terminal interface. |
| `cli.py` | Interactive menus and terminal workflows for students, administrators, and treasurers. |
| `gui.py` | Legacy Tkinter interface; it is not launched by `main.py`. |
| `users.py` | Person, student, and staff classes, plus authentication. |
| `accounts.py` | Account classes and deposit/withdrawal request abstractions. |
| `bank.py` | Student/account management and transaction workflows. |
| `database.py` | SQLite schema, connection handling, and database location. |
| `validation.py` | Password hashing and verification. |
| `savings_system.db` | Local SQLite data file created or used by the application. |
| `m2_encapsulation_demo.py` | Small example of encapsulated account state and methods. |
| `m3_inheritance_demo.py` | Example of the person, student, and staff class hierarchy. |
| `m4_polymorphism_demo.py` | Example of transaction requests working with account types. |
| `m5_integrity_tests.py` | Model, database-integrity, authorization, and workflow tests. |
| `uml.py` | Generates the editable diagrams.net UML diagram XML. |
| `project_uml.xml` | Editable UML class diagram XML for diagrams.net / draw.io. |
| `loan.py` | Outline for a possible future loan feature; no loan behavior is implemented. |

## Key classes and modules

| Class or module | Responsibility |
| --- | --- |
| `Person` | Abstract base for people; validates and exposes a full name and optional ID. |
| `Student` | Adds a student number and the student role. |
| `Staff` | Adds a username; base for administrator and treasurer roles. |
| `Administrator`, `Treasurer` | Specialize staff role descriptions. |
| `Account` | Abstract savings account; encapsulates account number and balance, and validates deposits and withdrawals. |
| `RegularSavingsAccount`, `FixedSavingsAccount` | Implement different `can_withdraw()` policies. |
| `TransactionRequest` | Abstract request with a positive amount and an `apply(account)` contract. |
| `DepositRequest`, `WithdrawalRequest` | Apply a deposit or withdrawal through the account interface. |
| `AuthService` | Authenticates users and registers students. |
| `ManagementService` | Handles student approval, account opening, and treasurer creation. |
| `TransactionService` | Submits and reviews requests and records approved transactions. |
| `TerminalApp` | Displays menus and delegates work to the service classes. |

### Encapsulation, abstraction, and interface

In Python, a leading underscore such as `_balance` marks an attribute as
non-public by convention. `Account` exposes read-only `balance` and
`account_number` properties; callers change the balance through `deposit()` and
`withdraw()`, where validation is performed. The database independently
enforces constraints such as a non-negative balance.

An abstract class defines the interface that callers can rely on, while hiding
the implementation details. For example, callers can use `account.withdraw()`
without knowing how `RegularSavingsAccount` or `FixedSavingsAccount` decide
whether withdrawals are allowed. `Account`, `Person`, and `TransactionRequest`
are abstract: their subclasses must implement `can_withdraw()`,
`describe_role()`, or `apply(account)`. The terminal interface similarly calls
services instead of containing the SQL and account rules itself.

## UML class diagram

The editable `project_uml.xml` file shows the classes, attributes, methods,
abstract interfaces, dependencies, relationships, and multiplicities. Open
[app.diagrams.net](https://app.diagrams.net/), choose **File > Open From >
Device**, and select `project_uml.xml`.

Regenerate the diagram after changing the UML model in `uml.py`:

```powershell
python uml.py
```

The script writes `project_uml.xml` beside itself. The XML source remains in
that separate file; it is not embedded in this README.

### Relationship types

| Relationship | UML notation | Meaning | Project example or status |
| --- | --- | --- | --- |
| Inheritance / generalization | Hollow triangle (`<|--`) | A subclass is a specialized kind of its base class and inherits its interface/behavior. | `RegularSavingsAccount` and `FixedSavingsAccount` inherit from `Account`. |
| Association | Plain line (`--`) | Two types are related or collaborate, without implying ownership. | A transaction request is applied to an account. |
| Aggregation | Hollow diamond (`o--`) | A whole refers to parts that can exist or be managed independently. | A student is related to zero or more accounts; `accounts.student_id` stores the relationship. |
| Composition | Filled diamond (`*--`) | Strong whole-part ownership: the part's lifecycle is controlled by the whole. | No composition relationship is currently modeled. Transaction records are stored in SQLite and are not an in-memory object owned by `Account`. |
| Dependency | Dashed arrow (`..>`) | One class uses another temporarily, without owning it. | `TransactionService` creates/uses account and request objects. |
| Multiplicity | Labels such as `1`, `0..*` | States how many instances can participate in a relationship. | One account belongs to one student; one student can have zero or many accounts. |

The UML diagram uses aggregation for the student-account relationship because
the account is a separately stored record linked by a foreign key; the service
loads accounts when needed rather than keeping an account list inside `Student`.
Composition is explained here but intentionally not drawn: the code does not
give one Python object exclusive lifecycle ownership of another.

## 7. Inheritance and reuse (Milestone 3)

The project has three small hierarchies:

```text
Person (abstract)
├── Student
└── Staff
    ├── Administrator
    └── Treasurer

Account (abstract)
├── RegularSavingsAccount
└── FixedSavingsAccount

TransactionRequest (abstract)
├── DepositRequest
└── WithdrawalRequest
```

`Person` shares name/ID storage and name validation. `Account` shares account
number and balance state plus validated `deposit()` and `withdraw()` behavior.
`TransactionRequest` shares amount validation and the abstract
`apply(account)` interface.

The actual `Student` constructor reuses `Person` initialization with
`super().__init__()`:

```python
class Student(Person):
    def __init__(self, full_name, student_number, person_id=None):
        super().__init__(full_name, person_id)
        number = "" if student_number is None else str(student_number).strip()
        if not number:
            raise ValueError("Student number cannot be empty.")
        self._student_number = number
```

`RegularSavingsAccount` and `FixedSavingsAccount` currently specialize only
`can_withdraw()`: regular accounts allow it and fixed accounts reject it.
Transaction logging is **not** shared by an account base class; `TransactionService`
records approved operations in SQLite. Interest rates, overdraft limits, and
time-based lock-in periods are not implemented. They could be added as
specialized account data and behavior in a future version.

## 8. Inheritance risk and how it was avoided (Milestone 3)

A fragile or deep hierarchy can make a base-class change break many
specializations. The two account subclasses are only one level below `Account`,
and common balance behavior stays in that base class. The people hierarchy has
an intermediate `Staff` class to reuse the username; it remains short and role
workflows stay in services. Transactions are represented by request classes and
database rows, not by a `Transaction` object composed inside an account.
Therefore the project does **not** claim to use composition for `Transaction`;
the diagram and relationship table distinguish that from an association.

## 9. Polymorphism (Milestone 4)

Polymorphism means calling the same method on different subclasses and allowing
each subclass to provide its behavior. Both account classes share `withdraw()`;
the regular account permits a valid withdrawal while the fixed account rejects
it:

```python
from accounts import FixedSavingsAccount, RegularSavingsAccount

accounts = [
    RegularSavingsAccount("REG-001", 100),
    FixedSavingsAccount("FIX-001", 100),
]

for account in accounts:
    try:
        print(account.account_number, account.withdraw(10))
    except ValueError as error:
        print(account.account_number, error)
```

The regular account balance decreases; the fixed account raises a validation
error.
`DepositRequest` and `WithdrawalRequest` also implement the shared
`apply(account)` method, so the transaction service can process either request
through one interface.

Extensibility: a future `StudentAccount` could implement the `Account`
contract and be included in this loop without changing the loop itself. It
would inherit the validated `withdraw()` behavior and provide its own
`can_withdraw()` rule. There is no `StudentAccount` or
`calculate_interest()` method in the current project; interest would need to be
implemented before demonstrating interest polymorphism.

Run the working polymorphism demonstration with:

```powershell
python m4_polymorphism_demo.py
```

## 10. Data integrity (Milestone 5)

| Rule | Current enforcement |
| --- | --- |
| No negative account balance | `Account` rejects negative starting amounts; the `accounts.balance` SQLite `CHECK` constraint also requires `balance >= 0`. |
| No withdrawal beyond available funds | `Account.withdraw()` rejects an amount greater than the balance. Submission and final approval both check funds, so stale pending requests cannot collectively overdraw the account. |
| No non-positive transaction amount | Request objects and `TransactionService` require an amount greater than zero; SQLite checks `amount > 0`. |
| Fixed account cannot withdraw | `FixedSavingsAccount.can_withdraw()` returns `False`, and withdrawal is rejected. |
| No transaction against a closed account | Request submission and approval only select accounts with `status='active'`. |
| No transfer to the same account | Not applicable: transfers are not implemented. |
| No empty student name | Model validation and SQLite constraints/triggers reject empty names. |

The current insufficient-funds path raises the built-in `ValueError`:

```python
if amount > self._balance:
    raise ValueError("Insufficient funds.")
```

There is not currently a custom `InsufficientFundsError` class. If the project
later needs error types callers can handle separately, a custom exception could
be introduced like this:

```python
class InsufficientFundsError(ValueError):
    pass


if amount > self._balance:
    raise InsufficientFundsError("Insufficient funds.")
```

That snippet is a proposed extension, not code currently used by the app.

## 11. Live demo (Milestone 5)

Run the application live in the VS Code terminal:

```powershell
python main.py
```

Suggested demonstration sequence:

1. Sign in as `admin` using the default credentials shown in the Run section.
2. In the administrator menu, register a demo student and remember the
   username and password.
3. Approve the pending student registration and open a **regular** savings
   account.
4. The student chooses **2** at the main menu to sign in and submit a deposit
   request.
5. Sign back in as administrator or treasurer and approve the deposit; show that
   the balance changes only after approval.
6. Submit and approve a withdrawal that is less than the balance.
7. Attempt a withdrawal greater than the remaining balance and show the
   insufficient-funds error. It should not change the balance.
8. Run `python m4_polymorphism_demo.py` to show the same account interface
   behaving differently for regular and fixed accounts.

Interest cannot be demonstrated because interest calculation is not part of
the current model. Keep screenshots of the UML and successful terminal output
as a backup, but demonstrate the working program live. Use fictional test data
and do not show real student information.

## 12. Testing and conclusion (Milestone 5)

Run the automated model, workflow, and integrity tests:

```powershell
python -m unittest m5_integrity_tests
```

The latest run completed **20 tests successfully** (`Ran 20 tests ... OK`).
Coverage includes:

- Valid deposits and withdrawals, student registration, account opening, and
  transaction approval.
- Invalid empty names, negative/non-finite amounts, negative starting
  balances, and attempts to overdraw.
- Fixed-account withdrawal restrictions, authorization, read-only balance
  properties, database foreign keys, and database name/balance constraints.
- Two withdrawals that are each valid when submitted but cannot both be
  approved against the same balance.
- Administrator-managed registration, pending-student sign-in rejection, and
  approved-student sign-in.
- Administrator-only student password reset, mismatch confirmation handling,
  and auditing that excludes the new password.

The tests use temporary SQLite databases, so they do not modify the normal
`savings_system.db`. Interest, transfers, overdraft limits, and a custom
exception are not claimed as tested because they are not implemented.

### Conclusion and possible extensions

Encapsulation protects account state; abstraction defines `Account`,
`Person`, and request interfaces; inheritance reuses shared behavior in
specialized classes; polymorphism lets the services call shared methods while
account and request types behave differently. The approval workflow and
database constraints protect balances and transaction history.

Possible future work includes loan applications and repayments, an ATM
interface, interest-bearing accounts, same-account transfer checks, stronger
custom exception types, and deployment against a server database instead of
local SQLite.
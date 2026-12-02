import tkinter as tk
from tkinter import ttk, messagebox
from bank import ManagementService, TransactionService
from database import connect
from users import AuthService

BG, WHITE, GREEN, DARK, TEXT = "#f3f7f5", "#ffffff", "#087f5b", "#064e3b", "#173b32"
MUTED, BORDER, PALE_GREEN = "#71817b", "#dce8e2", "#e5f3ec"

class SavingsApp(tk.Tk):
    def _init_(self):
        super()._init_()
        self.title("Student Savings Management System")
        self.geometry("1180x760")
        self.minsize(980, 650)
        self.configure(bg=BG)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", rowheight=29, font=("Segoe UI", 9),
                        background=WHITE, fieldbackground=WHITE)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#e4eee9")
        self.user = None
        self.page_history = []
        self.nav_buttons = {}
        self.show_login()

    def clear(self):
        for w in self.winfo_children(): w.destroy()

    def field(self, parent, label, show=None):
        tk.Label(parent, text=label, bg=WHITE, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(8, 3))
        e = tk.Entry(parent, show=show, font=("Segoe UI", 11), relief="solid", bd=1)
        e.pack(fill="x", ipady=7)
        return e

    def show_login(self):
        self.clear()
        panel = tk.Frame(self, bg=WHITE, padx=42, pady=34, highlightbackground="#dce8e2", highlightthickness=1)
        panel.place(relx=.5, rely=.5, anchor="center", width=440, height=520)
        tk.Label(panel, text="SSMS", bg=WHITE, fg=GREEN, font=("Segoe UI", 30, "bold")).pack()
        tk.Label(panel, text="STUDENT SAVINGS MANAGEMENT SYSTEM", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 9, "bold")).pack(pady=(0, 24))
        tk.Label(panel, text="Welcome back", bg=WHITE, fg=TEXT, font=("Segoe UI", 19, "bold")).pack(anchor="w")
        tk.Label(panel, text="Choose your account type and sign in to continue.",
                 bg=WHITE, fg="#71817b").pack(anchor="w", pady=(2, 12))
        tk.Label(panel, text="Sign in as", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(4, 4))
        self.login_role = tk.StringVar(value="student")
        role_picker = tk.Frame(panel, bg=WHITE)
        role_picker.pack(fill="x", pady=(0, 6))
        for label, value in (("Student", "student"), ("Admin", "administrator"),
                             ("Treasurer", "treasurer")):
            ttk.Radiobutton(role_picker, text=label, variable=self.login_role,
                            value=value).pack(side="left", padx=(0, 18))
        self.login_username = self.field(panel, "Username")
        self.login_password = self.field(panel, "Password", "•")
        self.login_button = tk.Button(panel, text="SIGN IN AS STUDENT", command=self.login, bg=GREEN, fg="white",
                                      activebackground=DARK, relief="flat", font=("Segoe UI", 10, "bold"),
                                      cursor="hand2")
        self.login_button.pack(fill="x", pady=(18, 10), ipady=8)
        self.login_role.trace_add("write", self.update_login_button)
        tk.Button(panel, text="Register as a student", command=self.registration_window,
                  bg=WHITE, fg=GREEN, relief="flat", font=("Segoe UI", 10, "bold")).pack()
        tk.Label(panel, text="Initial administrator: admin  |  Admin@12345",
                 bg=WHITE, fg="#84938d", font=("Segoe UI", 8)).pack(side="bottom", pady=6)

    def update_login_button(self, *_):
        role = self.login_role.get()
        role_label = {"student": "STUDENT", "administrator": "ADMIN",
                      "treasurer": "TREASURER"}[role]
        self.login_button.configure(text=f"SIGN IN AS {role_label}")

    def login(self):
        user = AuthService.login(self.login_username.get(), self.login_password.get())
        if not user:
            messagebox.showerror("Sign in failed", "Incorrect username or password, or inactive account.")
            return
        selected_role = self.login_role.get()
        if user["role"] != selected_role:
            expected = {"student": "student", "administrator": "admin",
                        "treasurer": "treasurer"}[selected_role]
            messagebox.showerror(
                "Account type mismatch",
                f"This account cannot sign in using the {expected} option. Choose the correct sign-in type.")
            return
        if user["role"] == "student":
            with connect() as con:
                row = con.execute("SELECT registration_status FROM students WHERE user_id=?", (user["id"],)).fetchone()
            if not row or row["registration_status"] != "approved":
                messagebox.showwarning("Registration pending", "Your registration must be approved before sign-in.")
                return
        self.user = user
        self.dashboard()

    def registration_window(self):
        win = tk.Toplevel(self); win.title("Student Registration"); win.geometry("440x570"); win.configure(bg=WHITE)
        box = tk.Frame(win, bg=WHITE, padx=28, pady=20); box.pack(fill="both", expand=True)
        tk.Label(box, text="Student Registration", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", pady=(0, 8))
        fields = {}
        for label in ("Full name", "Student number", "Email", "Phone", "Username", "Password"):
            fields[label] = self.field(box, label, "•" if label == "Password" else None)
        def submit():
            try:
                AuthService.register_student(fields["Username"].get(), fields["Password"].get(),
                    fields["Full name"].get(), fields["Student number"].get(), fields["Email"].get(),
                    fields["Phone"].get())
                messagebox.showinfo("Submitted", "Registration submitted. Wait for administrator approval.")
                win.destroy()
            except Exception as exc: messagebox.showerror("Registration error", str(exc))
        tk.Button(box, text="SUBMIT REGISTRATION", command=submit, bg=GREEN, fg="white",
                  relief="flat").pack(fill="x", pady=15, ipady=7)

    def dashboard(self):
        self.clear()
        self.page_history = []
        shell = tk.Frame(self, bg=BG); shell.pack(fill="both", expand=True)
        side = tk.Frame(shell, bg=DARK, width=225); side.pack(side="left", fill="y"); side.pack_propagate(False)
        tk.Label(side, text="SSMS", bg=DARK, fg="white", font=("Segoe UI", 25, "bold")).pack(anchor="w", padx=22, pady=(24, 0))
        tk.Label(side, text="SAVINGS MANAGEMENT", bg=DARK, fg="#a7d9c3", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=23, pady=(0, 24))
        tk.Label(side, text=self.user["username"], bg=DARK, fg="white", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=22)
        tk.Label(side, text=self.user["role"].title(), bg=DARK, fg="#a7d9c3").pack(anchor="w", padx=22, pady=(0, 20))
        tk.Frame(side, bg="#286753", height=1).pack(fill="x", padx=18, pady=(0, 12))
        self.content = tk.Frame(shell, bg=BG, padx=26, pady=24); self.content.pack(side="left", fill="both", expand=True)
        if self.user["role"] == "student":
            nav = [("My Dashboard", self.student_home), ("My Requests", self.student_requests),
                   ("Approved Requests", self.approved_requests_page),
                   ("My Transactions", self.student_transactions), ("Request Deposit", lambda: self.request_money("deposit")),
                   ("Request Withdrawal", lambda: self.request_money("withdrawal")),
                   ("My Profile", self.profile_page)]
            home_label, home = "My Dashboard", self.student_home
        else:
            nav = [("Overview", self.admin_home), ("Student Records", self.student_records),
                   ("Transaction Requests", self.management_requests), ("Transaction History", self.transaction_history),
                   ("My Profile", self.profile_page)]
            if self.user["role"] == "administrator":
                nav += [("Register Student", self.admin_register_student),
                        ("Registration Approvals", self.registration_approvals),
                        ("Open Savings Account", self.open_account), ("Create Treasurer", self.create_treasurer)]
            home_label, home = "Overview", self.admin_home
        self.current_page = home
        self.active_nav = home_label
        self.nav_buttons = {}
        for label, cmd in nav:
            is_action = label in ("Request Deposit", "Request Withdrawal", "Register Student",
                                  "Open Savings Account", "Create Treasurer")
            command = cmd if is_action else lambda callback=cmd, name=label: self.navigate(callback, name)
            button = tk.Button(side, text=label, command=command,
                               bg=DARK, fg="white", activebackground=GREEN, activeforeground="white",
                               relief="flat", anchor="w", padx=20, cursor="hand2")
            button.pack(fill="x", ipady=9)
            self.nav_buttons[label] = button
        tk.Button(side, text="Sign out", command=self.logout, bg="#0b6b50", fg="white",
                  relief="flat", anchor="w", padx=20, cursor="hand2").pack(side="bottom", fill="x", ipady=12)
        self.refresh_nav()
        home()

    def navigate(self, callback, label=None):
        if callback != self.current_page:
            self.page_history.append(self.current_page)
            self.current_page = callback
        if label:
            self.active_nav = next(
                (name for name in self.nav_buttons
                 if self._nav_callback(name) == callback),
                label)
            self.refresh_nav()
        callback()

    def go_back(self):
        if self.page_history:
            self.current_page = self.page_history.pop()
            self.active_nav = next(
                (label for label in self.nav_buttons
                 if self._nav_callback(label) == self.current_page),
                self.active_nav)
            self.refresh_nav()
            self.current_page()

    def _nav_callback(self, label):
        routes = {
            "My Dashboard": self.student_home,
            "Overview": self.admin_home,
            "My Requests": self.student_requests,
            "Approved Requests": self.approved_requests_page,
            "My Transactions": self.student_transactions,
            "Student Records": self.student_records,
            "Transaction Requests": self.management_requests,
            "Transaction History": self.transaction_history,
            "Registration Approvals": self.registration_approvals,
            "My Profile": self.profile_page,
        }
        return routes.get(label)

    def refresh_nav(self):
        for label, button in self.nav_buttons.items():
            active = label == self.active_nav
            button.configure(bg=GREEN if active else DARK,
                             activebackground=GREEN if active else "#0b6b50")

    def page(self, title, subtitle=""):
        for w in self.content.winfo_children(): w.destroy()
        header = tk.Frame(self.content, bg=BG)
        header.pack(fill="x", pady=(0, 18))
        back = tk.Button(header, text="←", command=self.go_back, bg=WHITE, fg=DARK,
                         activebackground=PALE_GREEN, relief="flat", font=("Segoe UI", 16, "bold"),
                         cursor="hand2", state="normal" if self.page_history else "disabled")
        back.pack(side="left", padx=(0, 14), ipadx=8, ipady=2)
        heading = tk.Frame(header, bg=BG)
        heading.pack(side="left", fill="x", expand=True)
        tk.Label(heading, text=title, bg=BG, fg=DARK, font=("Segoe UI", 21, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(heading, text=subtitle, bg=BG, fg="#687b73").pack(anchor="w", pady=(3, 0))
        tk.Button(header, text="My Profile", command=lambda: self.navigate(self.profile_page, "My Profile"),
                  bg=WHITE, fg=GREEN, activebackground=PALE_GREEN, relief="flat",
                  font=("Segoe UI", 9, "bold"), cursor="hand2").pack(side="right", padx=(10, 0), ipady=7, ipadx=10)
        return self.content

    def table(self, title, subtitle, cols, rows):
        p = self.page(title, subtitle)
        frame = tk.Frame(p, bg=WHITE, padx=8, pady=8); frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c.replace("_", " ").title())
            tree.column(c, width=max(95, 820 // len(cols)), anchor="w")
        sy = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sy.set); tree.pack(side="left", fill="both", expand=True); sy.pack(side="right", fill="y")
        for r in rows: tree.insert("", "end", values=[r[c] if r[c] is not None else "" for c in cols])
        return p, tree

    def admin_home(self):
        p = self.page("Overview", "Your savings management workspace at a glance.")
        data = ManagementService.summary()
        greeting = tk.Frame(p, bg=DARK, padx=20, pady=17)
        greeting.pack(fill="x", pady=(0, 16))
        tk.Label(greeting, text=f"Welcome back, {self.user['username']}",
                 bg=DARK, fg="white", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(greeting, text="Here is the latest activity across the savings system.",
                 bg=DARK, fg="#c3ded2").pack(anchor="w", pady=(4, 0))
        cards = tk.Frame(p, bg=BG); cards.pack(fill="x", pady=18)
        for label, value in [("Approved students", data["students"]), ("Active accounts", data["accounts"]),
                             ("Total savings", f"UGX {data['savings']:,.2f}"), ("Pending requests", data["pending"])]:
            c = tk.Frame(cards, bg=WHITE, padx=16, pady=18, highlightbackground="#dce8e2", highlightthickness=1)
            c.pack(side="left", fill="x", expand=True, padx=(0, 10))
            tk.Label(c, text=label.upper(), bg=WHITE, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
            tk.Label(c, text=value, bg=WHITE, fg=DARK, font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(7, 0))
        section = tk.Frame(p, bg=BG); section.pack(fill="x", pady=(8, 8))
        tk.Label(section, text="Quick access", bg=BG, fg=DARK,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 8))
        shortcuts = tk.Frame(section, bg=BG); shortcuts.pack(fill="x")
        actions = [
            ("Review requests", self.management_requests),
            ("Student records", self.student_records),
            ("Transaction history", self.transaction_history),
        ]
        if self.user["role"] == "administrator":
            actions.insert(0, ("Registration approvals", self.registration_approvals))
        for label, callback in actions:
            tk.Button(shortcuts, text=label, command=lambda fn=callback, name=label: self.navigate(fn, name),
                      bg=WHITE, fg=GREEN, activebackground=PALE_GREEN, relief="solid",
                      bd=1, font=("Segoe UI", 9, "bold"), cursor="hand2").pack(side="left", padx=(0, 9), ipady=10, ipadx=12)
        tk.Label(p, text="Recent transaction activity", bg=BG, fg=DARK,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(16, 8))
        frame = tk.Frame(p, bg=WHITE, padx=8, pady=8, highlightbackground=BORDER, highlightthickness=1)
        frame.pack(fill="both", expand=True)
        cols = ("full_name", "account_number", "transaction_type", "amount", "created_at")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=5)
        for col in cols:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, width=150, anchor="w")
        tree.pack(fill="both", expand=True)
        for row in TransactionService.all_transactions()[:5]:
            tree.insert("", "end", values=(row["full_name"], row["account_number"],
                                           row["transaction_type"].title(),
                                           f"UGX {row['amount']:,.2f}", row["created_at"]))
        if not tree.get_children():
            tk.Label(frame, text="No completed transactions yet.", bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 10)).place(relx=.5, rely=.5, anchor="center")

    def student_records(self):
        self.table("Student Records", "Student registration and savings account overview.",
                   ("full_name", "student_number", "email", "registration_status", "account_number", "balance"),
                   ManagementService.students())

    def registration_approvals(self):
        p, tree = self.table("Registration Approvals", "Select a pending student to approve or reject.",
            ("id", "full_name", "student_number", "email", "username"), ManagementService.pending_students())
        bar = tk.Frame(p, bg=BG); bar.pack(anchor="w", pady=10)
        def review(status):
            sel = tree.selection()
            if not sel: messagebox.showwarning("Select student", "Select a student first."); return
            sid = tree.item(sel[0])["values"][0]
            try:
                ManagementService.review_student(sid, status, self.user)
                self.registration_approvals()
            except Exception as e: messagebox.showerror("Error", str(e))
        tk.Button(bar, text="Approve", command=lambda: review("approved"), bg=GREEN, fg="white", relief="flat", padx=16).pack(side="left", padx=(0, 8))
        tk.Button(bar, text="Reject", command=lambda: review("rejected"), bg="#a63b3b", fg="white", relief="flat", padx=16).pack(side="left")

    def admin_register_student(self):
        win = tk.Toplevel(self)
        win.title("Register Student")
        win.geometry("440x570")
        win.configure(bg=WHITE)
        box = tk.Frame(win, bg=WHITE, padx=28, pady=20)
        box.pack(fill="both", expand=True)
        tk.Label(box, text="Register a student", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", pady=(0, 8))
        tk.Label(box, text="The new registration will need approval before the student can sign in.",
                 bg=WHITE, fg=MUTED, wraplength=360, justify="left").pack(anchor="w", pady=(0, 8))
        fields = {}
        for label in ("Full name", "Student number", "Email", "Phone", "Username", "Password"):
            fields[label] = self.field(box, label, "•" if label == "Password" else None)

        def submit():
            try:
                ManagementService.register_student(
                    fields["Username"].get(), fields["Password"].get(),
                    fields["Full name"].get(), fields["Student number"].get(),
                    fields["Email"].get(), fields["Phone"].get(), self.user)
                messagebox.showinfo(
                    "Student registered",
                    "The student has been registered. Approve the registration before they sign in.")
                win.destroy()
            except Exception as exc:
                messagebox.showerror("Registration error", str(exc))

        tk.Button(box, text="REGISTER STUDENT", command=submit, bg=GREEN, fg="white",
                  relief="flat", cursor="hand2").pack(fill="x", pady=15, ipady=7)

    def open_account(self):
        win = tk.Toplevel(self); win.title("Open Savings Account"); win.geometry("430x300"); win.configure(bg=WHITE)
        box = tk.Frame(win, bg=WHITE, padx=25, pady=22); box.pack(fill="both", expand=True)
        tk.Label(box, text="Open student savings account", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))
        with connect() as con:
            students = con.execute("""SELECT id,full_name,student_number FROM students
              WHERE registration_status='approved' ORDER BY full_name""").fetchall()
        options = [f"{s['id']} | {s['full_name']} ({s['student_number']})" for s in students]
        tk.Label(box, text="Approved student", bg=WHITE).pack(anchor="w")
        chosen = tk.StringVar(value=options[0] if options else "")
        ttk.Combobox(box, textvariable=chosen, values=options, state="readonly").pack(fill="x", pady=7)
        tk.Label(box, text="Account type", bg=WHITE).pack(anchor="w")
        kind = tk.StringVar(value="regular")
        ttk.Combobox(box, textvariable=kind, values=["regular", "fixed"], state="readonly").pack(fill="x", pady=7)
        def create():
            if not chosen.get(): messagebox.showwarning("No students", "No approved students available."); return
            try:
                number = ManagementService.open_account(int(chosen.get().split("|")[0]), kind.get(), self.user)
                messagebox.showinfo("Account opened", f"Account number: {number}"); win.destroy()
            except Exception as e: messagebox.showerror("Unable to open account", str(e))
        tk.Button(box, text="OPEN ACCOUNT", command=create, bg=GREEN, fg="white", relief="flat").pack(fill="x", pady=14, ipady=6)

    def management_requests(self):
        p, tree = self.table("Transaction Requests", "Review student deposit and withdrawal requests.",
            ("id", "full_name", "student_number", "account_number", "request_type", "amount", "status", "created_at"),
            TransactionService.requests())
        bar = tk.Frame(p, bg=BG); bar.pack(anchor="w", pady=10)
        def review(decision):
            sel = tree.selection()
            if not sel: messagebox.showwarning("Select request", "Select a request first."); return
            values = tree.item(sel[0])["values"]
            if values[6] != "pending": messagebox.showinfo("Already reviewed", "Only pending requests can be reviewed."); return
            try:
                TransactionService.review_request(values[0], decision, self.user)
                self.management_requests()
                messagebox.showinfo("Updated", f"Request {decision}.")
            except Exception as e: messagebox.showerror("Unable to process", str(e))
        tk.Button(bar, text="Approve", command=lambda: review("approved"), bg=GREEN, fg="white", relief="flat", padx=16).pack(side="left", padx=(0, 8))
        tk.Button(bar, text="Reject", command=lambda: review("rejected"), bg="#a63b3b", fg="white", relief="flat", padx=16).pack(side="left")

    def transaction_history(self):
        self.table("Transaction History", "Approved transactions only.",
            ("id", "full_name", "account_number", "transaction_type", "amount", "balance_after", "recorded_by_name", "created_at"),
            TransactionService.all_transactions())

    def create_treasurer(self):
        win = tk.Toplevel(self); win.title("Create Treasurer"); win.geometry("380x260"); win.configure(bg=WHITE)
        box = tk.Frame(win, bg=WHITE, padx=24, pady=20); box.pack(fill="both", expand=True)
        tk.Label(box, text="Create Treasurer Login", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))
        username = self.field(box, "Username")
        password = self.field(box, "Password", "•")
        def save():
            try:
                ManagementService.create_treasurer(username.get(), password.get(), self.user)
                messagebox.showinfo("Created", "Treasurer account created."); win.destroy()
            except Exception as e: messagebox.showerror("Unable to create account", str(e))
        tk.Button(box, text="CREATE ACCOUNT", command=save, bg=GREEN, fg="white", relief="flat").pack(fill="x", pady=12, ipady=6)

    def student_home(self):
        p = self.page("My Dashboard", "Your savings, requests and account activity in one place.")
        accounts = TransactionService.student_accounts(self.user["id"])
        requests = TransactionService.my_requests(self.user["id"])
        transactions = TransactionService.my_transactions(self.user["id"])
        total_savings = sum(float(account["balance"]) for account in accounts)
        pending_requests = sum(1 for request in requests if request["status"] == "pending")
        greeting = tk.Frame(p, bg=DARK, padx=20, pady=17)
        greeting.pack(fill="x", pady=(0, 14))
        tk.Label(greeting, text=f"Welcome back, {accounts[0]['full_name'] if accounts else self.user['username']}",
                 bg=DARK, fg="white", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(greeting, text="Track your savings and manage your account securely.",
                 bg=DARK, fg="#c3ded2").pack(anchor="w", pady=(4, 0))
        cards = tk.Frame(p, bg=BG); cards.pack(fill="x", pady=(0, 16))
        for label, value in (("TOTAL SAVINGS", f"UGX {total_savings:,.2f}"),
                             ("ACTIVE ACCOUNTS", len(accounts)),
                             ("PENDING REQUESTS", pending_requests),
                             ("APPROVED REQUESTS", sum(1 for request in requests
                                                       if request["status"] == "approved"))):
            card = tk.Frame(cards, bg=WHITE, padx=16, pady=14,
                            highlightbackground=BORDER, highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=(0, 10))
            tk.Label(card, text=label, bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w")
            tk.Label(card, text=value, bg=WHITE, fg=DARK,
                     font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(6, 0))
        quick = tk.Frame(p, bg=BG); quick.pack(fill="x", pady=(0, 12))
        tk.Label(quick, text="Quick actions", bg=BG, fg=DARK,
                 font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 12))
        for label, kind in (("Request deposit", "deposit"), ("Request withdrawal", "withdrawal")):
            tk.Button(quick, text=label, command=lambda request_type=kind: self.request_money(request_type),
                      bg=GREEN, fg="white", activebackground=DARK, relief="flat",
                      font=("Segoe UI", 9, "bold"), cursor="hand2").pack(side="left", padx=(0, 8), ipady=7, ipadx=10)
        if not accounts:
            tk.Label(p, text="Your registration is approved. Management has not opened your account yet.",
                     bg=PALE_GREEN, fg=DARK, padx=18, pady=18).pack(anchor="w", pady=8)
        for a in accounts:
            card = tk.Frame(p, bg=WHITE, padx=18, pady=12, highlightbackground=BORDER, highlightthickness=1)
            card.pack(fill="x", pady=5)
            tk.Label(card, text=f"{a['account_type'].title()} savings account",
                     bg=WHITE, fg=DARK, font=("Segoe UI", 10, "bold")).pack(side="left")
            tk.Label(card, text=a["account_number"], bg=WHITE, fg=MUTED).pack(side="left", padx=18)
            tk.Label(card, text=f"UGX {a['balance']:,.2f}", bg=WHITE, fg=GREEN,
                     font=("Segoe UI", 12, "bold")).pack(side="right")
        tk.Label(p, text="Recent transactions", bg=BG, fg=DARK,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(14, 7))
        frame = tk.Frame(p, bg=WHITE, padx=8, pady=8, highlightbackground=BORDER, highlightthickness=1)
        frame.pack(fill="both", expand=True)
        cols = ("account_number", "transaction_type", "amount", "balance_after", "created_at")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=4)
        for col in cols:
            tree.heading(col, text=col.replace("_", " ").title())
            tree.column(col, width=145, anchor="w")
        tree.pack(fill="both", expand=True)
        for row in transactions[:5]:
            tree.insert("", "end", values=(row["account_number"], row["transaction_type"].title(),
                                           f"UGX {row['amount']:,.2f}",
                                           f"UGX {row['balance_after']:,.2f}", row["created_at"]))
        if not tree.get_children():
            tk.Label(frame, text="Your completed transactions will appear here.",
                     bg=WHITE, fg=MUTED, font=("Segoe UI", 10)).place(relx=.5, rely=.5, anchor="center")
        request_heading = tk.Frame(p, bg=BG)
        request_heading.pack(fill="x", pady=(12, 6))
        tk.Label(request_heading, text="Recent requests", bg=BG, fg=DARK,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        request_actions = tk.Frame(request_heading, bg=BG)
        request_actions.pack(side="right")
        tk.Button(request_actions, text="Approved", command=lambda: self.navigate(
            self.approved_requests_page, "Approved Requests"), bg=BG, fg=GREEN,
            activebackground=PALE_GREEN, relief="flat", cursor="hand2").pack(side="left", padx=(0, 8))
        tk.Button(request_actions, text="View all", command=lambda: self.navigate(
            self.student_requests, "My Requests"), bg=BG, fg=GREEN,
            activebackground=PALE_GREEN, relief="flat", cursor="hand2").pack(side="left")
        request_frame = tk.Frame(p, bg=WHITE, padx=8, pady=8,
                                 highlightbackground=BORDER, highlightthickness=1)
        request_frame.pack(fill="x")
        request_cols = ("request_type", "amount", "status", "created_at")
        request_tree = ttk.Treeview(request_frame, columns=request_cols, show="headings", height=3)
        for col in request_cols:
            request_tree.heading(col, text=col.replace("_", " ").title())
            request_tree.column(col, width=160, anchor="w")
        request_tree.pack(fill="x", expand=True)
        for request in requests[:4]:
            request_tree.insert("", "end", values=(
                request["request_type"].title(),
                f"UGX {request['amount']:,.2f}",
                request["status"].title(),
                request["created_at"],
            ))
        if not request_tree.get_children():
            tk.Label(request_frame, text="You have not submitted any requests yet.",
                     bg=WHITE, fg=MUTED, font=("Segoe UI", 10)).pack(pady=12)

    def profile_page(self):
        p = self.page("My Profile", "Your account information and access details.")
        with connect() as con:
            profile = con.execute("""SELECT u.username,u.role,u.active,u.created_at,
                    s.full_name,s.student_number,s.email,s.phone,s.registration_status
                FROM users u LEFT JOIN students s ON s.user_id=u.id WHERE u.id=?""",
                (self.user["id"],)).fetchone()
        if not profile:
            messagebox.showerror("Profile unavailable", "Your account profile could not be found.")
            return
        banner = tk.Frame(p, bg=DARK, padx=22, pady=18)
        banner.pack(fill="x", pady=(0, 16))
        display_name = profile["full_name"] or profile["username"]
        tk.Label(banner, text=display_name, bg=DARK, fg="white",
                 font=("Segoe UI", 17, "bold")).pack(anchor="w")
        tk.Label(banner, text=f"{profile['role'].title()} account  •  {profile['username']}",
                 bg=DARK, fg="#c3ded2", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))
        details = [
            ("Username", profile["username"]),
            ("Role", profile["role"].title()),
            ("Account status", "Active" if profile["active"] else "Inactive"),
            ("Member since", profile["created_at"]),
        ]
        if profile["role"] == "student":
            details.extend([
                ("Full name", profile["full_name"] or "—"),
                ("Student number", profile["student_number"] or "—"),
                ("Email", profile["email"] or "—"),
                ("Phone", profile["phone"] or "—"),
                ("Registration status", (profile["registration_status"] or "unknown").title()),
            ])
        grid = tk.Frame(p, bg=BG)
        grid.pack(fill="x")
        for index, (label, value) in enumerate(details):
            card = tk.Frame(grid, bg=WHITE, padx=16, pady=14,
                            highlightbackground=BORDER, highlightthickness=1)
            card.grid(row=index // 2, column=index % 2, sticky="ew", padx=(0, 10), pady=(0, 10))
            tk.Label(card, text=label.upper(), bg=WHITE, fg=MUTED,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w")
            tk.Label(card, text=value, bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 11)).pack(anchor="w", pady=(5, 0))
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

    def request_money(self, kind):
        accounts = TransactionService.student_accounts(self.user["id"])
        if not accounts: messagebox.showwarning("No account", "Management must open your account first."); return
        win = tk.Toplevel(self); win.title(f"Request {kind.title()}"); win.geometry("410x330"); win.configure(bg=WHITE)
        box = tk.Frame(win, bg=WHITE, padx=24, pady=20); box.pack(fill="both", expand=True)
        tk.Label(box, text=f"Request a {kind}", bg=WHITE, fg=DARK,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(0, 12))
        selected = tk.StringVar(value=accounts[0]["account_number"])
        tk.Label(box, text="Account", bg=WHITE).pack(anchor="w")
        ttk.Combobox(box, textvariable=selected, values=[a["account_number"] for a in accounts],
                     state="readonly").pack(fill="x", pady=6)
        tk.Label(box, text="Amount (UGX)", bg=WHITE).pack(anchor="w")
        amount = tk.Entry(box); amount.pack(fill="x", ipady=6, pady=6)
        tk.Label(box, text="Note (optional)", bg=WHITE).pack(anchor="w")
        note = tk.Entry(box); note.pack(fill="x", ipady=6, pady=6)
        def submit():
            try:
                a = next(x for x in accounts if x["account_number"] == selected.get())
                TransactionService.submit_request(self.user["id"], a["id"], kind, amount.get(), note.get())
                messagebox.showinfo("Submitted", "Your request is awaiting management review. Your balance has not changed.")
                win.destroy()
            except Exception as e: messagebox.showerror("Unable to submit", str(e))
        tk.Button(box, text="SUBMIT REQUEST", command=submit, bg=GREEN, fg="white", relief="flat").pack(fill="x", pady=12, ipady=6)

    def student_requests(self):
        self.table("My Requests", "Your requests and their current review status.",
            ("id", "account_number", "request_type", "amount", "note", "status", "created_at"),
            TransactionService.my_requests(self.user["id"]))

    def approved_requests_page(self):
        requests = [request for request in TransactionService.my_requests(self.user["id"])
                    if request["status"] == "approved"]
        self.table("Approved Requests", "Requests approved by management for your account(s).",
            ("id", "account_number", "request_type", "amount", "note", "reviewed_at", "created_at"),
            requests)

    def student_transactions(self):
        self.table("My Transactions", "Completed transactions belonging to your account(s).",
            ("id", "account_number", "transaction_type", "amount", "balance_after", "created_at"),
            TransactionService.my_transactions(self.user["id"]))

    def logout(self):
        self.user = None
        self.page_history = []
        self.nav_buttons = {}
        self.show_login()
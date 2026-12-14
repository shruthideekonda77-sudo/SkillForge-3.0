"""

SkillForge 3.0 — Personal Growth Ecosystem

Python + Tkinter/ttk + JSON + PBKDF2 password hashing + Pillow + Matplotlib



Run:

    python skillforge.py



Optional charts:

    pip install matplotlib pillow



Data is stored locally in:

    skillforge_data/accounts.json

    skillforge_data/users/<username>.json



This is a local desktop application. It does not send password-reset emails.

"""



import base64

import hashlib

import hmac

import json

import os

import secrets

import shutil

import tkinter as tk

from tkinter import ttk, messagebox, filedialog

from datetime import date, datetime

from pathlib import Path



try:

    from PIL import Image, ImageTk

except ImportError:

    Image = ImageTk = None



try:

    from matplotlib.figure import Figure

    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

except ImportError:

    Figure = FigureCanvasTkAgg = None





APP_DIR = Path(__file__).resolve().parent / "skillforge_data"

USERS_DIR = APP_DIR / "users"

ACCOUNTS_FILE = APP_DIR / "accounts.json"

APP_DIR.mkdir(exist_ok=True)

USERS_DIR.mkdir(exist_ok=True)



BG = "#F4F5FA"

NAV = "#171A36"

PURPLE = "#6558D3"

PURPLE_DARK = "#5044B5"

WHITE = "#FFFFFF"

TEXT = "#252743"

MUTED = "#77788A"

GREEN = "#20A477"

RED = "#C74755"



DEFAULT_DATA = {

    "profile": {"name": "", "email": "", "avatar": ""},

    "skills": [],

    "tasks": [],

    "goals": [],

    "sessions": [],

    "notes": [],

    "xp": 0,

    "streak": 0,

    "last_study_date": ""

}





def read_json(path, default):

    try:

        with open(path, "r", encoding="utf-8") as f:

            value = json.load(f)

        return value

    except (OSError, json.JSONDecodeError, TypeError):

        return default.copy() if isinstance(default, dict) else default





def write_json(path, value):

    path = Path(path)

    path.parent.mkdir(parents=True, exist_ok=True)

    temp = path.with_suffix(path.suffix + ".tmp")

    with open(temp, "w", encoding="utf-8") as f:

        json.dump(value, f, indent=2, ensure_ascii=False)

    os.replace(temp, path)





def load_accounts():

    value = read_json(ACCOUNTS_FILE, {})

    return value if isinstance(value, dict) else {}





def save_accounts(accounts):

    write_json(ACCOUNTS_FILE, accounts)





def hash_password(password, salt=None):

    salt = salt or secrets.token_bytes(16)

    digest = hashlib.pbkdf2_hmac(

        "sha256", password.encode("utf-8"), salt, 310_000

    )

    return {

        "salt": base64.b64encode(salt).decode("ascii"),

        "hash": base64.b64encode(digest).decode("ascii")

    }





def verify_password(password, saved):

    try:

        salt = base64.b64decode(saved["salt"])

        expected = base64.b64decode(saved["hash"])

        actual = hashlib.pbkdf2_hmac(

            "sha256", password.encode("utf-8"), salt, 310_000

        )

        return hmac.compare_digest(actual, expected)

    except (KeyError, ValueError, TypeError):

        return False





def normalize_username(username):

    return username.strip().lower()





class SkillForgeApp:

    def __init__(self, root):

        self.root = root

        self.root.title("SkillForge 3.0 | Personal Growth Ecosystem")

        self.root.geometry("1180x760")

        self.root.minsize(980, 650)

        self.root.configure(bg=BG)



        self.accounts = load_accounts()

        self.username = None

        self.data = None

        self.avatar_image = None

        self.content = None

        self.sidebar = None

        self.timer_job = None

        self.timer_running = False

        self.timer_seconds = 0

        self.timer_label = None



        style = ttk.Style()

        try:

            style.theme_use("clam")

        except tk.TclError:

            pass

        style.configure("Treeview", rowheight=29, font=("Segoe UI", 10))

        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

        style.configure(

            "Horizontal.TProgressbar",

            troughcolor="#E5E5F0",

            background=PURPLE

        )



        self.show_welcome()



    # ---------- Shared UI helpers ----------

    def clear_root(self):

        for widget in self.root.winfo_children():

            widget.destroy()



    def make_button(self, parent, text, command, color=PURPLE):

        return tk.Button(

            parent, text=text, command=command,

            bg=color, fg=WHITE, activebackground=PURPLE_DARK,

            activeforeground=WHITE, relief="flat", cursor="hand2",

            font=("Segoe UI", 10, "bold"), padx=16, pady=9

        )



    def field(self, parent, label, show=None):

        tk.Label(

            parent, text=label, bg=WHITE, fg=TEXT,

            font=("Segoe UI", 10, "bold")

        ).pack(anchor="w", pady=(10, 4))

        entry = ttk.Entry(parent, width=34, show=show)

        entry.pack(fill="x", ipady=6)

        return entry



    def auth_shell(self, title, subtitle):

        self.clear_root()

        outer = tk.Frame(self.root, bg=BG)

        outer.pack(fill="both", expand=True)

        panel = tk.Frame(outer, bg=WHITE, padx=42, pady=34)

        panel.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(

            panel, text="⚡ SkillForge", bg=WHITE, fg=PURPLE,

            font=("Segoe UI", 25, "bold")

        ).pack(pady=(0, 12))

        tk.Label(

            panel, text=title, bg=WHITE, fg=TEXT,

            font=("Segoe UI", 19, "bold")

        ).pack()

        tk.Label(

            panel, text=subtitle, bg=WHITE, fg=MUTED,

            font=("Segoe UI", 10), wraplength=360

        ).pack(pady=(5, 14))

        return panel



    def show_password_toggle(self, entry, variable):

        def toggle():

            entry.configure(show="" if variable.get() else "•")

        ttk.Checkbutton(

            entry.master, text="Show password",

            variable=variable, command=toggle

        ).pack(anchor="w", pady=(6, 0))



    # ---------- Authentication ----------

    def show_welcome(self):

        self.clear_root()

        frame = tk.Frame(self.root, bg=NAV)

        frame.pack(fill="both", expand=True)

        tk.Label(

            frame, text="⚡ SkillForge", bg=NAV, fg=WHITE,

            font=("Segoe UI", 36, "bold")

        ).pack(pady=(105, 12))

        tk.Label(

            frame, text="Your personal growth ecosystem",

            bg=NAV, fg="#C9C8E7", font=("Segoe UI", 16)

        ).pack()

        tk.Label(

            frame,

            text="Learn consistently. Build skills. Celebrate progress.",

            bg=NAV, fg=WHITE, font=("Segoe UI", 12)

        ).pack(pady=18)

        tk.Label(

            frame, text="“Small progress every day adds up to big results.”",

            bg=NAV, fg="#B9B6F0", font=("Segoe UI", 11, "italic")

        ).pack(pady=10)

        buttons = tk.Frame(frame, bg=NAV)

        buttons.pack(pady=24)

        self.make_button(

            buttons, "Get Started · Sign Up", self.show_signup

        ).pack(side="left", padx=8)

        self.make_button(

            buttons, "Login", self.show_login, color=GREEN

        ).pack(side="left", padx=8)



    def show_signup(self):

        panel = self.auth_shell(

            "Create your account",

            "Start your learning journey with SkillForge."

        )

        name = self.field(panel, "Full name")

        email = self.field(panel, "Email address")

        username = self.field(panel, "Username")

        password = self.field(panel, "Password", show="•")

        confirm = self.field(panel, "Confirm password", show="•")

        show_var = tk.BooleanVar(value=False)

        self.show_password_toggle(password, show_var)

        self.show_password_toggle(confirm, show_var)

        avatar_path = tk.StringVar(value="")



        avatar_row = tk.Frame(panel, bg=WHITE)

        avatar_row.pack(fill="x", pady=10)

        tk.Label(

            avatar_row, text="Profile picture (optional)",

            bg=WHITE, fg=MUTED

        ).pack(side="left")



        def choose_avatar():

            path = filedialog.askopenfilename(

                title="Choose profile picture",

                filetypes=[

                    ("Image files", ".png .jpg .jpeg .gif *.bmp"),

                    ("All files", ".")

                ]

            )

            if path:

                avatar_path.set(path)

                avatar_name.config(text=Path(path).name)



        self.make_button(

            avatar_row, "Choose", choose_avatar

        ).pack(side="right")

        avatar_name = tk.Label(

            panel, text="No picture selected", bg=WHITE, fg=MUTED

        )

        avatar_name.pack(anchor="w")



        def create_account():

            full_name = name.get().strip()

            mail = email.get().strip().lower()

            user = normalize_username(username.get())

            pwd = password.get()

            if not all([full_name, mail, user, pwd, confirm.get()]):

                messagebox.showerror("Missing details", "Fill in all required fields.")

                return

            if "@" not in mail or "." not in mail.rsplit("@", 1)[-1]:

                messagebox.showerror("Invalid email", "Enter a valid email address.")

                return

            if len(user) < 3 or any(c.isspace() for c in user):

                messagebox.showerror(

                    "Invalid username", "Username must be at least 3 characters and contain no spaces."

                )

                return

            if len(pwd) < 8:

                messagebox.showerror(

                    "Weak password", "Use at least 8 characters for your password."

                )

                return

            if pwd != confirm.get():

                messagebox.showerror("Password mismatch", "Passwords do not match.")

                return

            if user in self.accounts:

                messagebox.showerror("Account exists", "That username is already registered.")

                return

            if any(a.get("email", "").lower() == mail for a in self.accounts.values()):

                messagebox.showerror("Email exists", "That email is already registered.")

                return



            account = {

                "name": full_name,

                "email": mail,

                "password": hash_password(pwd),

                "recovery_code": secrets.token_hex(4).upper()

            }

            self.accounts[user] = account

            save_accounts(self.accounts)



            user_data = json.loads(json.dumps(DEFAULT_DATA))

            user_data["profile"] = {

                "name": full_name, "email": mail, "avatar": ""

            }

            if avatar_path.get():

                try:

                    source = Path(avatar_path.get())

                    ext = source.suffix.lower()

                    if ext not in {".png", ".jpg", ".jpeg", ".gif", ".bmp"}:

                        ext = ".png"

                    dest = USERS_DIR / f"{user}_avatar{ext}"

                    shutil.copy2(source, dest)

                    user_data["profile"]["avatar"] = str(dest)

                except OSError as exc:

                    messagebox.showwarning("Avatar", f"Could not copy image: {exc}")



            write_json(USERS_DIR / f"{user}.json", user_data)

            messagebox.showinfo(

                "Account created",

                "Your account was created.\n\n"

                f"Recovery code: {account['recovery_code']}\n\n"

                "Save this code somewhere safe. It is needed for local password recovery."

            )

            self.login_user(user)



        self.make_button(panel, "Create Account", create_account).pack(fill="x", pady=(18, 8))

        tk.Button(

            panel, text="Already have an account? Login",

            command=self.show_login, bg=WHITE, fg=PURPLE,

            relief="flat", cursor="hand2"

        ).pack()



    def show_login(self):

        panel = self.auth_shell("Welcome back", "Login to continue your progress.")

        identity = self.field(panel, "Email or username")

        password = self.field(panel, "Password", show="•")

        show_var = tk.BooleanVar(value=False)

        self.show_password_toggle(password, show_var)

        remember = tk.BooleanVar(value=False)

        ttk.Checkbutton(

            panel, text="Remember username on this device",

            variable=remember

        ).pack(anchor="w", pady=8)



        def login():

            ident = identity.get().strip().lower()

            user = ident if ident in self.accounts else None

            if not user:

                for key, account in self.accounts.items():

                    if account.get("email", "").lower() == ident:

                        user = key

                        break

            if not user or not verify_password(password.get(), self.accounts[user].get("password", {})):

                messagebox.showerror("Login failed", "Incorrect username/email or password.")

                return

            if remember.get():

                self.root.title(f"SkillForge 3.0 | {user}")

            self.login_user(user)



        self.make_button(panel, "Login", login).pack(fill="x", pady=(18, 8))

        tk.Button(

            panel, text="Forgot password?",

            command=self.show_forgot_password, bg=WHITE, fg=PURPLE,

            relief="flat", cursor="hand2"

        ).pack(pady=3)

        tk.Button(

            panel, text="Create a new account",

            command=self.show_signup, bg=WHITE, fg=MUTED,

            relief="flat", cursor="hand2"

        ).pack()



    def show_forgot_password(self):

        panel = self.auth_shell(

            "Reset password",

            "Use your registered email and recovery code. No email is sent."

        )

        email = self.field(panel, "Registered email")

        code = self.field(panel, "Recovery code")

        new_password = self.field(panel, "New password", show="•")

        confirm = self.field(panel, "Confirm new password", show="•")



        def reset_password():

            mail = email.get().strip().lower()

            user = next(

                (u for u, a in self.accounts.items()

                 if a.get("email", "").lower() == mail),

                None

            )

            if not user:

                messagebox.showerror("Not found", "No account uses that email.")

                return

            account = self.accounts[user]

            if not hmac.compare_digest(

                code.get().strip().upper(), account.get("recovery_code", "")

            ):

                messagebox.showerror("Invalid code", "Recovery code is incorrect.")

                return

            if len(new_password.get()) < 8:

                messagebox.showerror("Weak password", "Use at least 8 characters.")

                return

            if new_password.get() != confirm.get():

                messagebox.showerror("Mismatch", "Passwords do not match.")

                return

            account["password"] = hash_password(new_password.get())

            save_accounts(self.accounts)

            messagebox.showinfo("Password reset", "Password changed successfully.")

            self.show_login()



        self.make_button(panel, "Reset Password", reset_password).pack(fill="x", pady=(18, 8))

        tk.Button(

            panel, text="Back to Login", command=self.show_login,

            bg=WHITE, fg=PURPLE, relief="flat", cursor="hand2"

        ).pack()



    def login_user(self, username):

        self.username = username

        self.data = read_json(

            USERS_DIR / f"{username}.json",

            json.loads(json.dumps(DEFAULT_DATA))

        )

        for key, value in DEFAULT_DATA.items():

            if key not in self.data:

                self.data[key] = value.copy() if isinstance(value, (list, dict)) else value

        self.show_main_app()



    def logout(self):

        if messagebox.askyesno("Logout", "Log out of SkillForge?"):

            self.username = None

            self.data = None

            self.show_welcome()



    # ---------- Main application ----------

    def save(self):

        if self.username and self.data is not None:

            write_json(USERS_DIR / f"{self.username}.json", self.data)



    def show_main_app(self):

        self.clear_root()

        self.root.configure(bg=BG)

        self.sidebar = tk.Frame(self.root, bg=NAV, width=220)

        self.sidebar.pack(side="left", fill="y")

        self.sidebar.pack_propagate(False)

        tk.Label(

            self.sidebar, text="⚡ SkillForge",

            font=("Segoe UI", 22, "bold"), bg=NAV, fg=WHITE

        ).pack(pady=(24, 8))

        tk.Label(

            self.sidebar, text=f"Hi, {self.data['profile'].get('name', 'Learner')}",

            bg=NAV, fg="#C9C8E7", font=("Segoe UI", 10)

        ).pack(pady=(0, 18))



        self.content = tk.Frame(self.root, bg=BG)

        self.content.pack(side="right", fill="both", expand=True)



        pages = [

            ("Dashboard", self.dashboard),

            ("My Skills", self.skills_page),

            ("Tasks", self.tasks_page),

            ("Goals", self.goals_page),

            ("Study Sessions", self.study_page),

            ("Learning Notes", self.notes_page),

            ("Analytics", self.analytics_page),

            ("Profile", self.profile_page)

        ]

        for title, command in pages:

            tk.Button(

                self.sidebar, text=title, command=command,

                bg=NAV, fg=WHITE, activebackground=PURPLE,

                activeforeground=WHITE, relief="flat", anchor="w",

                padx=24, pady=11, font=("Segoe UI", 10),

                cursor="hand2"

            ).pack(fill="x")

        tk.Button(

            self.sidebar, text="Logout", command=self.logout,

            bg="#3A2445", fg=WHITE, relief="flat",

            anchor="w", padx=24, pady=11, cursor="hand2"

        ).pack(side="bottom", fill="x", pady=(0, 12))

        tk.Label(

            self.sidebar, text="PERSONAL GROWTH",

            bg=NAV, fg="#9698B5", font=("Segoe UI", 9, "bold")

        ).pack(side="bottom", pady=12)

        self.dashboard()



    def clear_content(self):

        if self.content:

            for widget in self.content.winfo_children():

                widget.destroy()



    def heading(self, title, subtitle="Manage your personal growth"):

        tk.Label(

            self.content, text=title, font=("Segoe UI", 25, "bold"),

            bg=BG, fg=TEXT

        ).pack(anchor="w", padx=28, pady=(22, 4))

        tk.Label(

            self.content, text=subtitle, font=("Segoe UI", 10),

            bg=BG, fg=MUTED

        ).pack(anchor="w", padx=30, pady=(0, 18))



    def table(self, columns):

        frame = tk.Frame(self.content, bg=BG)

        frame.pack(fill="both", expand=True, padx=28, pady=10)

        tree = ttk.Treeview(frame, columns=columns, show="headings")

        for col in columns:

            tree.heading(col, text=col)

            tree.column(col, width=140, anchor="center")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)

        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)

        scrollbar.pack(side="right", fill="y")

        return tree



    def actions(self, *buttons):

        frame = tk.Frame(self.content, bg=BG)

        frame.pack(pady=9)

        for label, command in buttons:

            self.make_button(frame, label, command).pack(side="left", padx=5)



    def selected_index(self, tree):

        selected = tree.selection()

        if not selected:

            messagebox.showwarning("Select item", "Select a row first.")

            return None

        return tree.index(selected[0])



    # ---------- Dashboard ----------

    def dashboard(self):

        self.clear_content()

        self.heading(

            f"Welcome back, {self.data['profile'].get('name', 'Learner')} 👋",

            "Your personal learning command center"

        )

        completed = sum(t.get("status") == "Completed" for t in self.data["tasks"])

        pending = len(self.data["tasks"]) - completed

        hours = sum(s.get("minutes", 0) for s in self.data["sessions"]) / 60

        stats = tk.Frame(self.content, bg=BG)

        stats.pack(fill="x", padx=20)

        for label, value in [

            ("Skills", len(self.data["skills"])),

            ("Completed Tasks", completed),

            ("Pending Tasks", pending),

            ("Study Hours", f"{hours:.1f}"),

            ("XP", self.data.get("xp", 0))

        ]:

            box = tk.Frame(stats, bg=WHITE, padx=14, pady=16)

            box.pack(side="left", fill="both", expand=True, padx=5)

            tk.Label(box, text=label, bg=WHITE, fg=MUTED).pack(anchor="w")

            tk.Label(

                box, text=str(value), bg=WHITE, fg=PURPLE,

                font=("Segoe UI", 21, "bold")

            ).pack(anchor="w", pady=(7, 0))



        level = self.data.get("xp", 0) // 100 + 1

        tk.Label(

            self.content, text=f"Level {level}  •  🔥 Study streak: {self.data.get('streak', 0)} day(s)",

            bg=BG, fg=TEXT, font=("Segoe UI", 13, "bold")

        ).pack(anchor="w", padx=30, pady=(20, 8))

        tk.Label(

            self.content, text="Your skills progress",

            bg=BG, fg=TEXT, font=("Segoe UI", 16, "bold")

        ).pack(anchor="w", padx=30, pady=(14, 8))

        for skill in self.data["skills"][:8]:

            row = tk.Frame(self.content, bg=BG)

            row.pack(fill="x", padx=35, pady=4)

            tk.Label(

                row, text=skill.get("name", "Skill"), width=22,

                anchor="w", bg=BG, fg=TEXT

            ).pack(side="left")

            bar = ttk.Progressbar(

                row, length=300, maximum=100,

                value=skill.get("progress", 0)

            )

            bar.pack(side="left", padx=10)

            tk.Label(

                row, text=f"{skill.get('progress', 0)}%",

                bg=BG, fg=PURPLE

            ).pack(side="left")

        tk.Label(

            self.content,

            text="“A little progress each day adds up to big results.” ✨",

            bg=BG, fg=PURPLE, font=("Segoe UI", 11, "italic")

        ).pack(anchor="w", padx=30, pady=24)



    # ---------- Skills ----------

    def skills_page(self):

        self.clear_content()

        self.heading("Skill Manager", "Build and monitor your skills")

        tree = self.table(("Name", "Category", "Level", "Progress"))



        def refresh():

            tree.delete(*tree.get_children())

            for s in self.data["skills"]:

                tree.insert("", "end", values=(

                    s.get("name", ""), s.get("category", ""),

                    s.get("level", ""), s.get("progress", 0)

                ))



        def add():

            name = simple_dialog("Add skill", "Skill name")

            if not name:

                return

            category = simple_dialog("Add skill", "Category")

            if not category:

                return

            level = simple_dialog("Add skill", "Level: Beginner / Intermediate / Advanced", "Beginner")

            if not level:

                return

            progress = number_dialog("Add skill", "Progress (0-100)", 0, 100)

            if progress is None:

                return

            self.data["skills"].append({

                "name": name, "category": category, "level": level,

                "progress": progress

            })

            self.save()

            refresh()

            self.dashboard_refresh()



        def edit():

            i = self.selected_index(tree)

            if i is None:

                return

            s = self.data["skills"][i]

            name = simple_dialog("Edit skill", "Name", s.get("name", ""))

            if name is None:

                return

            progress = number_dialog("Edit skill", "Progress (0-100)", 0, 100, s.get("progress", 0))

            if progress is None:

                return

            old = s.get("progress", 0)

            s["name"], s["progress"] = name, progress

            if old < 100 <= progress:

                self.data["xp"] += 50

                messagebox.showinfo("Achievement", "Skill completed! +50 XP ⭐")

            self.save()

            refresh()

            self.dashboard_refresh()



        def delete():

            i = self.selected_index(tree)

            if i is not None and messagebox.askyesno("Delete", "Delete selected skill?"):

                self.data["skills"].pop(i)

                self.save()

                refresh()

                self.dashboard_refresh()



        self.actions(("Add Skill", add), ("Edit Skill", edit), ("Delete Skill", delete))

        refresh()



    # ---------- Tasks ----------

    def tasks_page(self):

        self.clear_content()

        self.heading("Task Manager", "Organize your learning activities")

        tree = self.table(("Task", "Priority", "Deadline", "Status"))



        def refresh():

            tree.delete(*tree.get_children())

            for t in self.data["tasks"]:

                tree.insert("", "end", values=(

                    t.get("name", ""), t.get("priority", ""),

                    t.get("deadline", ""), t.get("status", "")

                ))



        def add():

            name = simple_dialog("New task", "Task name")

            if not name:

                return

            priority = simple_dialog("Priority", "High / Medium / Low", "Medium")

            if priority not in ("High", "Medium", "Low"):

                messagebox.showerror("Priority", "Choose High, Medium, or Low.")

                return

            deadline = simple_dialog("Deadline", "Date (YYYY-MM-DD)", str(date.today()))

            if not deadline:

                return

            try:

                datetime.strptime(deadline, "%Y-%m-%d")

            except ValueError:

                messagebox.showerror("Invalid date", "Use YYYY-MM-DD.")

                return

            self.data["tasks"].append({

                "name": name, "priority": priority,

                "deadline": deadline, "status": "Pending"

            })

            self.save()

            refresh()

            self.dashboard_refresh()



        def complete():

            i = self.selected_index(tree)

            if i is None:

                return

            task = self.data["tasks"][i]

            if task.get("status") != "Completed":

                task["status"] = "Completed"

                self.data["xp"] += 20

                messagebox.showinfo("Task completed", "+20 XP ⭐")

                self.save()

            refresh()

            self.dashboard_refresh()



        def delete():

            i = self.selected_index(tree)

            if i is not None and messagebox.askyesno("Delete", "Delete selected task?"):

                self.data["tasks"].pop(i)

                self.save()

                refresh()

                self.dashboard_refresh()



        self.actions(("Add Task", add), ("Mark Complete", complete), ("Delete", delete))

        refresh()



    # ---------- Goals ----------

    def goals_page(self):

        self.clear_content()

        self.heading("My Goals", "Set targets and celebrate milestones")

        tree = self.table(("Goal", "Target Date", "Status"))



        def refresh():

            tree.delete(*tree.get_children())

            for g in self.data["goals"]:

                tree.insert("", "end", values=(

                    g.get("name", ""), g.get("deadline", ""), g.get("status", "")

                ))



        def add():

            name = simple_dialog("New goal", "Goal name")

            if not name:

                return

            deadline = simple_dialog("Target date", "Date (YYYY-MM-DD)", str(date.today()))

            if not deadline:

                return

            try:

                datetime.strptime(deadline, "%Y-%m-%d")

            except ValueError:

                messagebox.showerror("Invalid date", "Use YYYY-MM-DD.")

                return

            self.data["goals"].append({

                "name": name, "deadline": deadline, "status": "In Progress"

            })

            self.save()

            refresh()



        def complete():

            i = self.selected_index(tree)

            if i is None:

                return

            goal = self.data["goals"][i]

            if goal.get("status") != "Completed":

                goal["status"] = "Completed"

                self.data["xp"] += 30

                self.save()

                messagebox.showinfo("Goal achieved", "+30 XP 🏆")

            refresh()

            self.dashboard_refresh()



        def delete():

            i = self.selected_index(tree)

            if i is not None and messagebox.askyesno("Delete", "Delete selected goal?"):

                self.data["goals"].pop(i)

                self.save()

                refresh()



        self.actions(("Add Goal", add), ("Complete Goal", complete), ("Delete", delete))

        refresh()



    # ---------- Notes ----------

    def notes_page(self):
        self.clear_content()
        self.heading(
            "Learning Notes",
            "Write, save, edit and manage your learning notes"
        )

        tk.Label(
            self.content, text="Note Title", bg=BG, fg=TEXT,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", padx=28, pady=(5, 4))

        title_entry = ttk.Entry(self.content, font=("Segoe UI", 11))
        title_entry.pack(fill="x", padx=28, pady=(0, 10))

        tk.Label(
            self.content, text="Write Your Notes", bg=BG, fg=TEXT,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", padx=28, pady=(0, 4))

        editor_frame = tk.Frame(self.content, bg=BG)
        editor_frame.pack(fill="x", padx=28, pady=(0, 10))

        editor = tk.Text(
            editor_frame, height=7, wrap="word",
            font=("Segoe UI", 11), relief="solid", bd=1,
            padx=10, pady=8, undo=True
        )
        scrollbar = ttk.Scrollbar(
            editor_frame, orient="vertical", command=editor.yview
        )
        editor.configure(yscrollcommand=scrollbar.set)
        editor.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tree = self.table(("Title", "Date"))

        def refresh():
            tree.delete(*tree.get_children())
            for note in self.data["notes"]:
                tree.insert(
                    "", "end",
                    values=(note.get("title", ""), note.get("date", ""))
                )

        def clear_editor():
            title_entry.delete(0, "end")
            editor.delete("1.0", "end")
            for item in tree.selection():
                tree.selection_remove(item)
            title_entry.focus_set()

        def save_note():
            title = title_entry.get().strip()
            body = editor.get("1.0", "end-1c").strip()

            if not title or not body:
                messagebox.showwarning(
                    "Missing details", "Enter a note title and note content."
                )
                return

            selected = tree.selection()
            if selected:
                index = tree.index(selected[0])
                note = self.data["notes"][index]
                note["title"] = title
                note["body"] = body
                note["date"] = str(date.today())
            else:
                self.data["notes"].append({
                    "title": title,
                    "body": body,
                    "date": str(date.today())
                })

            self.save()
            refresh()
            clear_editor()
            messagebox.showinfo("Saved", "Your learning note was saved successfully!")

        def load_note(event=None):
            selected = tree.selection()
            if not selected:
                return
            index = tree.index(selected[0])
            note = self.data["notes"][index]
            title_entry.delete(0, "end")
            title_entry.insert(0, note.get("title", ""))
            editor.delete("1.0", "end")
            editor.insert("1.0", note.get("body", ""))

        def view_note():
            if not tree.selection():
                messagebox.showwarning("Select Note", "Select a note from the list first.")
                return
            load_note()

        def delete_note():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Select Note", "Select a note to delete.")
                return
            index = tree.index(selected[0])
            if messagebox.askyesno("Delete Note", "Are you sure you want to delete this note?"):
                self.data["notes"].pop(index)
                self.save()
                refresh()
                clear_editor()
                messagebox.showinfo("Deleted", "Note deleted successfully.")

        tree.bind("<Double-1>", load_note)
        self.actions(
            ("Save Note", save_note),
            ("View Note", view_note),
            ("New Note", clear_editor),
            ("Delete Note", delete_note)
        )
        refresh()
        title_entry.focus_set()

    # ---------- Study timer ----------

    def study_page(self):

        self.clear_content()

        self.heading("Study Sessions", "Track focused learning time")

        self.timer_label = tk.Label(

            self.content, text="00:00:00",

            font=("Segoe UI", 42, "bold"), fg=PURPLE, bg=BG

        )

        self.timer_label.pack(pady=35)

        self.timer_running = False

        self.timer_seconds = 0

        self.timer_job = None



        def update_timer():

            if not self.timer_running:

                return

            self.timer_seconds += 1

            h, rem = divmod(self.timer_seconds, 3600)

            m, s = divmod(rem, 60)

            self.timer_label.config(text=f"{h:02}:{m:02}:{s:02}")

            self.timer_job = self.root.after(1000, update_timer)



        def start():

            if not self.timer_running:

                self.timer_running = True

                update_timer()



        def pause():

            self.timer_running = False

            if self.timer_job:

                self.root.after_cancel(self.timer_job)

                self.timer_job = None



        def reset():

            pause()

            self.timer_seconds = 0

            self.timer_label.config(text="00:00:00")



        def finish():

            pause()

            minutes = self.timer_seconds // 60

            if minutes <= 0:

                messagebox.showwarning("Study session", "Study for at least one minute before saving.")

                return

            today = str(date.today())

            previous = self.data.get("last_study_date", "")

            if previous == today:

                self.data["streak"] = max(1, self.data.get("streak", 0))

            elif previous:

                try:

                    days = (date.today() - date.fromisoformat(previous)).days

                    self.data["streak"] = self.data.get("streak", 0) + 1 if days == 1 else 1

                except ValueError:

                    self.data["streak"] = 1

            else:

                self.data["streak"] = 1

            self.data["last_study_date"] = today

            self.data["sessions"].append({"minutes": minutes, "date": today})

            earned = (minutes // 10) * 5

            self.data["xp"] += earned

            self.save()

            messagebox.showinfo("Saved", f"Session saved: {minutes} min. +{earned} XP")

            reset()

            self.dashboard_refresh()



        self.actions(("Start", start), ("Pause", pause), ("Finish & Save", finish), ("Reset", reset))

        total = sum(s.get("minutes", 0) for s in self.data["sessions"])

        tk.Label(

            self.content, text=f"Total study time: {total // 60}h {total % 60}m",

            bg=BG, fg=TEXT, font=("Segoe UI", 12, "bold")

        ).pack(pady=10)



    # ---------- Analytics ----------

    def analytics_page(self):

        self.clear_content()

        self.heading("Analytics", "Visualize your learning progress")

        if Figure is None:

            tk.Label(

                self.content,

                text="Matplotlib is not installed.\nRun: pip install matplotlib",

                bg=BG, fg=RED, font=("Segoe UI", 12)

            ).pack(pady=40)

        else:

            fig = Figure(figsize=(7, 4), dpi=100)

            ax = fig.add_subplot(111)

            names = [s.get("name", "Skill") for s in self.data["skills"]]

            values = [s.get("progress", 0) for s in self.data["skills"]]

            if names:

                ax.bar(names, values)

                ax.set_ylim(0, 100)

                ax.set_ylabel("Progress (%)")

                ax.set_title("Skill Progress Overview")

                ax.tick_params(axis="x", rotation=25)

            else:

                ax.text(0.5, 0.5, "Add skills to view analytics", ha="center", va="center")

                ax.set_axis_off()

            fig.tight_layout()

            canvas = FigureCanvasTkAgg(fig, master=self.content)

            canvas.draw()

            canvas.get_tk_widget().pack(fill="both", expand=True, padx=25, pady=15)



        def export():

            filename = filedialog.asksaveasfilename(

                title="Export report", defaultextension=".txt",

                filetypes=[("Text report", "*.txt")],

                initialfile="skillforge_report.txt"

            )

            if not filename:

                return

            with open(filename, "w", encoding="utf-8") as f:

                f.write("SKILLFORGE 3.0 PROGRESS REPORT\n")

                f.write(f"Generated: {datetime.now()}\n")

                f.write(f"Account: {self.username}\nXP: {self.data['xp']}\n\n")

                f.write("SKILLS\n")

                for s in self.data["skills"]:

                    f.write(f"- {s['name']}: {s['progress']}%\n")

                f.write("\nTASKS\n")

                for t in self.data["tasks"]:

                    f.write(f"- {t['name']} | {t['status']} | {t['priority']}\n")

                f.write("\nGOALS\n")

                for g in self.data["goals"]:

                    f.write(f"- {g['name']} | {g['status']}\n")

                f.write("\nSTUDY SESSIONS\n")

                for s in self.data["sessions"]:

                    f.write(f"- {s['date']}: {s['minutes']} minutes\n")

            messagebox.showinfo("Exported", f"Report saved to:\n{filename}")



        self.make_button(self.content, "Export Report", export).pack(pady=8)



    # ---------- Profile ----------

    def profile_page(self):

        self.clear_content()

        self.heading("Profile", "Manage your account details")

        profile = self.data["profile"]

        avatar = profile.get("avatar", "")

        if avatar and Image is not None and os.path.exists(avatar):

            try:

                image = Image.open(avatar)

                image.thumbnail((130, 130))

                self.avatar_image = ImageTk.PhotoImage(image)

                tk.Label(self.content, image=self.avatar_image, bg=BG).pack(pady=8)

            except Exception:

                pass

        elif avatar and Image is None:

            tk.Label(

                self.content, text="Install Pillow to display profile photos: pip install pillow",

                bg=BG, fg=MUTED

            ).pack(pady=8)



        tk.Label(

            self.content, text=f"Username: {self.username}",

            bg=BG, fg=TEXT, font=("Segoe UI", 12, "bold")

        ).pack(pady=8)

        name_var = tk.StringVar(value=profile.get("name", ""))

        email_var = tk.StringVar(value=profile.get("email", ""))

        form = tk.Frame(self.content, bg=BG)

        form.pack(pady=10)



        tk.Label(form, text="Full name", bg=BG, fg=TEXT).grid(row=0, column=0, sticky="w", pady=7)

        ttk.Entry(form, textvariable=name_var, width=36).grid(row=0, column=1, padx=10)

        tk.Label(form, text="Email", bg=BG, fg=TEXT).grid(row=1, column=0, sticky="w", pady=7)

        ttk.Entry(form, textvariable=email_var, width=36).grid(row=1, column=1, padx=10)



        def save_profile():

            name = name_var.get().strip()

            email = email_var.get().strip().lower()

            if not name or "@" not in email:

                messagebox.showerror("Profile", "Enter a name and valid email.")

                return

            if any(

                u != self.username and a.get("email", "").lower() == email

                for u, a in self.accounts.items()

            ):

                messagebox.showerror("Email", "That email is already used by another account.")

                return

            self.data["profile"]["name"] = name

            self.data["profile"]["email"] = email

            self.accounts[self.username]["name"] = name

            self.accounts[self.username]["email"] = email

            self.save()

            save_accounts(self.accounts)

            messagebox.showinfo("Profile", "Profile updated.")

            self.show_main_app()



        def change_avatar():

            if Image is None:

                messagebox.showerror("Pillow required", "Install Pillow: pip install pillow")

                return

            path = filedialog.askopenfilename(

                filetypes=[("Images", ".png .jpg .jpeg .gif *.bmp")]

            )

            if not path:

                return

            try:

                source = Path(path)

                dest = USERS_DIR / f"{self.username}_avatar{source.suffix.lower()}"

                shutil.copy2(source, dest)

                self.data["profile"]["avatar"] = str(dest)

                self.save()

                self.profile_page()

            except OSError as exc:

                messagebox.showerror("Avatar", str(exc))



        self.actions(("Save Profile", save_profile), ("Change Picture", change_avatar))



    def dashboard_refresh(self):

        # The sidebar's Dashboard button always rebuilds current values.

        # If a page is active, the next dashboard navigation reads saved data.

        self.save()





def simple_dialog(title, prompt, initial=""):

    from tkinter import simpledialog

    return simpledialog.askstring(title, prompt, initialvalue=initial)





def number_dialog(title, prompt, minimum, maximum, initial=0):

    from tkinter import simpledialog

    return simpledialog.askinteger(

        title, prompt, minvalue=minimum, maxvalue=maximum, initialvalue=initial

    )





def main():

    root = tk.Tk()

    app = SkillForgeApp(root)

    root.mainloop()





if __name__ == "__main__":

    main()

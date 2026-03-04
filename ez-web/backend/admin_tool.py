#!/usr/bin/env python3
"""
Local admin tool for ez-web: view/edit users and custom columns.
Runs as a desktop app (Tkinter) — no web server, not exposed on the network.
Usage: from backend folder run:  python admin_tool.py
"""
import os
import re
import sys

# Run from backend so app/models resolve
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

# Load .env from project root
_project_root = os.path.dirname(SCRIPT_DIR)
_env = os.path.join(_project_root, '.env')
if os.path.isfile(_env):
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=_env)

try:
    import tkinter as tk
    from tkinter import ttk, messagebox, simpledialog
except ImportError:
    print("Tkinter is required. On Linux you may need: sudo apt install python3-tk")
    sys.exit(1)

# Flask app context only when we need DB
from app import app, db
from models import User


def get_users():
    with app.app_context():
        return User.query.order_by(User.email).all()


def save_custom_columns(user_id, columns):
    """columns: list of {key, label}. Returns (success, error_message)."""
    with app.app_context():
        user = User.query.get(user_id)
        if not user:
            return False, "User not found"
        validated = []
        seen = set()
        for i, col in enumerate(columns):
            if not isinstance(col, dict):
                continue
            key = (col.get("key") or "").strip() or f"col_{i}"
            key = re.sub(r"[^a-zA-Z0-9_]", "_", key)[:80]
            if not key or key in seen:
                continue
            seen.add(key)
            label = (col.get("label") or key).strip()[:100] or key
            validated.append({"key": key, "label": label})
        user.custom_columns = validated
        db.session.commit()
        return True, None


def create_user(email, password, full_name, business_name, plan, is_admin):
    """Returns (success, error_message)."""
    with app.app_context():
        if User.query.filter_by(email=email).first():
            return False, "Email already registered"
        user = User(
            email=email,
            full_name=full_name or None,
            business_name=business_name or None,
            plan=plan or "starter",
            is_active=True,
            is_admin=bool(is_admin),
        )
        user.set_password(password)
        user.after_form_sms_enabled = True
        user.after_form_sms_message = (
            "Hi {name}, thank you for your inquiry! We've received your message and will get back to you soon. - {user_name}"
        )
        db.session.add(user)
        db.session.commit()
        return True, None


class CustomColumnsEditor(ttk.Frame):
    def __init__(self, parent, on_save, **kwargs):
        super().__init__(parent, **kwargs)
        self.on_save = on_save
        self.rows = []  # list of (key_entry, label_entry) widgets
        self.container = ttk.Frame(self)
        self.container.pack(fill=tk.BOTH, expand=True)
        ttk.Button(self, text="Add column", command=self.add_row).pack(anchor=tk.W, pady=(0, 4))
        ttk.Button(self, text="Save custom columns", command=self.save).pack(anchor=tk.W)

    def add_row(self, key="", label=""):
        row = ttk.Frame(self.container)
        row.pack(fill=tk.X, pady=2)
        key_e = ttk.Entry(row, width=18)
        key_e.insert(0, key)
        key_e.pack(side=tk.LEFT, padx=(0, 4))
        label_e = ttk.Entry(row, width=24)
        label_e.insert(0, label)
        label_e.pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(row, text="Remove", width=8, command=lambda: self._remove_row(row)).pack(side=tk.LEFT)
        self.rows.append((key_e, label_e))

    def _remove_row(self, row_frame):
        for i, (k, l) in enumerate(self.rows):
            if k.master == row_frame:
                self.rows.pop(i)
                break
        row_frame.destroy()

    def set_columns(self, columns):
        for k, l in self.rows:
            k.master.destroy()
        self.rows.clear()
        columns = columns or []
        for c in columns:
            self.add_row(c.get("key", ""), c.get("label", ""))
        if not self.rows:
            self.add_row("", "")

    def get_columns(self):
        out = []
        for key_e, label_e in self.rows:
            k = (key_e.get() or "").strip()
            l = (label_e.get() or "").strip()
            if k:
                out.append({"key": k, "label": l or k})
        return out

    def save(self):
        cols = self.get_columns()
        if self.on_save:
            self.on_save(cols)


class AdminToolApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ez-web Admin (local)")
        self.root.minsize(700, 450)
        self.root.geometry("800x500")
        self.current_user_id = None
        self._build_ui()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main, text="Users", font=("", 11, "bold")).grid(row=0, column=0, sticky=tk.W)
        ttk.Label(main, text="Details & custom columns", font=("", 11, "bold")).grid(row=0, column=1, sticky=tk.W, padx=(20, 0))

        # Left: user list
        list_frame = ttk.Frame(main)
        list_frame.grid(row=1, column=0, sticky=tk.NSEW, padx=(0, 10))
        self.user_listbox = tk.Listbox(list_frame, height=20, width=32, font=("", 10))
        scroll = ttk.Scrollbar(list_frame)
        self.user_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.user_listbox.config(yscrollcommand=scroll.set)
        scroll.config(command=self.user_listbox.yview)
        self.user_listbox.bind("<<ListboxSelect>>", self._on_user_select)

        ttk.Button(list_frame, text="Refresh list", command=self.refresh_users).pack(pady=(4, 0))
        ttk.Button(list_frame, text="Create user…", command=self._create_user_dialog).pack(pady=(2, 0))

        # Right: details + custom columns
        right = ttk.Frame(main)
        right.grid(row=1, column=1, sticky=tk.NSEW, padx=(20, 0))
        self.detail_label = ttk.Label(right, text="Select a user", foreground="gray")
        self.detail_label.pack(anchor=tk.W)

        self.columns_editor = CustomColumnsEditor(right, on_save=self._save_columns)
        self.columns_editor.pack(fill=tk.BOTH, expand=True, pady=(8, 0))

        main.columnconfigure(0, weight=0)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(1, weight=1)

        self.refresh_users()

    def refresh_users(self):
        self.user_listbox.delete(0, tk.END)
        self._users = get_users()
        for u in self._users:
            admin_tag = " [admin]" if getattr(u, "is_admin", False) else ""
            self.user_listbox.insert(tk.END, f"{u.email}{admin_tag}")
        self.current_user_id = None
        self.detail_label.config(text="Select a user", foreground="gray")
        self.columns_editor.set_columns([])

    def _on_user_select(self, event):
        sel = self.user_listbox.curselection()
        if not sel or not self._users:
            return
        idx = sel[0]
        if idx >= len(self._users):
            return
        u = self._users[idx]
        self.current_user_id = u.id
        cols = getattr(u, "custom_columns", None) or []
        if isinstance(cols, str):
            try:
                import json
                cols = json.loads(cols)
            except Exception:
                cols = []
        if not isinstance(cols, list):
            cols = []
        self.detail_label.config(
            text=f"Email: {u.email}\nName: {u.full_name or '—'}\nPlan: {u.plan or 'starter'}\nAdmin: {'Yes' if getattr(u, 'is_admin', False) else 'No'}",
            foreground="black"
        )
        self.columns_editor.set_columns(cols)

    def _save_columns(self, columns):
        if self.current_user_id is None:
            messagebox.showinfo("Info", "Select a user first.")
            return
        ok, err = save_custom_columns(self.current_user_id, columns)
        if ok:
            messagebox.showinfo("Saved", "Custom columns saved.")
            self.refresh_users()
            # Reselect same user
            for i, u in enumerate(self._users):
                if u.id == self.current_user_id:
                    self.user_listbox.selection_clear(0, tk.END)
                    self.user_listbox.selection_set(i)
                    self.user_listbox.see(i)
                    self._on_user_select(None)
                    break
        else:
            messagebox.showerror("Error", err or "Failed to save.")

    def _create_user_dialog(self):
        d = tk.Toplevel(self.root)
        d.title("Create user")
        d.transient(self.root)
        d.grab_set()
        f = ttk.Frame(d, padding=12)
        f.pack(fill=tk.BOTH, expand=True)
        ttk.Label(f, text="Email *").grid(row=0, column=0, sticky=tk.W, pady=2)
        email_e = ttk.Entry(f, width=32)
        email_e.grid(row=0, column=1, sticky=tk.W, pady=2, padx=(8, 0))
        ttk.Label(f, text="Password *").grid(row=1, column=0, sticky=tk.W, pady=2)
        pass_e = ttk.Entry(f, width=32, show="*")
        pass_e.grid(row=1, column=1, sticky=tk.W, pady=2, padx=(8, 0))
        ttk.Label(f, text="Full name").grid(row=2, column=0, sticky=tk.W, pady=2)
        name_e = ttk.Entry(f, width=32)
        name_e.grid(row=2, column=1, sticky=tk.W, pady=2, padx=(8, 0))
        ttk.Label(f, text="Business").grid(row=3, column=0, sticky=tk.W, pady=2)
        biz_e = ttk.Entry(f, width=32)
        biz_e.grid(row=3, column=1, sticky=tk.W, pady=2, padx=(8, 0))
        ttk.Label(f, text="Plan").grid(row=4, column=0, sticky=tk.W, pady=2)
        plan_var = tk.StringVar(value="starter")
        plan_combo = ttk.Combobox(f, textvariable=plan_var, values=["display", "starter", "growth", "enterprise"], width=28, state="readonly")
        plan_combo.grid(row=4, column=1, sticky=tk.W, pady=2, padx=(8, 0))
        admin_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(f, text="Admin", variable=admin_var).grid(row=5, column=1, sticky=tk.W, pady=2, padx=(8, 0))

        def do_create():
            email = (email_e.get() or "").strip().lower()
            password = pass_e.get() or ""
            if not email:
                messagebox.showerror("Error", "Email required.", parent=d)
                return
            if len(password) < 8:
                messagebox.showerror("Error", "Password must be at least 8 characters.", parent=d)
                return
            ok, err = create_user(
                email, password,
                (name_e.get() or "").strip() or None,
                (biz_e.get() or "").strip() or None,
                plan_var.get() or "starter",
                admin_var.get(),
            )
            if ok:
                messagebox.showinfo("Created", f"User {email} created.", parent=d)
                d.destroy()
                self.refresh_users()
            else:
                messagebox.showerror("Error", err or "Failed.", parent=d)

        ttk.Button(f, text="Create", command=do_create).grid(row=6, column=1, sticky=tk.W, pady=(12, 0), padx=(8, 0))
        ttk.Button(f, text="Cancel", command=d.destroy).grid(row=6, column=1, sticky=tk.W, pady=(12, 0), padx=(80, 0))

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    AdminToolApp().run()

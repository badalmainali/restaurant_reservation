# auth/login.py
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
from db import get_connection, hash_password

class LoginPage(tb.Frame):
    def __init__(self, parent, on_success, show_register):
        super().__init__(parent)
        self.pack(fill='both', expand=True)
        self.on_success = on_success
        self.show_register = show_register
        self.build_ui()

    def build_ui(self):
        tb.Label(self, text="Login", font=("Segoe UI", 24, "bold")).pack(pady=30)

        frm = tb.Frame(self)
        frm.pack(pady=10)

        tb.Label(frm, text="Username:", font=('Segoe UI', 14)).grid(row=0, column=0, sticky='e', pady=10)
        self.username_entry = tb.Entry(frm, bootstyle=PRIMARY, font=('Segoe UI', 14))
        self.username_entry.grid(row=0, column=1, padx=10, pady=10)

        tb.Label(frm, text="Password:", font=('Segoe UI', 14)).grid(row=1, column=0, sticky='e', pady=10)
        self.password_entry = tb.Entry(frm, bootstyle=PRIMARY, font=('Segoe UI', 14), show="*")
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)

        btn_login = tb.Button(self, text="Login", bootstyle=SUCCESS, width=20, command=self.login)
        btn_login.pack(pady=20)

        lbl_register = tb.Label(self, text="New user? Register here", cursor="hand2", foreground="#3498db", font=("Segoe UI", 12, "underline"))
        lbl_register.pack()
        lbl_register.bind("<Button-1>", lambda e: self.show_register())

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            messagebox.showerror("Input Error", "Please enter both username and password")
            return
        pw_hash = hash_password(password)
        conn = get_connection()
        c = conn.cursor()
        c.execute('SELECT role FROM users WHERE username=? AND password_hash=?', (username, pw_hash))
        result = c.fetchone()
        conn.close()
        if not result:
            messagebox.showerror("Login Failed", "Invalid username or password")
            return
        self.on_success({'username': username, 'role': result[0]})

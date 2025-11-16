import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
from db import get_connection, hash_password

class RegisterPage(tb.Frame):
    def __init__(self, parent, show_login):
        super().__init__(parent)
        self.pack(fill='both', expand=True)
        self.show_login = show_login
        self.build_ui()

    def build_ui(self):
        tb.Label(self, text="Register", font=("Segoe UI", 24, "bold")).pack(pady=30)

        frm = tb.Frame(self)
        frm.pack(pady=10)

        tb.Label(frm, text="Username:", font=('Segoe UI', 14)).grid(row=0, column=0, sticky='e', pady=10)
        self.username_entry = tb.Entry(frm, bootstyle=INFO, font=('Segoe UI', 14))
        self.username_entry.grid(row=0, column=1, padx=10, pady=10)

        tb.Label(frm, text="Full Name:", font=('Segoe UI', 14)).grid(row=1, column=0, sticky='e', pady=10)
        self.name_entry = tb.Entry(frm, bootstyle=INFO, font=('Segoe UI', 14))
        self.name_entry.grid(row=1, column=1, padx=10, pady=10)

        tb.Label(frm, text="Contact:", font=('Segoe UI', 14)).grid(row=2, column=0, sticky='e', pady=10)
        self.contact_entry = tb.Entry(frm, bootstyle=INFO, font=('Segoe UI', 14))
        self.contact_entry.grid(row=2, column=1, padx=10, pady=10)

        tb.Label(frm, text="Email:", font=('Segoe UI', 14)).grid(row=3, column=0, sticky='e', pady=10)
        self.email_entry = tb.Entry(frm, bootstyle=INFO, font=('Segoe UI', 14))
        self.email_entry.grid(row=3, column=1, padx=10, pady=10)

        tb.Label(frm, text="Gender:", font=('Segoe UI', 14)).grid(row=4, column=0, sticky='e', pady=10)
        self.gender_var = tb.StringVar()
        self.gender_combobox = tb.Combobox(frm, textvariable=self.gender_var, font=('Segoe UI', 14), bootstyle=INFO, values=["Male", "Female", "Other"])
        self.gender_combobox.grid(row=4, column=1, padx=10, pady=10)
        self.gender_combobox.current(0)

        tb.Label(frm, text="Password:", font=('Segoe UI', 14)).grid(row=5, column=0, sticky='e', pady=10)
        self.password_entry = tb.Entry(frm, bootstyle=INFO, font=('Segoe UI', 14), show="*")
        self.password_entry.grid(row=5, column=1, padx=10, pady=10)

        tb.Label(frm, text="Confirm Password:", font=('Segoe UI', 14)).grid(row=6, column=0, sticky='e', pady=10)
        self.confirm_entry = tb.Entry(frm, bootstyle=INFO, font=('Segoe UI', 14), show="*")
        self.confirm_entry.grid(row=6, column=1, padx=10, pady=10)

        btn_register = tb.Button(self, text="Register", bootstyle=SUCCESS, width=20, command=self.register)
        btn_register.pack(pady=20)

        lbl_back = tb.Label(self, text="Back to Login", cursor="hand2", foreground="#3498db", font=("Segoe UI", 12, "underline"))
        lbl_back.pack()
        lbl_back.bind("<Button-1>", lambda e: self.show_login())

    def register(self):
        username = self.username_entry.get().strip()
        name = self.name_entry.get().strip()
        contact = self.contact_entry.get().strip()
        email = self.email_entry.get().strip()
        gender = self.gender_var.get().strip()
        password = self.password_entry.get().strip()
        confirm = self.confirm_entry.get().strip()

        if not username or not name or not contact or not email or not gender or not password or not confirm:
            messagebox.showerror("Error", "All fields are required")
            return
        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match")
            return

        conn = None
        try:
            conn = get_connection()
            c = conn.cursor()

            # Check unique constraints
            c.execute('SELECT username FROM users WHERE username = ?', (username,))
            if c.fetchone():
                messagebox.showerror("Error", "Username already exists.")
                return
            c.execute('SELECT contact FROM customers WHERE contact = ?', (contact,))
            if c.fetchone():
                messagebox.showerror("Error", "Contact is already used.")
                return
            c.execute('SELECT email FROM customers WHERE email = ?', (email,))
            if c.fetchone():
                messagebox.showerror("Error", "Email is already used.")
                return

            pw_hash = hash_password(password)
            c.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)', (username, pw_hash, 'staff'))
            c.execute('INSERT INTO customers (username, name, contact, email, gender) VALUES (?, ?, ?, ?, ?)', (username, name, contact, email, gender))
            conn.commit()

            messagebox.showinfo("Success", "Registration successful. Please login.")
            self.show_login()
        except Exception as e:
            messagebox.showerror("Error", f"Registration failed: {str(e)}")
        finally:
            if conn:
                conn.close()

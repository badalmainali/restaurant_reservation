import tkinter as tk
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
from db import get_connection
from datetime import datetime, date


class UserDashboard(tb.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.pack(fill='both', expand=True, padx=20, pady=20)
        self.build_ui()

    def build_ui(self):
        # Greeting at top right
        greeting = tb.Label(self, text=f"Hi {self.app.current_user['username'].capitalize()}!", font=("Segoe UI", 16, "bold"))
        greeting.pack(anchor='ne', pady=5)

        # Title
        title = tb.Label(self, text="Your Dashboard", font=("Segoe UI", 24, "bold"))
        title.pack(anchor='w', pady=(0, 20))

        # Book Table button
        book_btn = tb.Button(self, text="Book Table", bootstyle=SUCCESS, width=20, command=self.open_booking)
        book_btn.pack(pady=10)

        # Upcoming Reservations Section
        up_frame = tb.Labelframe(self, text="Upcoming Reservations Today", bootstyle=SUCCESS)
        up_frame.pack(fill='x', pady=(20, 10))

        self.upcoming_list = tk.Listbox(up_frame, height=7, font=("Segoe UI", 12))
        self.upcoming_list.pack(fill='both', expand=True, padx=10, pady=10)

        # Table Status Section
        ts_frame = tb.Labelframe(self, text="Table Status Overview", bootstyle=INFO)
        ts_frame.pack(fill='x')

        self.table_status = tb.Text(ts_frame, height=8, font=("Segoe UI", 12), state="disabled")
        self.table_status.pack(fill='both', expand=True, padx=10, pady=10)

        # Bottom Buttons
        bottom_frame = tb.Frame(self)
        bottom_frame.pack(fill='x', pady=10)

        btn_logout = tb.Button(bottom_frame, text="Logout", bootstyle=DANGER, command=self.logout)
        btn_logout.pack(side="right")

        self.load_data()

    def open_booking(self):
        # Navigate to reservation screen
        self.app.show_reservations()

    def load_data(self):
        today = date.today().strftime('%Y-%m-%d')
        now = datetime.now().strftime('%H:%M')
        conn = get_connection()
        c = conn.cursor()
        c.execute('''
            SELECT c.name, c.contact, r.party_size, r.time, r.table_id 
            FROM reservations r
            JOIN customers c ON r.customer_id = c.customer_id
            WHERE r.date = ? AND r.time >= ?
            ORDER BY r.time ASC
        ''', (today, now))
        rows = c.fetchall()

        self.upcoming_list.delete(0, 'end')
        if not rows:
            self.upcoming_list.insert('end', "No upcoming reservations for today.")
        else:
            for r in rows:
                self.upcoming_list.insert('end', f"{r[3]} - {r[0]} (Party: {r[2]}) Table: {r[4]} Contact: {r[1]}")

        c.execute('SELECT size, COUNT(*) FROM tables GROUP BY size')
        total_tables = dict(c.fetchall())

        c.execute('''
            SELECT t.size, COUNT(*) FROM tables t LEFT JOIN reservations r 
            ON t.table_id = r.table_id AND r.date = ? AND r.time >= ? 
            WHERE r.reservation_id IS NOT NULL GROUP BY t.size
        ''', (today, now))
        occupied_tables = dict(c.fetchall())
        conn.close()

        free_tables = {size: total_tables.get(size, 0) - occupied_tables.get(size, 0) for size in total_tables}

        status_lines = []
        for s in sorted(total_tables):
            status_lines.append(f"Tables for {s} people: Total {total_tables[s]}, Free {free_tables.get(s, 0)}, Occupied {occupied_tables.get(s, 0)}")

        self.table_status.config(state='normal')
        self.table_status.delete('1.0', 'end')
        self.table_status.insert('end', "\n".join(status_lines))
        self.table_status.config(state='disabled')

    def logout(self):
        self.app.current_user = None
        self.destroy()
        self.app.show_login()

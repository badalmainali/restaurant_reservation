import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
from db import get_connection

class EventsUser(tb.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.pack(fill='both', expand=True, padx=20, pady=20)
        self.selected_event_id = None
        self.build_ui()
        self.load_events()

    def build_ui(self):
        title = tb.Label(self, text="Available Events", font=("Segoe UI", 24, "bold"))
        title.pack(anchor='w', pady=(0, 20))

        columns = ('ID', 'Title', 'Description', 'Date', 'Time', 'Max Participants')
        self.event_tree = tb.Treeview(self, columns=columns, show='headings', bootstyle="secondary")
        for col in columns:
            self.event_tree.heading(col, text=col)
            self.event_tree.column(col, anchor='center')
        self.event_tree.pack(fill='both', expand=True, padx=10, pady=10)

        btn_frame = tb.Frame(self)
        btn_frame.pack(pady=10)

        self.book_btn = tb.Button(btn_frame, text="Book Selected Event", bootstyle=SUCCESS, command=self.book_event, state='disabled')
        self.book_btn.pack()

        self.event_tree.bind('<<TreeviewSelect>>', self.on_select)

    def load_events(self):
        conn = get_connection()
        c = conn.cursor()
        c.execute('''
            SELECT event_id, title, description, date, time, max_participants
            FROM events
            ORDER BY date
        ''')
        events = c.fetchall()

        self.event_tree.delete(*self.event_tree.get_children())
        for ev in events:
            self.event_tree.insert('', 'end', values=ev)
        self.book_btn.config(state='disabled')
        self.selected_event_id = None
        conn.close()

    def on_select(self, event):
        selected = self.event_tree.selection()
        if selected:
            self.selected_event_id = self.event_tree.item(selected[0])['values'][0]
            self.book_btn.config(state='normal')
        else:
            self.book_btn.config(state='disabled')
            self.selected_event_id = None

    def book_event(self):
        if not self.selected_event_id:
            messagebox.showwarning("Selection", "Please select an event to book")
            return
        # Ensure user logged in and get customer id
        username = self.app.current_user['username']
        conn = get_connection()
        c = conn.cursor()
        # Get customer_id for user
        c.execute('''SELECT customer_id FROM customers WHERE contact = ? OR name = ?''', (username, username))
        row = c.fetchone()
        if not row:
            messagebox.showerror("Error", "Customer info not found. Please add your details first.")
            conn.close()
            return
        customer_id = row[0]

        # Check if event is full
        c.execute('''
            SELECT max_participants FROM events WHERE event_id = ?
        ''', (self.selected_event_id,))
        max_part = c.fetchone()[0]

        c.execute('''
            SELECT COUNT(*) FROM event_bookings WHERE event_id = ?
        ''', (self.selected_event_id,))
        booked_count = c.fetchone()[0]

        if booked_count >= max_part:
            messagebox.showinfo("Full", "Sorry, this event is fully booked.")
            conn.close()
            return

        # Check if already booked
        c.execute('''
            SELECT * FROM event_bookings WHERE event_id = ? AND customer_id = ?
        ''', (self.selected_event_id, customer_id))
        if c.fetchone():
            messagebox.showinfo("Already Booked", "You have already booked this event.")
            conn.close()
            return

        # Insert booking
        c.execute('''
            INSERT INTO event_bookings (event_id, customer_id) VALUES (?, ?)
        ''', (self.selected_event_id, customer_id))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Event booked successfully")

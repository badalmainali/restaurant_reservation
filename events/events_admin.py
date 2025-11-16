import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
from db import get_connection
from utils import validate_date, validate_time

class EventsAdmin(tb.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.pack(fill='both', expand=True, padx=20, pady=20)
        self.selected_event_id = None
        self.build_ui()
        self.load_events()

    def build_ui(self):
        title = tb.Label(self, text="Manage Events", font=("Segoe UI", 24, "bold"))
        title.pack(anchor='w', pady=(0, 20))

        form_frame = tb.Labelframe(self, text="Add New Event", bootstyle=INFO)
        form_frame.pack(fill='x', pady=(0, 20))

        tb.Label(form_frame, text="Title:", font=('Segoe UI', 12)).grid(row=0, column=0, sticky='e', pady=5, padx=5)
        self.title_entry = tb.Entry(form_frame, bootstyle=PRIMARY)
        self.title_entry.grid(row=0, column=1, pady=5, padx=5)

        tb.Label(form_frame, text="Description:", font=('Segoe UI', 12)).grid(row=1, column=0, sticky='e', pady=5, padx=5)
        self.desc_entry = tb.Entry(form_frame, bootstyle=PRIMARY)
        self.desc_entry.grid(row=1, column=1, pady=5, padx=5)

        tb.Label(form_frame, text="Date (YYYY-MM-DD):", font=('Segoe UI', 12)).grid(row=2, column=0, sticky='e', pady=5, padx=5)
        self.date_entry = tb.Entry(form_frame, bootstyle=PRIMARY, width=15)
        self.date_entry.grid(row=2, column=1, pady=5, padx=5)

        tb.Label(form_frame, text="Time (HH:MM):", font=('Segoe UI', 12)).grid(row=3, column=0, sticky='e', pady=5, padx=5)
        self.time_entry = tb.Entry(form_frame, bootstyle=PRIMARY, width=15)
        self.time_entry.grid(row=3, column=1, pady=5, padx=5)
        
        tb.Label(form_frame, text="Max Participants:", font=('Segoe UI', 12)).grid(row=4, column=0, sticky='e', pady=5, padx=5)
        self.max_participants_entry = tb.Entry(form_frame, bootstyle=PRIMARY, width=10)
        self.max_participants_entry.grid(row=4, column=1, pady=5, padx=5)

        add_btn = tb.Button(form_frame, text="Add Event", bootstyle=SUCCESS, command=self.add_event)
        add_btn.grid(row=5, column=0, columnspan=2, pady=10)

        # Event list
        event_frame = tb.Labelframe(self, text="Existing Events", bootstyle=PRIMARY)
        event_frame.pack(fill='both', expand=True)

        columns = ('ID', 'Title', 'Description', 'Date', 'Time', 'Max')
        self.event_tree = tb.Treeview(event_frame, columns=columns, show='headings', bootstyle="secondary")
        for col in columns:
            self.event_tree.heading(col, text=col)
            self.event_tree.column(col, anchor='center')
        self.event_tree.pack(fill='both', expand=True, padx=10, pady=10)
        self.event_tree.bind('<<TreeviewSelect>>', self.on_select)

        btn_frame = tb.Frame(self)
        btn_frame.pack(fill='x', pady=10)

        self.delete_btn = tb.Button(btn_frame, text="Delete Selected Event", bootstyle=DANGER, command=self.delete_event, state='disabled')
        self.delete_btn.pack(side='left', padx=10)

    def load_events(self):
        conn = get_connection()
        c = conn.cursor()
        c.execute('SELECT event_id, title, description, date, time, max_participants FROM events ORDER BY date')
        rows = c.fetchall()
        conn.close()

        self.event_tree.delete(*self.event_tree.get_children())
        for r in rows:
            self.event_tree.insert('', 'end', values=r)
        self.delete_btn.config(state='disabled')
        self.selected_event_id = None

    def add_event(self):
        title = self.title_entry.get().strip()
        description = self.desc_entry.get().strip()
        date = self.date_entry.get().strip()
        time = self.time_entry.get().strip()
        max_participants = self.max_participants_entry.get().strip()

        if not (title and date and time and max_participants):
            messagebox.showerror("Input Error", "Please fill all required fields")
            return
        if not validate_date(date):
            messagebox.showerror("Input Error", "Invalid date format")
            return
        if not validate_time(time):
            messagebox.showerror("Input Error", "Invalid time format")
            return
        if not max_participants.isdigit() or int(max_participants) < 1:
            messagebox.showerror("Input Error", "Max Participants must be a positive integer")
            return

        conn = get_connection()
        c = conn.cursor()
        c.execute('INSERT INTO events (title, description, date, time, max_participants) VALUES (?, ?, ?, ?, ?)',
                  (title, description, date, time, int(max_participants)))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Event Added")
        self.clear_form()
        self.load_events()

    def clear_form(self):
        self.title_entry.delete(0, 'end')
        self.desc_entry.delete(0, 'end')
        self.date_entry.delete(0, 'end')
        self.time_entry.delete(0, 'end')
        self.max_participants_entry.delete(0, 'end')

    def on_select(self, event):
        selected = self.event_tree.selection()
        if selected:
            self.selected_event_id = self.event_tree.item(selected[0])['values'][0]
            self.delete_btn.config(state='normal')
        else:
            self.delete_btn.config(state='disabled')
            self.selected_event_id = None

    def delete_event(self):
        if not self.selected_event_id:
            messagebox.showwarning("Selection", "Please select an event to delete")
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to delete the selected event? This will delete all bookings for it!"):
            conn = get_connection()
            c = conn.cursor()
            c.execute('DELETE FROM event_bookings WHERE event_id = ?', (self.selected_event_id,))
            c.execute('DELETE FROM events WHERE event_id = ?', (self.selected_event_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Deleted", "Event and all bookings deleted")
            self.load_events()
            self.delete_btn.config(state='disabled')
            self.selected_event_id = None

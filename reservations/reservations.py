import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox, simpledialog
from db import get_connection

class ReservationManager(tb.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.pack(fill='both', expand=True)
        self.build_ui()

    def build_ui(self):
        box = tb.Labelframe(self, text="Book a Table")
        box.pack(fill='x', padx=10, pady=15)

        tb.Label(box, text="Customer Name:").grid(row=0, column=0, sticky='e', pady=5)
        self.name_entry = tb.Entry(box, width=25)
        self.name_entry.grid(row=0, column=1, padx=10, pady=5)

        tb.Label(box, text="Contact:").grid(row=1, column=0, sticky='e', pady=5)
        self.contact_entry = tb.Entry(box, width=25)
        self.contact_entry.grid(row=1, column=1, padx=10, pady=5)

        tb.Label(box, text="Party Size:").grid(row=2, column=0, sticky='e', pady=5)
        self.party_size_combo = tb.Combobox(box, font=('Segoe UI', 12), values=[2,4,6], width=22)
        self.party_size_combo.grid(row=2, column=1, padx=10, pady=5)
        self.party_size_combo.current(0)

        tb.Label(box, text="Date (YYYY-MM-DD):").grid(row=3, column=0, sticky='e', pady=5)
        self.date_entry = tb.Entry(box, width=25)
        self.date_entry.grid(row=3, column=1, padx=10, pady=5)

        tb.Label(box, text="Time (HH:MM):").grid(row=4, column=0, sticky='e', pady=5)
        self.time_entry = tb.Entry(box, width=25)
        self.time_entry.grid(row=4, column=1, padx=10, pady=5)

        btn_book = tb.Button(box, text="Book Table", bootstyle=SUCCESS, command=self.book_table_from_form)
        btn_book.grid(row=5, column=1, pady=10)

        btn_edit = tb.Button(self, text="Edit Reservation", bootstyle=WARNING, command=self.edit_reservation)
        btn_edit.pack(pady=4)
        btn_delete = tb.Button(self, text="Cancel Reservation", bootstyle=DANGER, command=self.delete_reservation)
        btn_delete.pack(pady=4)

        list_frame = tb.Labelframe(self, text="Your Reservations")
        list_frame.pack(fill='both', padx=10, pady=5, expand=True)
        cols = ("ID", "Party Size", "Date", "Time", "Table ID")
        self.res_list = tb.Treeview(list_frame, columns=cols, show="headings")
        for col in cols:
            self.res_list.heading(col, text=col)
            self.res_list.column(col, width=90)
        self.res_list.pack(fill='both', expand=True)
        self.load_reservations()

    def book_table_from_form(self):
        name = self.name_entry.get().strip()
        contact = self.contact_entry.get().strip()
        party_size = self.party_size_combo.get()
        date = self.date_entry.get().strip()
        time = self.time_entry.get().strip()
        if not (name and contact and party_size and date and time):
            messagebox.showerror("Error", "All fields required.")
            return
        try:
            party_size = int(party_size)
        except:
            messagebox.showerror("Error", "Party size must be a number.")
            return
        self.book_table(name, contact, party_size, date, time)

    def book_table(self, name, contact, party_size, date, time):
        try:
            with get_connection() as conn:
                c = conn.cursor()
                c.execute('SELECT customer_id FROM customers WHERE contact = ?', (contact,))
                customer = c.fetchone()
                if customer:
                    customer_id = customer[0]
                else:
                    # Insert customer and use None for email (NULL in DB)
                    c.execute(
                        'INSERT INTO customers (username, name, contact, email, gender) VALUES (?, ?, ?, ?, ?)',
                        (name, name, contact, None, '')
                    )
                    customer_id = c.lastrowid
                c.execute('SELECT table_id FROM tables WHERE size >= ? LIMIT 1', (party_size,))
                table = c.fetchone()
                if not table:
                    messagebox.showerror("Error", "No suitable table found.")
                    return
                table_id = table[0]
                c.execute(
                    'INSERT INTO reservations (customer_id, party_size, date, time, table_id) VALUES (?, ?, ?, ?, ?)',
                    (customer_id, party_size, date, time, table_id)
                )
                conn.commit()
                messagebox.showinfo("Success", "Table booked!")
                self.load_reservations()
        except Exception as e:
            messagebox.showerror("Error", f"Booking failed: {str(e)}")

    def get_selected_reservation(self):
        selected = self.res_list.selection()
        if not selected:
            messagebox.showerror("Error", "No reservation selected.")
            return None
        res_id = self.res_list.item(selected[0])['values'][0]
        return res_id

    def edit_reservation(self):
        res_id = self.get_selected_reservation()
        if not res_id:
            return
        new_party = simpledialog.askinteger("Edit Reservation", "New party size:")
        new_date = simpledialog.askstring("Edit Reservation", "New date (YYYY-MM-DD):")
        new_time = simpledialog.askstring("Edit Reservation", "New time (HH:MM):")
        new_table_id = simpledialog.askinteger("Edit Reservation", "New table ID:")
        if new_party and new_date and new_time and new_table_id:
            try:
                with get_connection() as conn:
                    c = conn.cursor()
                    c.execute(
                        "UPDATE reservations SET party_size=?, date=?, time=?, table_id=? WHERE reservation_id=?",
                        (new_party, new_date, new_time, new_table_id, res_id))
                    conn.commit()
                    messagebox.showinfo("Success", "Reservation updated.")
                    self.load_reservations()
            except Exception as e:
                messagebox.showerror("Error", f"Update failed: {str(e)}")

    def delete_reservation(self):
        res_id = self.get_selected_reservation()
        if not res_id:
            return
        if messagebox.askyesno("Cancel Reservation", "Are you sure you want to cancel this reservation?"):
            try:
                with get_connection() as conn:
                    c = conn.cursor()
                    c.execute("DELETE FROM reservations WHERE reservation_id=?", (res_id,))
                    conn.commit()
                    messagebox.showinfo("Success", "Reservation canceled.")
                    self.load_reservations()
            except Exception as e:
                messagebox.showerror("Error", f"Cancel failed: {str(e)}")

    def load_reservations(self):
        self.res_list.delete(*self.res_list.get_children())
        try:
            with get_connection() as conn:
                c = conn.cursor()
                c.execute("SELECT reservation_id, party_size, date, time, table_id FROM reservations ORDER BY date, time")
                for row in c.fetchall():
                    self.res_list.insert('', 'end', values=row)
        except Exception as e:
            pass  # Optionally log error

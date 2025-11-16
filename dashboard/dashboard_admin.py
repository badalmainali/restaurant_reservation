import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox, simpledialog
from db import get_connection

class AdminDashboard(tb.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.pack(fill='both', expand=True, padx=20, pady=20)
        self.selected_reservation_id = None
        self.selected_customer_id = None
        self.build_ui()
        self.load_data()

    def build_ui(self):
        title = tb.Label(self, text=f"Admin Panel - Welcome, {self.app.current_user['username']}", font=("Segoe UI", 24, "bold"))
        title.pack(anchor='w', pady=(0, 20))

        split_frame = tb.Frame(self)
        split_frame.pack(fill='both', expand=True)

        # Reservations Section
        res_frame = tb.Labelframe(split_frame, text="All Reservations", bootstyle=INFO)
        res_frame.pack(side='left', fill='both', expand=True, padx=10, pady=10)

        res_columns = ('ID', 'Name', 'Contact', 'Party', 'Date', 'Time', 'Table')
        self.res_tree = tb.Treeview(res_frame, columns=res_columns, show='headings', bootstyle="secondary")
        for col in res_columns:
            self.res_tree.heading(col, text=col)
            self.res_tree.column(col, width=100, anchor='center')
        self.res_tree.pack(fill='both', expand=True, padx=10, pady=10)
        self.res_tree.bind('<<TreeviewSelect>>', self.on_res_select)

        res_btn_frame = tb.Frame(res_frame)
        res_btn_frame.pack()

        self.res_modify_btn = tb.Button(res_btn_frame, text="Modify Selected", bootstyle=INFO, command=self.modify_reservation, state='disabled')
        self.res_modify_btn.pack(side='left', padx=5, pady=5)

        self.res_cancel_btn = tb.Button(res_btn_frame, text="Cancel Selected", bootstyle=DANGER, command=self.cancel_reservation, state='disabled')
        self.res_cancel_btn.pack(side='left', padx=5, pady=5)

        # Customers Section
        cust_frame = tb.Labelframe(split_frame, text="All Customers", bootstyle=PRIMARY)
        cust_frame.pack(side='left', fill='both', expand=True, padx=10, pady=10)

        cust_columns = ('ID', 'Name', 'Contact')
        self.cust_tree = tb.Treeview(cust_frame, columns=cust_columns, show='headings', bootstyle="secondary")
        for col in cust_columns:
            self.cust_tree.heading(col, text=col)
            self.cust_tree.column(col, width=150, anchor='center')
        self.cust_tree.pack(fill='both', expand=True, padx=10, pady=10)
        self.cust_tree.bind('<<TreeviewSelect>>', self.on_cust_select)

        cust_btn_frame = tb.Frame(cust_frame)
        cust_btn_frame.pack()

        self.cust_edit_btn = tb.Button(cust_btn_frame, text="Edit Selected", bootstyle=INFO, command=self.edit_customer, state='disabled')
        self.cust_edit_btn.pack(side='left', padx=5, pady=5)

        self.cust_delete_btn = tb.Button(cust_btn_frame, text="Delete Selected", bootstyle=DANGER, command=self.delete_customer, state='disabled')
        self.cust_delete_btn.pack(side='left', padx=5, pady=5)

        # Logout Button
        logout_btn = tb.Button(self, text="Logout", bootstyle=SECONDARY, width=12, command=self.logout_admin)
        logout_btn.pack(anchor='e', padx=10, pady=(10, 0))

    def load_data(self):
        self.load_reservations()
        self.load_customers()

    def load_reservations(self):
        conn = get_connection()
        c = conn.cursor()
        c.execute('''
            SELECT r.reservation_id, c.name, c.contact, r.party_size, r.date, r.time, r.table_id
            FROM reservations r
            JOIN customers c ON r.customer_id = c.customer_id
            ORDER BY r.date ASC, r.time ASC
        ''')
        rows = c.fetchall()
        conn.close()

        self.res_tree.delete(*self.res_tree.get_children())
        for r in rows:
            self.res_tree.insert('', 'end', values=r)
        self.res_modify_btn.config(state='disabled')
        self.res_cancel_btn.config(state='disabled')
        self.selected_reservation_id = None

    def load_customers(self):
        conn = get_connection()
        c = conn.cursor()
        c.execute('SELECT customer_id, name, contact FROM customers ORDER BY name')
        rows = c.fetchall()
        conn.close()

        self.cust_tree.delete(*self.cust_tree.get_children())
        for r in rows:
            self.cust_tree.insert('', 'end', values=r)
        self.cust_edit_btn.config(state='disabled')
        self.cust_delete_btn.config(state='disabled')
        self.selected_customer_id = None

    def on_res_select(self, event):
        selected = self.res_tree.selection()
        if selected:
            self.selected_reservation_id = self.res_tree.item(selected[0])['values'][0]
            self.res_modify_btn.config(state='normal')
            self.res_cancel_btn.config(state='normal')
        else:
            self.res_modify_btn.config(state='disabled')
            self.res_cancel_btn.config(state='disabled')
            self.selected_reservation_id = None

    def on_cust_select(self, event):
        selected = self.cust_tree.selection()
        if selected:
            self.selected_customer_id = self.cust_tree.item(selected[0])['values'][0]
            self.cust_edit_btn.config(state='normal')
            self.cust_delete_btn.config(state='normal')
        else:
            self.cust_edit_btn.config(state='disabled')
            self.cust_delete_btn.config(state='disabled')
            self.selected_customer_id = None

    def modify_reservation(self):
        if not self.selected_reservation_id:
            messagebox.showwarning("Selection", "Please select a reservation to modify.")
            return
        selected = self.res_tree.selection()
        if not selected:
            messagebox.showwarning("Selection", "Please select a reservation to modify.")
            return
        item = self.res_tree.item(selected[0])['values']
        # Get old values
        res_id = item[0]
        old_name = item[1]
        old_contact = item[2]
        old_party = item[3]
        old_date = item[4]
        old_time = item[5]
        old_table = item[6]
        # Use simpledialog for each field
        new_name = simpledialog.askstring("Edit Reservation", "Customer name:", initialvalue=old_name)
        new_contact = simpledialog.askstring("Edit Reservation", "Contact:", initialvalue=old_contact)
        new_party = simpledialog.askinteger("Edit Reservation", "Party size:", initialvalue=old_party)
        new_date = simpledialog.askstring("Edit Reservation", "Date (YYYY-MM-DD):", initialvalue=old_date)
        new_time = simpledialog.askstring("Edit Reservation", "Time (HH:MM):", initialvalue=old_time)
        new_table = simpledialog.askinteger("Edit Reservation", "Table number:", initialvalue=old_table)

        if not all([new_name, new_contact, new_party, new_date, new_time, new_table]):
            messagebox.showinfo("Modify", "Modification canceled or missing values.")
            return
        try:
            conn = get_connection()
            c = conn.cursor()
            # Update reservation
            c.execute(
                '''UPDATE reservations
                   SET party_size=?, date=?, time=?, table_id=?
                   WHERE reservation_id=?''',
                (new_party, new_date, new_time, new_table, res_id))
            # Update customer info for reservation
            c.execute(
                '''UPDATE customers
                   SET name=?, contact=?
                   WHERE customer_id=(SELECT customer_id FROM reservations WHERE reservation_id=?)''',
                (new_name, new_contact, res_id))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Reservation fully updated.")
            self.load_reservations()
        except Exception as e:
            messagebox.showerror("Error", f"Update failed: {str(e)}")

    def add_back_button(self):
        btn_back = tb.Button(self, text="Back", bootstyle="secondary", command=self.go_back)
        btn_back.pack(anchor="nw", padx=10, pady=10)

    def go_back(self):
        self.app.show_homepage()

    def cancel_reservation(self):
        if not self.selected_reservation_id:
            messagebox.showwarning("Selection", "Please select a reservation to cancel.")
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to cancel this reservation?"):
            conn = get_connection()
            c = conn.cursor()
            c.execute('DELETE FROM reservations WHERE reservation_id=?', (self.selected_reservation_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Canceled", "Reservation canceled.")
            self.load_reservations()

    def edit_customer(self):
        if not self.selected_customer_id:
            messagebox.showwarning("Selection", "Please select a customer to edit.")
            return
        # For real implementation, add dialogs here as above.
        messagebox.showinfo("Edit", "Edit customer feature coming soon!")

    def delete_customer(self):
        if not self.selected_customer_id:
            messagebox.showwarning("Selection", "Please select a customer to delete.")
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this customer?"):
            conn = get_connection()
            c = conn.cursor()
            c.execute('DELETE FROM customers WHERE customer_id=?', (self.selected_customer_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Deleted", "Customer deleted.")
            self.load_customers()

    def logout_admin(self):
        self.app.logout()

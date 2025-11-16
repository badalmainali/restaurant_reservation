# customers/customers.py
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
from db import get_connection

class CustomerManager(tb.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.pack(fill='both', expand=True, padx=20, pady=20)
        self.selected_customer_id = None
        self.build_ui()
        self.load_customers()

    def build_ui(self):
        search_frame = tb.Frame(self)
        search_frame.pack(fill='x', pady=(0,10))

        tb.Label(search_frame, text="Search Customers:", font=('Segoe UI', 12)).pack(side='left')
        self.search_var = tb.StringVar()
        self.search_entry = tb.Entry(search_frame, textvariable=self.search_var, bootstyle=PRIMARY)
        self.search_entry.pack(side='left', padx=10)
        self.search_entry.bind('<KeyRelease>', lambda e: self.load_customers())

        btn_frame = tb.Frame(self)
        btn_frame.pack(fill='x', pady=10)

        self.add_btn = tb.Button(btn_frame, text="Add Customer", bootstyle=SUCCESS, command=self.add_customer)
        self.add_btn.pack(side='left', padx=10)

        self.edit_btn = tb.Button(btn_frame, text="Edit Selected", bootstyle=INFO, command=self.edit_customer, state='disabled')
        self.edit_btn.pack(side='left', padx=10)

        self.delete_btn = tb.Button(btn_frame, text="Delete Selected", bootstyle=DANGER, command=self.delete_customer, state='disabled')
        self.delete_btn.pack(side='left', padx=10)

        columns = ('ID', 'Name', 'Contact')
        self.tree = tb.Treeview(self, columns=columns, show='headings', bootstyle="secondary")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor='center')
        self.tree.pack(fill='both', expand=True)

        self.tree.bind('<<TreeviewSelect>>', self.on_select)

    def load_customers(self):
        search = self.search_var.get()
        conn = get_connection()
        c = conn.cursor()
        if search:
            c.execute("SELECT customer_id, name, contact FROM customers WHERE name LIKE ? OR contact LIKE ? ORDER BY name",
                      (f"%{search}%", f"%{search}%"))
        else:
            c.execute("SELECT customer_id, name, contact FROM customers ORDER BY name")
        rows = c.fetchall()
        conn.close()

        self.tree.delete(*self.tree.get_children())
        for r in rows:
            self.tree.insert('', 'end', values=r)
        self.clear_selection()

    def on_select(self, event):
        selected = self.tree.selection()
        if selected:
            self.selected_customer_id = self.tree.item(selected[0])['values'][0]
            self.edit_btn.state(['!disabled'])
            self.delete_btn.state(['!disabled'])
        else:
            self.clear_selection()

    def clear_selection(self):
        self.selected_customer_id = None
        self.edit_btn.state(['disabled'])
        self.delete_btn.state(['disabled'])

    def add_customer(self):
        CustomerEditPopup(self, None, self.load_customers)

    def edit_customer(self):
        if not self.selected_customer_id:
            messagebox.showwarning("Select Customer", "Please select a customer to edit.")
            return
        CustomerEditPopup(self, self.selected_customer_id, self.load_customers)

    def delete_customer(self):
        if not self.selected_customer_id:
            messagebox.showwarning("Select Customer", "Please select a customer to delete.")
            return
        if messagebox.askyesno("Delete", "Are you sure to delete this customer? This will NOT delete their reservations."):
            conn = get_connection()
            c = conn.cursor()
            c.execute('DELETE FROM customers WHERE customer_id = ?', (self.selected_customer_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Deleted", "Customer deleted.")
            self.load_customers()

class CustomerEditPopup(tb.Toplevel):
    def __init__(self, parent, customer_id, refresh_callback):
        super().__init__(parent)
        self.title("Edit Customer" if customer_id else "Add Customer")
        self.geometry("350x200")
        self.customer_id = customer_id
        self.refresh_callback = refresh_callback
        self.build_ui()
        if customer_id:
            self.load_customer()

    def build_ui(self):
        tb.Label(self, text="Name:", font=('Segoe UI', 12)).pack(pady=10)
        self.name_entry = tb.Entry(self, bootstyle=PRIMARY)
        self.name_entry.pack(fill='x', padx=20)

        tb.Label(self, text="Contact Number:", font=('Segoe UI', 12)).pack(pady=10)
        self.contact_entry = tb.Entry(self, bootstyle=PRIMARY)
        self.contact_entry.pack(fill='x', padx=20)

        tb.Button(self, text="Save", bootstyle=SUCCESS, command=self.save).pack(pady=20)

    def load_customer(self):
        conn = get_connection()
        c = conn.cursor()
        c.execute('SELECT name, contact FROM customers WHERE customer_id = ?', (self.customer_id,))
        row = c.fetchone()
        conn.close()
        if row:
            self.name_entry.insert(0, row[0])
            self.contact_entry.insert(0, row[1])

    def save(self):
        name = self.name_entry.get().strip()
        contact = self.contact_entry.get().strip()
        if not name or not contact:
            messagebox.showerror("Input Error", "Please fill both fields")
            return
        conn = get_connection()
        c = conn.cursor()
        # Check duplicate contact for new or updating customer
        if self.customer_id:
            c.execute('SELECT customer_id FROM customers WHERE contact = ? AND customer_id != ?', (contact, self.customer_id))
        else:
            c.execute('SELECT customer_id FROM customers WHERE contact = ?', (contact,))
        if c.fetchone():
            messagebox.showerror("Conflict", "Contact number already exists.")
            conn.close()
            return
        if self.customer_id:
            c.execute('UPDATE customers SET name = ?, contact = ? WHERE customer_id = ?', (name, contact, self.customer_id))
        else:
            c.execute('INSERT INTO customers (name, contact) VALUES (?, ?)', (name, contact))
        conn.commit()
        conn.close()
        messagebox.showinfo("Saved", "Customer details saved.")
        self.destroy()
        self.refresh_callback()

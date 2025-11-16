# navigation_bar.py
import ttkbootstrap as tb

class NavigationBar(tb.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.pack(fill='x')
        self.build_ui()

    def build_ui(self):
        btn_home = tb.Button(self, text="Home", bootstyle="light", command=self.app.show_homepage)
        btn_home.pack(side="left", padx=5, pady=5)
        btn_res = tb.Button(self, text="Reservations", bootstyle="light", command=self.app.show_reservations)
        btn_res.pack(side="left", padx=5, pady=5)
        btn_cust = tb.Button(self, text="Customers", bootstyle="light", command=self.app.show_customers)
        btn_cust.pack(side="left", padx=5, pady=5)
        btn_events = tb.Button(self, text="Events", bootstyle="light", command=self.app.show_events)
        btn_events.pack(side="left", padx=5, pady=5)
        if self.app.current_user and self.app.current_user.get('role') == 'admin':
            btn_admin = tb.Button(self, text="Admin Dashboard", bootstyle="light", command=self.app.show_admin_dashboard)
            btn_admin.pack(side="left", padx=5, pady=5)
        btn_logout = tb.Button(self, text="Logout", bootstyle="danger-outline", command=self.app.logout)
        btn_logout.pack(side="right", padx=10, pady=5)

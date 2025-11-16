import ttkbootstrap as tb
from db import init_db
from homepage import HomePage
from admin_login_screen import AdminLogin
from dashboard.dashboard_admin import AdminDashboard
from dashboard.dashboard_user import UserDashboard
from events.events_admin import EventsAdmin
from events.events_user import EventsUser
from reservations.reservations import ReservationManager
from customers.customers import CustomerManager
from navigation_bar import NavigationBar
from authentication.user_auth import UserAuth


class RestaurantReservationApp(tb.Window):
    def __init__(self):
        super().__init__(themename="flatly")
        self.title("Restaurant Reservation System - Advanced")
        self.geometry("1100x550")
        self.current_user = None
        init_db()
        self.nav_frame = None
        self.content_frame = tb.Frame(self)
        self.content_frame.pack(fill='both', expand=True)
        self.show_homepage()

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        if self.nav_frame:
            self.nav_frame.destroy()
            self.nav_frame = None

    def show_homepage(self):
        self.clear_content()
        self.homepage = HomePage(self.content_frame, self)
        self.homepage.pack(fill='both', expand=True)

    def show_user_auth(self):
        self.clear_content()
        self.user_auth = UserAuth(self.content_frame, self)
        self.user_auth.pack(fill='both', expand=True)

    def show_admin_login(self):
        self.clear_content()
        self.admin_login = AdminLogin(self.content_frame, self)
        self.admin_login.pack(fill='both', expand=True)

    def on_login_success(self, userinfo):
        self.current_user = userinfo
        if self.nav_frame:
            self.nav_frame.destroy()
        self.nav_frame = NavigationBar(self, self)
        self.nav_frame.pack(fill='x')
        if userinfo['role'] == 'admin':
            self.show_admin_dashboard()
        else:
            self.show_user_dashboard()

    def show_user_dashboard(self):
        self.clear_content()
        self.user_dashboard = UserDashboard(self.content_frame, self)
        self.user_dashboard.pack(fill='both', expand=True)

    def show_admin_dashboard(self):
        self.clear_content()
        self.admin_dashboard = AdminDashboard(self.content_frame, self)
        self.admin_dashboard.pack(fill='both', expand=True)

    def show_reservations(self):
        self.clear_content()
        self.reservation_manager = ReservationManager(self.content_frame, self)
        self.reservation_manager.pack(fill='both', expand=True)

    def show_customers(self):
        self.clear_content()
        self.customer_manager = CustomerManager(self.content_frame, self)
        self.customer_manager.pack(fill='both', expand=True)

    def show_events(self):
        self.clear_content()
        if self.current_user and self.current_user.get('role') == 'admin':
            self.events_admin = EventsAdmin(self.content_frame, self)
            self.events_admin.pack(fill='both', expand=True)
        else:
            self.events_user = EventsUser(self.content_frame, self)
            self.events_user.pack(fill='both', expand=True)

    def logout(self):
        self.current_user = None
        if self.nav_frame:
            self.nav_frame.destroy()
            self.nav_frame = None
        self.show_homepage()


if __name__ == "__main__":
    app = RestaurantReservationApp()
    app.mainloop()

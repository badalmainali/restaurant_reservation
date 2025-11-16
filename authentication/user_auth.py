import ttkbootstrap as tb
from auth.login import LoginPage
from auth.register import RegisterPage
from navigation_bar import NavigationBar

class UserAuth(tb.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.pack(fill='both', expand=True)
        self.login_page = LoginPage(self, self.on_login_success, self.show_register)
        self.register_page = RegisterPage(self, self.show_login)
        self.login_page.pack(fill='both', expand=True)
        self.register_page.pack_forget()

    def show_register(self):
        self.login_page.pack_forget()
        self.register_page.pack(fill='both', expand=True)

    def show_login(self):
        self.register_page.pack_forget()
        self.login_page.pack(fill='both', expand=True)

    def on_login_success(self, userinfo):
        self.app.current_user = userinfo
        # Destroy nav_frame if exists to refresh navigation bar
        if hasattr(self.app, 'nav_frame') and self.app.nav_frame:
            self.app.nav_frame.destroy()
        self.app.nav_frame = NavigationBar(self.app, self.app)
        self.app.nav_frame.pack(fill='x')
        if userinfo['role'] == 'admin':
            self.app.show_admin_dashboard()
        else:
            self.app.show_user_dashboard()

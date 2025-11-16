import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
from db import get_connection, hash_password
from PIL import Image, ImageTk, ImageDraw, ImageFilter

class AdminLogin(tb.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.gradient_img = None
        self.tk_gradient = None
        self.bg_label = None
        self.card = None
        self.image_label = None
        self.admin_img = None
        self.pack(fill='both', expand=True)
        self.bind("<Configure>", self.on_resize)
        self.after(50, self.build_ui)

    def build_ui(self):
        # Clean up old widgets
        if self.card: self.card.destroy()
        if self.image_label: self.image_label.destroy()

        card_width = 420
        card_height = 420
        area_width = card_width * 2 + 30
        area_height = card_height + 60

        # Glass overlay region for card (right side)
        if self.gradient_img and self.winfo_width() > 1 and self.winfo_height() > 1:
            try:
                left = (self.winfo_width() - area_width) // 2 + card_width + 20
                top = (self.winfo_height() - card_height) // 2
                region = self.gradient_img.crop((left, top, left + card_width, top + card_height))
                region = region.filter(ImageFilter.GaussianBlur(18)).convert('RGBA')
                glass_overlay = Image.new("RGBA", (card_width, card_height), (245, 250, 255, 120))
                glass_img = Image.alpha_composite(region, glass_overlay)
                self.tk_glass = ImageTk.PhotoImage(glass_img)
                if hasattr(self, "glass_label") and self.glass_label:
                    self.glass_label.destroy()
                self.glass_label = tb.Label(self, image=self.tk_glass, borderwidth=0)
                self.glass_label.place(x=left, y=top, width=card_width, height=card_height)
            except Exception:
                self.glass_label = None

        # ---- Left: Admin image ----
        try:
            img = Image.open("images/admin.png")  # Change path/filename as needed
            img_w, img_h = 270, 270
            img = img.resize((img_w, img_h), Image.LANCZOS)
            self.admin_img = ImageTk.PhotoImage(img)
            self.image_label = tb.Label(self, image=self.admin_img, borderwidth=0)
            self.image_label.place(
                x=(self.winfo_width() - area_width) // 2 + 30,
                y=(self.winfo_height() - img_h) // 2,
                width=img_w, height=img_h
            )
        except Exception:
            pass

        # ---- Right: Login "glass" card ----
        style = tb.Style()
        style.configure("GlassLoginCard.TFrame", background="#F4F8FB", borderwidth=0)

        right_x = (self.winfo_width() - area_width) // 2 + card_width + 20
        top = (self.winfo_height() - card_height) // 2

        self.card = tb.Frame(self, style="GlassLoginCard.TFrame", borderwidth=0)
        self.card.place(x=right_x, y=top, width=card_width, height=card_height)

        tb.Label(
            self.card,
            text="Admin Login",
            font=("Segoe UI", 26, "bold"),
            foreground="#183153",
            background=None,
            anchor='center'
        ).pack(pady=(22, 20))

        # Username and password fields
        tb.Label(self.card, text="Username:", font=("Segoe UI", 13)).pack(anchor='w', pady=(8,1), padx=22)
        self.username_entry = tb.Entry(self.card, font=("Segoe UI", 12), bootstyle="info", width=22)
        self.username_entry.pack(pady=4, padx=22)

        tb.Label(self.card, text="Password:", font=("Segoe UI", 13)).pack(anchor='w', pady=(14,1), padx=22)
        self.password_entry = tb.Entry(self.card, font=("Segoe UI", 12), show="*", bootstyle="info", width=22)
        self.password_entry.pack(pady=4, padx=22)

        # Action buttons
        tb.Button(
            self.card, text="Login",
            bootstyle="success outline", width=22,
            command=self.login
        ).pack(pady=(24, 7), padx=22)
        tb.Button(
            self.card, text="Back",
            bootstyle="secondary outline", width=22,
            command=self.go_back
        ).pack(pady=(0, 8), padx=22)

    def on_resize(self, event):
        width = max(event.width, 100)
        height = max(event.height, 100)
        self.gradient_img = Image.new('RGB', (width, height), color=0)
        draw = ImageDraw.Draw(self.gradient_img)
        start_color = (65, 105, 225)
        end_color = (240, 248, 255)
        for i in range(height):
            r = int(start_color[0] + float(i)/(height-1)*(end_color[0]-start_color[0]))
            g = int(start_color[1] + float(i)/(height-1)*(end_color[1]-start_color[1]))
            b = int(start_color[2] + float(i)/(height-1)*(end_color[2]-start_color[2]))
            draw.line([(0, i), (width, i)], fill=(r, g, b))
        self.tk_gradient = ImageTk.PhotoImage(self.gradient_img)
        if self.bg_label:
            self.bg_label.configure(image=self.tk_gradient)
        else:
            self.bg_label = tb.Label(self, image=self.tk_gradient)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        self.build_ui()

    def go_back(self):
        self.app.show_homepage()

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password.")
            return
        pw_hash = hash_password(password)
        try:
            with get_connection() as conn:
                c = conn.cursor()
                c.execute(
                    "SELECT role FROM users WHERE username = ? AND password_hash = ?",
                    (username, pw_hash)
                )
                result = c.fetchone()
            if result and result[0] == "admin":
                if hasattr(self.app, 'nav_frame') and self.app.nav_frame:
                    self.app.nav_frame.destroy()
                    self.app.nav_frame = None
                from navigation_bar import NavigationBar
                self.app.nav_frame = NavigationBar(self.app, self.app)
                self.app.nav_frame.pack(fill='x')
                self.app.current_user = {'username': username, 'role': 'admin'}
                self.app.show_admin_dashboard()
            else:
                messagebox.showerror("Error", "Invalid admin credentials.")
        except Exception as e:
            messagebox.showerror("Error", f"Login failed: {str(e)}")

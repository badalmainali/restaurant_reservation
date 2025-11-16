import ttkbootstrap as tb
from ttkbootstrap.constants import *
from PIL import Image, ImageTk, ImageDraw, ImageFilter

class HomePage(tb.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.gradient_img = None
        self.tk_gradient = None
        self.bg_label = None
        self.card = None
        self.glass_label = None
        self.pack(fill='both', expand=True)
        self.bind("<Configure>", self.on_resize)
        self.after(50, self.build_ui)

    def build_ui(self):
        # Clear old glass/card if resizing
        if self.card: self.card.destroy()
        if self.glass_label: self.glass_label.destroy()

        # Compute required width for headline
        test_font = ("Segoe UI", 32, "bold")
        temp = tb.Label(self, text="Welcome to Restaurant App", font=test_font)
        temp.update_idletasks()
        text_w = temp.winfo_reqwidth() + 120
        card_width = max(700, text_w)
        card_height = 340
        temp.destroy()

        # Make blurred "glass" overlay
        if self.gradient_img and self.winfo_width() > 1 and self.winfo_height() > 1:
            try:
                left = (self.winfo_width() - card_width) // 2
                top = (self.winfo_height() - card_height) // 2
                region = self.gradient_img.crop((left, top, left+card_width, top+card_height))
                region = region.filter(ImageFilter.GaussianBlur(24)).convert('RGBA')
                white_overlay = Image.new("RGBA", (card_width, card_height), (255, 255, 255, 110))
                glass_img = Image.alpha_composite(region, white_overlay)
                self.tk_glass = ImageTk.PhotoImage(glass_img)
                self.glass_label = tb.Label(self, image=self.tk_glass, borderwidth=0, highlightthickness=0)
                self.glass_label.place(x=left, y=top, width=card_width, height=card_height)
                self.glass_label.lower()  # Behind the card
            except Exception:
                pass

        # Shadow frame for depth (optional)
        shadow = tb.Frame(self, style="secondary.TFrame")
        shadow.place(relx=0.5, rely=0.4, anchor='center', width=card_width+32, height=card_height+32)
        shadow.lower()

        # Stylish modern card with highlight, rounded look
        self.card = tb.Frame(
            self,
            style="secondary.TFrame",
            padding=(36, 32),
            borderwidth=1,
            relief="flat"
        )
        self.card.place(relx=0.5, rely=0.4, anchor='center', width=card_width, height=card_height)

        ## Optional: Add logo/icon/top accent ##
        #logo = tb.Label(self.card, text="🍽", font=("Segoe UI Emoji", 36))
        #logo.pack(pady=(0,10))

        # Modern Title
        tb.Label(
            self.card,
            text="Welcome to Restaurant App",
            font=("Segoe UI", 32, "bold"),
            bootstyle="inverse-secondary",
            anchor='center'
        ).pack(pady=(4, 38))

        # Buttons (flat+outline)
        tb.Button(
            self.card,
            text="User",
            bootstyle=PRIMARY + " outline",
            width=22,
            command=self.goto_user_auth
        ).pack(pady=12)

        tb.Button(
            self.card,
            text="Admin",
            bootstyle=INFO + " outline",   # or just INFO
            width=22,
            command=self.goto_admin_login
     ).pack()


    def on_resize(self, event):
        width = max(event.width, 100)
        height = max(event.height, 100)

        # Create vertical gradient background
        self.gradient_img = Image.new('RGB', (width, height), color=0)
        draw = ImageDraw.Draw(self.gradient_img)
        start_color = (65, 105, 225)
        end_color = (240, 248, 255)

        for i in range(height):
            r = int(start_color[0] + (float(i) / (height - 1)) * (end_color[0] - start_color[0]))
            g = int(start_color[1] + (float(i) / (height - 1)) * (end_color[1] - start_color[1]))
            b = int(start_color[2] + (float(i) / (height - 1)) * (end_color[2] - start_color[2]))
            draw.line([(0, i), (width, i)], fill=(r, g, b))

        self.tk_gradient = ImageTk.PhotoImage(self.gradient_img)
        if self.bg_label:
            self.bg_label.configure(image=self.tk_gradient)
        else:
            self.bg_label = tb.Label(self, image=self.tk_gradient)
            self.bg_label.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.build_ui()

    def goto_user_auth(self):
        self.app.show_user_auth()

    def goto_admin_login(self):
        self.app.show_admin_login()

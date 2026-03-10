"""
gui.py
──────────────────────────────────────────────────────────────
Restaurant Recommender System — Desktop GUI
Uses customtkinter for a modern, dark-themed window app.

Install:  pip install customtkinter
Run:      python gui.py
──────────────────────────────────────────────────────────────
"""

import customtkinter as ctk
from tkinter import messagebox
import threading
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "core"))
from cf_engine import RestaurantCF

# ── Theme ──────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# ── Palette ────────────────────────────────────────────────
BG        = "#0F0F0F"
PANEL     = "#1A1A1A"
CARD      = "#222222"
CARD_HOV  = "#2A2A2A"
ACCENT    = "#FF6B35"
ACCENT2   = "#FFB347"
GREEN     = "#2ECC71"
BLUE      = "#3498DB"
MUTED     = "#666666"
TEXT      = "#F0F0F0"
TEXT_DIM  = "#AAAAAA"
BORDER    = "#333333"

FONT_TITLE  = ("Georgia",    26, "bold")
FONT_HEAD   = ("Georgia",    18, "bold")
FONT_SUB    = ("Arial",      13, "bold")
FONT_BODY   = ("Arial",      12)
FONT_SMALL  = ("Arial",      10)
FONT_MONO   = ("Courier New",11)
FONT_STAR   = ("Arial",      14)


# ══════════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ══════════════════════════════════════════════════════════════
class RestaurantApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("🍽️  Restaurant Recommender  —  Collaborative Filtering")
        self.geometry("1200x760")
        self.minsize(1000, 680)
        self.configure(fg_color=BG)

        self.cf       = RestaurantCF()
        self.username = ctk.StringVar()
        self.logged_in = False

        self._build_login()

    # ──────────────────────────────────────────────────────
    #  LOGIN SCREEN
    # ──────────────────────────────────────────────────────
    def _build_login(self):
        self.login_frame = ctk.CTkFrame(self, fg_color=BG)
        self.login_frame.place(relx=0.5, rely=0.5, anchor="center")

        # Logo
        ctk.CTkLabel(self.login_frame, text="🍽️", font=("Arial", 64)).pack(pady=(0, 8))
        ctk.CTkLabel(self.login_frame, text="Restaurant Recommender",
                     font=FONT_TITLE, text_color=ACCENT).pack()
        ctk.CTkLabel(self.login_frame, text="Powered by Collaborative Filtering",
                     font=FONT_BODY, text_color=MUTED).pack(pady=(4, 32))

        # Name entry
        ctk.CTkLabel(self.login_frame, text="Enter your name to continue",
                     font=FONT_SUB, text_color=TEXT_DIM).pack()
        self.name_entry = ctk.CTkEntry(
            self.login_frame, textvariable=self.username,
            width=320, height=44, font=FONT_SUB,
            placeholder_text="e.g. Daksh, Priya, Rohan ...",
            border_color=ACCENT, fg_color=CARD
        )
        self.name_entry.pack(pady=12)
        self.name_entry.bind("<Return>", lambda e: self._login())

        ctk.CTkButton(
            self.login_frame, text="Get Started →", width=320, height=44,
            font=FONT_SUB, fg_color=ACCENT, hover_color=ACCENT2,
            text_color="#000000", corner_radius=8, command=self._login
        ).pack(pady=4)

        # Hint
        ctk.CTkLabel(self.login_frame,
                     text="Existing users: Aarav · Priya · Rohan · Sneha · Vikram · Neha · Arjun",
                     font=FONT_SMALL, text_color=MUTED).pack(pady=(20, 0))

    def _login(self):
        name = self.username.get().strip()
        if not name:
            messagebox.showwarning("Name required", "Please enter your name.")
            return

        is_new = not self.cf.user_exists(name)
        self.cf.register_user(name)
        self.logged_in = True

        self.login_frame.destroy()
        self._build_main()

        if is_new:
            self._show_toast(f"Welcome, {name}! 👋  New account created.")
        else:
            hist = self.cf.get_history(name)
            self._show_toast(f"Welcome back, {name}! You've rated {len(hist)} restaurants.")

    # ──────────────────────────────────────────────────────
    #  MAIN LAYOUT
    # ──────────────────────────────────────────────────────
    def _build_main(self):
        # ── Sidebar ──
        self.sidebar = ctk.CTkFrame(self, width=220, fg_color=PANEL, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # App name
        ctk.CTkLabel(self.sidebar, text="🍽️", font=("Arial", 32)).pack(pady=(24, 0))
        ctk.CTkLabel(self.sidebar, text="FoodCF", font=("Georgia", 18, "bold"),
                     text_color=ACCENT).pack()
        ctk.CTkLabel(self.sidebar, text=self.username.get(),
                     font=FONT_SMALL, text_color=TEXT_DIM).pack(pady=(2, 24))

        ctk.CTkFrame(self.sidebar, height=1, fg_color=BORDER).pack(fill="x", padx=16)

        # Nav buttons
        self.nav_buttons = {}
        nav_items = [
            ("🌟  Recommendations", "recs"),
            ("🍴  Rate a Restaurant", "rate"),
            ("📋  My History", "history"),
            ("🔍  Explore Similar", "similar"),
            ("📊  All Restaurants", "browse"),
        ]
        for label, key in nav_items:
            btn = ctk.CTkButton(
                self.sidebar, text=label, anchor="w",
                font=FONT_BODY, height=40, corner_radius=6,
                fg_color="transparent", hover_color=CARD,
                text_color=TEXT_DIM, command=lambda k=key: self._switch_tab(k)
            )
            btn.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[key] = btn

        # Stats at bottom
        ctk.CTkFrame(self.sidebar, height=1, fg_color=BORDER).pack(fill="x", padx=16, pady=(16, 0))
        stats = self.cf.get_stats()
        ctk.CTkLabel(self.sidebar, text=f"🏠  {stats['total_restaurants']} Restaurants",
                     font=FONT_SMALL, text_color=MUTED).pack(anchor="w", padx=20, pady=(12, 2))
        ctk.CTkLabel(self.sidebar, text=f"👥  {stats['total_users']} Users",
                     font=FONT_SMALL, text_color=MUTED).pack(anchor="w", padx=20, pady=2)
        ctk.CTkLabel(self.sidebar, text=f"⭐  {stats['total_ratings']} Ratings",
                     font=FONT_SMALL, text_color=MUTED).pack(anchor="w", padx=20, pady=2)

        # Sign out
        ctk.CTkButton(
            self.sidebar, text="↩  Switch User", font=FONT_SMALL,
            fg_color="transparent", hover_color=CARD, text_color=MUTED,
            command=self._logout
        ).pack(side="bottom", pady=16, fill="x", padx=12)

        # ── Main content area ──
        self.content = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.content.pack(side="right", fill="both", expand=True)

        # Toast label (hidden by default)
        self.toast_label = ctk.CTkLabel(
            self.content, text="", font=FONT_SMALL,
            fg_color="#1E3A2E", text_color=GREEN,
            corner_radius=6, padx=16, pady=6
        )

        # Frames for each tab
        self.tabs = {}
        self.current_tab = None

        self._switch_tab("recs")

    def _switch_tab(self, key: str):
        # Update nav button styles
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color=CARD, text_color=ACCENT)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_DIM)

        # Clear and rebuild content
        for w in self.content.winfo_children():
            if w != self.toast_label:
                w.destroy()

        self.current_tab = key
        builders = {
            "recs":    self._build_recs_tab,
            "rate":    self._build_rate_tab,
            "history": self._build_history_tab,
            "similar": self._build_similar_tab,
            "browse":  self._build_browse_tab,
        }
        builders[key]()

    # ──────────────────────────────────────────────────────
    #  TOAST NOTIFICATION
    # ──────────────────────────────────────────────────────
    def _show_toast(self, msg: str, color: str = GREEN):
        self.toast_label.configure(text=f"  ✓  {msg}", text_color=color,
                                   fg_color="#1E3A2E" if color == GREEN else "#3A1E1E")
        self.toast_label.place(relx=0.5, rely=0.97, anchor="s")
        self.after(3000, lambda: self.toast_label.place_forget())

    # ──────────────────────────────────────────────────────
    #  TAB: RECOMMENDATIONS
    # ──────────────────────────────────────────────────────
    def _build_recs_tab(self):
        # Header
        hdr = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=0, height=80)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="🌟  Your Recommendations",
                     font=FONT_HEAD, text_color=TEXT).pack(side="left", padx=24, pady=20)

        # Controls bar
        ctrl = ctk.CTkFrame(self.content, fg_color=CARD, corner_radius=8)
        ctrl.pack(fill="x", padx=20, pady=(14, 0))

        ctk.CTkLabel(ctrl, text="Method:", font=FONT_BODY, text_color=TEXT_DIM).pack(side="left", padx=(16, 4), pady=10)
        self.rec_method = ctk.CTkSegmentedButton(
            ctrl, values=["User-Based CF", "Item-Based CF"],
            font=FONT_SMALL, fg_color=PANEL,
            selected_color=ACCENT, selected_hover_color=ACCENT2,
            unselected_color=PANEL, unselected_hover_color=BORDER,
            text_color=TEXT
        )
        self.rec_method.set("User-Based CF")
        self.rec_method.pack(side="left", padx=8, pady=10)

        ctk.CTkLabel(ctrl, text="Max Price ₹:", font=FONT_BODY, text_color=TEXT_DIM).pack(side="left", padx=(20, 4))
        self.rec_price = ctk.CTkEntry(ctrl, width=90, height=32, font=FONT_BODY,
                                      placeholder_text="Any", fg_color=PANEL, border_color=BORDER)
        self.rec_price.pack(side="left", pady=10)

        ctk.CTkLabel(ctrl, text="City:", font=FONT_BODY, text_color=TEXT_DIM).pack(side="left", padx=(16, 4))
        self.rec_city = ctk.CTkEntry(ctrl, width=110, height=32, font=FONT_BODY,
                                     placeholder_text="Any", fg_color=PANEL, border_color=BORDER)
        self.rec_city.pack(side="left", pady=10)

        ctk.CTkButton(
            ctrl, text="Generate ✨", width=120, height=32,
            font=FONT_SMALL, fg_color=ACCENT, hover_color=ACCENT2,
            text_color="#000", corner_radius=6, command=self._run_recommendations
        ).pack(side="right", padx=16, pady=10)

        # Results area
        self.rec_scroll = ctk.CTkScrollableFrame(self.content, fg_color=BG, corner_radius=0)
        self.rec_scroll.pack(fill="both", expand=True, padx=20, pady=14)

        self._run_recommendations()

    def _run_recommendations(self):
        # Clear old cards
        for w in self.rec_scroll.winfo_children():
            w.destroy()

        method_str = self.rec_method.get()
        method     = "item" if "Item" in method_str else "user"
        price_raw  = self.rec_price.get().strip()
        city_raw   = self.rec_city.get().strip()
        price_max  = int(price_raw) if price_raw.isdigit() else None
        city       = city_raw if city_raw else None

        recs = self.cf.recommend(self.username.get(), top_n=10,
                                  method=method, price_max=price_max, city=city)

        if not recs:
            ctk.CTkLabel(self.rec_scroll,
                         text="No recommendations found.\nTry adjusting filters or rate more restaurants.",
                         font=FONT_SUB, text_color=MUTED).pack(pady=60)
            return

        # Section labels
        same  = [r for r in recs if not r["is_cross_cuisine"]]
        cross = [r for r in recs if r["is_cross_cuisine"]]

        if same:
            ctk.CTkLabel(self.rec_scroll, text="Based on your taste",
                         font=FONT_SUB, text_color=TEXT_DIM).pack(anchor="w", pady=(8, 4))
            for r in same:
                self._rec_card(self.rec_scroll, r)

        if cross:
            ctk.CTkLabel(self.rec_scroll, text="🌍  Explore something different",
                         font=FONT_SUB, text_color=ACCENT2).pack(anchor="w", pady=(16, 4))
            for r in cross:
                self._rec_card(self.rec_scroll, r, highlight=True)

        # Similar users note
        similar = self.cf.get_similar_users(self.username.get(), top_n=3)
        if similar:
            names = ",  ".join(u["user"] + " (" + str(u["similarity"]) + ")" for u in similar)
            ctk.CTkLabel(self.rec_scroll,
                         text="👥  Most similar users:  " + names,
                         font=FONT_SMALL, text_color=MUTED).pack(anchor="w", pady=(16, 4))

    def _rec_card(self, parent, r: dict, highlight: bool = False):
        card = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=10)
        card.pack(fill="x", pady=5)

        # Left colour strip
        accent_color = ACCENT2 if highlight else ACCENT
        strip = ctk.CTkFrame(card, width=5, fg_color=accent_color, corner_radius=0)
        strip.pack(side="left", fill="y")

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(side="left", fill="both", expand=True, padx=14, pady=10)

        # Row 1: name + predicted rating
        row1 = ctk.CTkFrame(body, fg_color="transparent")
        row1.pack(fill="x")
        ctk.CTkLabel(row1, text=r["name"], font=FONT_SUB, text_color=TEXT).pack(side="left")

        stars_filled = round(r["predicted_rating"])
        stars_str    = "★" * stars_filled + "☆" * (5 - stars_filled)
        ctk.CTkLabel(row1, text=f"{stars_str}  {r['predicted_rating']}/5",
                     font=FONT_STAR, text_color=ACCENT).pack(side="right", padx=8)

        # Row 2: meta
        meta = f"{r['cuisine']}   ·   {r['city']}   ·   ₹{r['price']}/person"
        ctk.CTkLabel(body, text=meta, font=FONT_SMALL, text_color=TEXT_DIM).pack(anchor="w", pady=2)

        # Row 3: reason + tags
        ctk.CTkLabel(body, text="💡  " + r["reason"],
                     font=FONT_SMALL, text_color=GREEN).pack(anchor="w")
        tags = "  ".join("#" + t for t in r["tags"])
        ctk.CTkLabel(body, text=tags, font=FONT_SMALL, text_color=MUTED).pack(anchor="w", pady=(2, 0))

    # ──────────────────────────────────────────────────────
    #  TAB: RATE A RESTAURANT
    # ──────────────────────────────────────────────────────
    def _build_rate_tab(self):
        hdr = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=0, height=80)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="🍴  Rate a Restaurant You Visited",
                     font=FONT_HEAD, text_color=TEXT).pack(side="left", padx=24, pady=20)

        # Search bar
        search_frame = ctk.CTkFrame(self.content, fg_color=CARD, corner_radius=8)
        search_frame.pack(fill="x", padx=20, pady=(14, 0))

        ctk.CTkLabel(search_frame, text="Search:", font=FONT_BODY, text_color=TEXT_DIM).pack(side="left", padx=(16, 4), pady=10)
        self.search_var = ctk.StringVar()
        self.search_var.trace("w", lambda *a: self._refresh_restaurant_list())
        ctk.CTkEntry(search_frame, textvariable=self.search_var, width=300, height=32,
                     font=FONT_BODY, placeholder_text="Name, cuisine, city, or tag...",
                     fg_color=PANEL, border_color=BORDER).pack(side="left", pady=10)

        ctk.CTkLabel(search_frame, text="Cuisine:", font=FONT_BODY, text_color=TEXT_DIM).pack(side="left", padx=(20, 4))
        self.filter_cuisine = ctk.CTkEntry(search_frame, width=110, height=32, font=FONT_BODY,
                                           placeholder_text="Any", fg_color=PANEL, border_color=BORDER)
        self.filter_cuisine.pack(side="left", pady=10)
        self.filter_cuisine.bind("<Return>", lambda e: self._refresh_restaurant_list())

        ctk.CTkButton(search_frame, text="Filter", width=80, height=32,
                      font=FONT_SMALL, fg_color=BLUE, hover_color="#2980B9",
                      text_color=TEXT, corner_radius=6,
                      command=self._refresh_restaurant_list).pack(side="left", padx=8, pady=10)

        # Table header
        thead = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=0, height=32)
        thead.pack(fill="x", padx=20, pady=(10, 0))
        for col, w in [("Restaurant", 260), ("Cuisine", 140), ("City", 110), ("₹/person", 80), ("Comm.Rating", 100), ("", 80)]:
            ctk.CTkLabel(thead, text=col, width=w, font=FONT_SMALL, text_color=MUTED,
                         anchor="w").pack(side="left", padx=4, pady=4)

        # Scrollable list
        self.rate_scroll = ctk.CTkScrollableFrame(self.content, fg_color=BG, corner_radius=0)
        self.rate_scroll.pack(fill="both", expand=True, padx=20, pady=4)

        self._refresh_restaurant_list()

    def _refresh_restaurant_list(self):
        for w in self.rate_scroll.winfo_children():
            w.destroy()

        q       = self.search_var.get().strip().lower()
        cuisine = self.filter_cuisine.get().strip()

        rests = self.cf.get_all_restaurants(
            cuisine=cuisine if cuisine else None
        )
        if q:
            rests = [r for r in rests if
                     q in r["name"].lower() or q in r["cuisine"].lower() or
                     q in r["city"].lower() or any(q in t for t in r["tags"])]

        if not rests:
            ctk.CTkLabel(self.rate_scroll, text="No restaurants found.",
                         font=FONT_BODY, text_color=MUTED).pack(pady=30)
            return

        # Already rated by user
        rated_ids = {r["id"] for r in self.cf.get_history(self.username.get())}

        for r in rests[:40]:
            row = ctk.CTkFrame(self.rate_scroll, fg_color=CARD, corner_radius=6)
            row.pack(fill="x", pady=3)

            already = r["id"] in rated_ids
            dim     = MUTED if already else TEXT

            ctk.CTkLabel(row, text=r["name"],  width=260, font=FONT_BODY, text_color=dim, anchor="w").pack(side="left", padx=(12, 4), pady=8)
            ctk.CTkLabel(row, text=r["cuisine"], width=140, font=FONT_SMALL, text_color=MUTED, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=r["city"],    width=110, font=FONT_SMALL, text_color=MUTED, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"₹{r['price']}", width=80, font=FONT_SMALL, text_color=MUTED, anchor="w").pack(side="left", padx=4)

            cr = r.get("community_rating")
            cr_str = f"⭐ {cr}" if cr else "—"
            ctk.CTkLabel(row, text=cr_str, width=100, font=FONT_SMALL, text_color=ACCENT, anchor="w").pack(side="left", padx=4)

            if already:
                ctk.CTkLabel(row, text="✓ Rated", width=80, font=FONT_SMALL,
                             text_color=GREEN).pack(side="right", padx=12)
            else:
                ctk.CTkButton(
                    row, text="Rate", width=70, height=26,
                    font=FONT_SMALL, fg_color=ACCENT, hover_color=ACCENT2,
                    text_color="#000", corner_radius=5,
                    command=lambda rid=r["id"], rname=r["name"]: self._open_rate_dialog(rid, rname)
                ).pack(side="right", padx=12, pady=6)

    def _open_rate_dialog(self, rid: str, rname: str):
        """Popup dialog to rate a restaurant."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Rate Restaurant")
        dialog.geometry("400x280")
        dialog.resizable(False, False)
        dialog.configure(fg_color=PANEL)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Rate Your Experience",
                     font=FONT_HEAD, text_color=ACCENT).pack(pady=(24, 4))
        ctk.CTkLabel(dialog, text=rname, font=FONT_SUB, text_color=TEXT).pack()

        ctk.CTkLabel(dialog, text="Your Rating (1 = Poor, 5 = Excellent)",
                     font=FONT_SMALL, text_color=TEXT_DIM).pack(pady=(20, 6))

        rating_var = ctk.IntVar(value=4)
        slider = ctk.CTkSlider(dialog, from_=1, to=5, number_of_steps=8,
                                variable=rating_var, width=280,
                                button_color=ACCENT, button_hover_color=ACCENT2,
                                progress_color=ACCENT, fg_color=BORDER)
        slider.pack()

        rating_lbl = ctk.CTkLabel(dialog, text="★★★★☆  4/5", font=FONT_STAR, text_color=ACCENT)
        rating_lbl.pack(pady=6)

        def update_stars(val):
            v = round(float(val))
            rating_lbl.configure(text="★" * v + "☆" * (5 - v) + f"  {v}/5")

        slider.configure(command=update_stars)

        def submit():
            rating = round(float(rating_var.get()))
            self.cf.add_rating(self.username.get(), rid, rating)
            dialog.destroy()
            self._refresh_restaurant_list()
            self._show_toast(f"Rated '{rname}' → {rating}/5  ✓")

        ctk.CTkButton(dialog, text="Submit Rating", width=200, height=40,
                      font=FONT_SUB, fg_color=ACCENT, hover_color=ACCENT2,
                      text_color="#000", corner_radius=8, command=submit).pack(pady=(16, 0))

    # ──────────────────────────────────────────────────────
    #  TAB: HISTORY
    # ──────────────────────────────────────────────────────
    def _build_history_tab(self):
        hdr = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=0, height=80)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        hist = self.cf.get_history(self.username.get())
        ctk.CTkLabel(hdr, text=f"📋  Your Ratings  ({len(hist)} restaurants)",
                     font=FONT_HEAD, text_color=TEXT).pack(side="left", padx=24, pady=20)

        scroll = ctk.CTkScrollableFrame(self.content, fg_color=BG, corner_radius=0)
        scroll.pack(fill="both", expand=True, padx=20, pady=14)

        if not hist:
            ctk.CTkLabel(scroll, text="You haven't rated any restaurants yet.\nGo to 'Rate a Restaurant' to get started!",
                         font=FONT_SUB, text_color=MUTED).pack(pady=60)
            return

        hist.sort(key=lambda x: x["rating"], reverse=True)

        # Summary bar
        avg = sum(r["rating"] for r in hist) / len(hist)
        fav_cuisines = {}
        for r in hist:
            fav_cuisines[r["cuisine"]] = fav_cuisines.get(r["cuisine"], 0) + 1
        top_cuisine = max(fav_cuisines, key=fav_cuisines.get)

        summary = ctk.CTkFrame(scroll, fg_color=CARD, corner_radius=10)
        summary.pack(fill="x", pady=(0, 14))
        for txt, val in [("Restaurants Rated", str(len(hist))),
                         ("Average Rating", f"{avg:.1f} ★"),
                         ("Favourite Cuisine", top_cuisine)]:
            box = ctk.CTkFrame(summary, fg_color=PANEL, corner_radius=8)
            box.pack(side="left", expand=True, fill="x", padx=10, pady=10)
            ctk.CTkLabel(box, text=val, font=FONT_HEAD, text_color=ACCENT).pack(pady=(8, 2))
            ctk.CTkLabel(box, text=txt, font=FONT_SMALL, text_color=TEXT_DIM).pack(pady=(0, 8))

        # List
        for r in hist:
            card = ctk.CTkFrame(scroll, fg_color=CARD, corner_radius=8)
            card.pack(fill="x", pady=4)

            stars = "★" * int(r["rating"]) + "☆" * (5 - int(r["rating"]))
            ctk.CTkLabel(card, text=stars, font=FONT_STAR, text_color=ACCENT,
                         width=90).pack(side="left", padx=12, pady=10)
            ctk.CTkLabel(card, text=r["name"], font=FONT_SUB, text_color=TEXT,
                         width=230, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(card, text=r["cuisine"], font=FONT_SMALL, text_color=TEXT_DIM,
                         width=140, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(card, text=r["city"], font=FONT_SMALL, text_color=MUTED,
                         width=110, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(card, text=f"₹{r['price']}", font=FONT_SMALL, text_color=MUTED,
                         width=80, anchor="w").pack(side="left", padx=4)

    # ──────────────────────────────────────────────────────
    #  TAB: EXPLORE SIMILAR
    # ──────────────────────────────────────────────────────
    def _build_similar_tab(self):
        hdr = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=0, height=80)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="🔍  Find Similar Restaurants",
                     font=FONT_HEAD, text_color=TEXT).pack(side="left", padx=24, pady=20)

        # Pick from rated restaurants
        hist   = self.cf.get_history(self.username.get())
        loved  = [r for r in hist if r["rating"] >= 4]

        body_f = ctk.CTkFrame(self.content, fg_color=BG)
        body_f.pack(fill="both", expand=True, padx=20, pady=14)

        if not loved:
            ctk.CTkLabel(body_f, text="Rate some restaurants (4★ or higher) first\nto find similar ones!",
                         font=FONT_SUB, text_color=MUTED).pack(pady=60)
            return

        ctk.CTkLabel(body_f, text="Pick a restaurant you loved:",
                     font=FONT_SUB, text_color=TEXT_DIM).pack(anchor="w", pady=(0, 8))

        options  = [r["name"] for r in loved[:15]]
        self.sim_pick = ctk.CTkComboBox(
            body_f, values=options, width=340, height=38,
            font=FONT_BODY, fg_color=CARD, border_color=BORDER,
            button_color=ACCENT, dropdown_fg_color=PANEL
        )
        self.sim_pick.pack(anchor="w")

        ctk.CTkButton(body_f, text="Find Similar →", width=180, height=38,
                      font=FONT_SUB, fg_color=ACCENT, hover_color=ACCENT2,
                      text_color="#000", corner_radius=8,
                      command=lambda: self._show_similar(loved)).pack(anchor="w", pady=12)

        self.sim_results = ctk.CTkScrollableFrame(body_f, fg_color=BG, corner_radius=0)
        self.sim_results.pack(fill="both", expand=True)

    def _show_similar(self, loved: list):
        for w in self.sim_results.winfo_children():
            w.destroy()

        picked_name = self.sim_pick.get()
        picked      = next((r for r in loved if r["name"] == picked_name), None)
        if not picked:
            return

        similar = self.cf.get_similar_restaurants(picked["id"], top_n=6)
        if not similar:
            ctk.CTkLabel(self.sim_results, text="No similar restaurants found.",
                         font=FONT_BODY, text_color=MUTED).pack(pady=20)
            return

        ctk.CTkLabel(self.sim_results,
                     text=f"Restaurants similar to  '{picked_name}':",
                     font=FONT_SUB, text_color=TEXT_DIM).pack(anchor="w", pady=(8, 6))

        for s in similar:
            card = ctk.CTkFrame(self.sim_results, fg_color=CARD, corner_radius=8)
            card.pack(fill="x", pady=4)

            sim_pct = int(s["similarity"] * 100)
            bar_color = GREEN if sim_pct >= 70 else ACCENT if sim_pct >= 40 else MUTED

            ctk.CTkLabel(card, text=s["name"], font=FONT_SUB, text_color=TEXT,
                         width=240, anchor="w").pack(side="left", padx=14, pady=10)
            ctk.CTkLabel(card, text=s["cuisine"], font=FONT_SMALL, text_color=TEXT_DIM,
                         width=140, anchor="w").pack(side="left", padx=4)

            # Similarity bar
            bar_frame = ctk.CTkFrame(card, fg_color="transparent")
            bar_frame.pack(side="right", padx=14, pady=10)
            ctk.CTkLabel(bar_frame, text=f"{sim_pct}% match",
                         font=FONT_SMALL, text_color=bar_color).pack()
            prog = ctk.CTkProgressBar(bar_frame, width=120, height=6,
                                       progress_color=bar_color, fg_color=BORDER)
            prog.set(s["similarity"])
            prog.pack(pady=2)

    # ──────────────────────────────────────────────────────
    #  TAB: BROWSE ALL
    # ──────────────────────────────────────────────────────
    def _build_browse_tab(self):
        hdr = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=0, height=80)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="📊  All Restaurants  (50)",
                     font=FONT_HEAD, text_color=TEXT).pack(side="left", padx=24, pady=20)

        # Filters
        ctrl = ctk.CTkFrame(self.content, fg_color=CARD, corner_radius=8)
        ctrl.pack(fill="x", padx=20, pady=(14, 0))

        ctk.CTkLabel(ctrl, text="Cuisine:", font=FONT_BODY, text_color=TEXT_DIM).pack(side="left", padx=(16, 4), pady=10)
        self.browse_cuisine = ctk.CTkEntry(ctrl, width=130, height=32, font=FONT_BODY,
                                            placeholder_text="Any", fg_color=PANEL, border_color=BORDER)
        self.browse_cuisine.pack(side="left", pady=10)

        ctk.CTkLabel(ctrl, text="City:", font=FONT_BODY, text_color=TEXT_DIM).pack(side="left", padx=(16, 4))
        self.browse_city = ctk.CTkEntry(ctrl, width=110, height=32, font=FONT_BODY,
                                         placeholder_text="Any", fg_color=PANEL, border_color=BORDER)
        self.browse_city.pack(side="left", pady=10)

        ctk.CTkLabel(ctrl, text="Max ₹:", font=FONT_BODY, text_color=TEXT_DIM).pack(side="left", padx=(16, 4))
        self.browse_price = ctk.CTkEntry(ctrl, width=80, height=32, font=FONT_BODY,
                                          placeholder_text="Any", fg_color=PANEL, border_color=BORDER)
        self.browse_price.pack(side="left", pady=10)

        ctk.CTkButton(ctrl, text="Search", width=90, height=32,
                      font=FONT_SMALL, fg_color=BLUE, hover_color="#2980B9",
                      text_color=TEXT, corner_radius=6,
                      command=self._refresh_browse).pack(side="left", padx=12, pady=10)

        # Sort
        ctk.CTkLabel(ctrl, text="Sort:", font=FONT_BODY, text_color=TEXT_DIM).pack(side="right", padx=(4, 4))
        self.browse_sort = ctk.CTkSegmentedButton(
            ctrl, values=["Rating", "Price ↑", "Price ↓"],
            font=FONT_SMALL, fg_color=PANEL,
            selected_color=ACCENT, selected_hover_color=ACCENT2,
            unselected_color=PANEL, text_color=TEXT
        )
        self.browse_sort.set("Rating")
        self.browse_sort.pack(side="right", padx=16, pady=10)

        # Table header
        thead = ctk.CTkFrame(self.content, fg_color=PANEL, corner_radius=0, height=30)
        thead.pack(fill="x", padx=20, pady=(10, 0))
        for col, w in [("Restaurant", 240), ("Cuisine", 140), ("City", 110), ("₹/person", 90), ("Community ★", 110), ("Tags", 0)]:
            ctk.CTkLabel(thead, text=col, width=w, font=FONT_SMALL,
                         text_color=MUTED, anchor="w").pack(side="left", padx=4, pady=4)

        self.browse_scroll = ctk.CTkScrollableFrame(self.content, fg_color=BG, corner_radius=0)
        self.browse_scroll.pack(fill="both", expand=True, padx=20, pady=4)

        self._refresh_browse()

    def _refresh_browse(self):
        for w in self.browse_scroll.winfo_children():
            w.destroy()

        cuisine   = self.browse_cuisine.get().strip() or None
        city      = self.browse_city.get().strip()    or None
        price_raw = self.browse_price.get().strip()
        price_max = int(price_raw) if price_raw.isdigit() else None
        sort      = self.browse_sort.get()

        rests = self.cf.get_all_restaurants(cuisine=cuisine, city=city, price_max=price_max)

        if sort == "Rating":
            rests.sort(key=lambda x: x.get("community_rating") or 0, reverse=True)
        elif sort == "Price ↑":
            rests.sort(key=lambda x: x["price"])
        else:
            rests.sort(key=lambda x: x["price"], reverse=True)

        rated_ids = {r["id"] for r in self.cf.get_history(self.username.get())}

        if not rests:
            ctk.CTkLabel(self.browse_scroll, text="No restaurants found.",
                         font=FONT_BODY, text_color=MUTED).pack(pady=30)
            return

        for r in rests:
            already = r["id"] in rated_ids
            row = ctk.CTkFrame(self.browse_scroll,
                               fg_color=CARD if not already else "#1C2A1C",
                               corner_radius=6)
            row.pack(fill="x", pady=3)

            ctk.CTkLabel(row, text=r["name"],    width=240, font=FONT_BODY, text_color=TEXT,    anchor="w").pack(side="left", padx=(12,4), pady=8)
            ctk.CTkLabel(row, text=r["cuisine"], width=140, font=FONT_SMALL, text_color=TEXT_DIM, anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=r["city"],    width=110, font=FONT_SMALL, text_color=MUTED,    anchor="w").pack(side="left", padx=4)
            ctk.CTkLabel(row, text=f"₹{r['price']}", width=90, font=FONT_SMALL, text_color=MUTED, anchor="w").pack(side="left", padx=4)

            cr = r.get("community_rating")
            ctk.CTkLabel(row, text=f"⭐ {cr}" if cr else "—", width=110,
                         font=FONT_SMALL, text_color=ACCENT, anchor="w").pack(side="left", padx=4)

            tags = "  ".join("#" + t for t in r["tags"][:3])
            ctk.CTkLabel(row, text=tags, font=FONT_SMALL, text_color=MUTED, anchor="w").pack(side="left", padx=4)

            if already:
                ctk.CTkLabel(row, text="✓ Rated", font=FONT_SMALL,
                             text_color=GREEN).pack(side="right", padx=14)

    # ──────────────────────────────────────────────────────
    #  LOGOUT
    # ──────────────────────────────────────────────────────
    def _logout(self):
        for w in self.winfo_children():
            w.destroy()
        self.username.set("")
        self.logged_in = False
        self._build_login()


# ══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = RestaurantApp()
    app.mainloop()

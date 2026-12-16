import calendar
from datetime import datetime

import customtkinter as ctk

from ui.dashboard.pages.custom_dialog import CustomDialog
from services.search_service import search_locations, search_available_buses, get_popular_routes, get_system_stats


class HomePage(ctk.CTkFrame):

    # ── Colour palette ────────────────────────────────────────────────
    BG            = "#020B2D"
    CARD_BG       = "#0A1628"
    # Common shared tokens used elsewhere in the app
    SECONDARY_BG  = "#0D1F3C"
    PLACEHOLDER   = "#4A6A8A"
    CARD_BORDER   = "#1A3A6B"
    ACCENT        = "#1A6FDB"
    ACCENT_HOVER  = "#1558B0"
    GREEN         = "#1DB954"
    PURPLE        = "#7B2FBE"
    ORANGE        = "#E8820C"
    TEXT_WHITE    = "#FFFFFF"
    TEXT_MUTED    = "#8899AA"
    TEXT_LABEL    = "#AABBCC"
    ENTRY_BG      = "#0D1F3C"
    ENTRY_BORDER  = "#1A3A6B"
    STAT_BLUE_BG  = "#0D1F3C"
    STAT_GRN_BG   = "#0A2010"
    STAT_PUR_BG   = "#1A0A2E"
    STAT_ORG_BG   = "#2A1500"

    def __init__(self, parent, navigate_callback, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self._navigate = navigate_callback
        self._autocomplete_frames = {}
        self.date_entry = None
        self._calendar_popup = None
        self._calendar_selected_date = None
        self._calendar_day_buttons = {}
        self._calendar_year = datetime.now().year
        self._calendar_month = datetime.now().month
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    # ──────────────────────────────────────────────────────────────────
    def _build_ui(self):
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=self.BG,
            scrollbar_button_color=self.CARD_BORDER,
            scrollbar_button_hover_color=self.ACCENT
        )
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        self._build_hero(scroll)
        self._build_search_bar(scroll)
        self._build_middle_section(scroll)
        self._build_stats(scroll)

    # ── Hero ──────────────────────────────────────────────────────────
    def _build_hero(self, parent):
        hero = ctk.CTkFrame(parent, fg_color="transparent")
        hero.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 0))

        ctk.CTkLabel(
            hero,
            text="Find Your Next  Journey",
            font=ctk.CTkFont("Segoe UI", 32, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(anchor="w")

        # Blue underline accent
        accent_line = ctk.CTkFrame(hero, fg_color=self.ACCENT, height=3, width=80)
        accent_line.pack(anchor="w", pady=(4, 0))

        sub_row = ctk.CTkFrame(hero, fg_color="transparent")
        sub_row.pack(anchor="w", pady=(8, 0))

        ctk.CTkLabel(
            sub_row,
            text="🚌",
            font=ctk.CTkFont("Segoe UI", 18),
            text_color=self.ACCENT
        ).pack(side="left", padx=(0, 8))

        ctk.CTkLabel(
            sub_row,
            text="Search buses, compare routes and book your tickets easily.",
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=self.TEXT_MUTED
        ).pack(side="left")

    # ── Search Bar ────────────────────────────────────────────────────
    def _build_search_bar(self, parent):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=self.CARD_BORDER
        )
        card.grid(row=1, column=0, sticky="ew", padx=28, pady=(20, 0))
        card.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self._build_location_field(
            card, 0, "📍", "From", "Enter departure city",
            self._on_location_typing, "from"
        )
        self._build_location_field(
            card, 1, "📍", "To", "Enter destination city",
            self._on_location_typing, "to"
        )
        self._build_date_field(card, 2, "📅", "Travel Date")

        ctk.CTkButton(
            card,
            text="🔍  Search Buses",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            height=44,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            command=self._on_search
        ).grid(row=0, column=3, padx=16, pady=16, sticky="ew")

    def _build_location_field(self, parent, column, icon, label, placeholder, callback, key):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=column, padx=16, pady=16, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frame,
            text=f"{icon}  {label}",
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            text_color=self.TEXT_LABEL
        ).pack(anchor="w", pady=(0, 4))

        entry = ctk.CTkEntry(
            frame,
            placeholder_text=placeholder,
            placeholder_text_color=self.PLACEHOLDER,
            fg_color=self.ENTRY_BG,
            border_color=self.ENTRY_BORDER,
            text_color=self.TEXT_WHITE,
            font=ctk.CTkFont("Segoe UI", 12),
            height=40,
            corner_radius=8
        )
        entry.pack(fill="x")
        entry.bind("<KeyRelease>", lambda event: callback(key))
        entry.bind("<FocusOut>", lambda event: self.after(200, lambda: self._hide_autocomplete(key)))

        suggestions = ctk.CTkFrame(
            self,
            fg_color=self.CARD_BG,
            corner_radius=8,
            border_width=1,
            border_color=self.ENTRY_BORDER
        )

        self._autocomplete_frames[key] = {
            "suggestions": suggestions,
            "entry": entry
        }

    def _build_date_field(self, parent, column, icon, label):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=column, padx=16, pady=16, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frame,
            text=f"{icon}  {label}",
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            text_color=self.TEXT_LABEL
        ).pack(anchor="w", pady=(0, 4))

        date_frame = ctk.CTkFrame(frame, fg_color=self.ENTRY_BG, corner_radius=8, border_width=1, border_color=self.ENTRY_BORDER)
        date_frame.pack(fill="x")
        date_frame.grid_columnconfigure(0, weight=1)

        entry = ctk.CTkEntry(
            date_frame,
            placeholder_text="Select travel date",
            placeholder_text_color=self.PLACEHOLDER,
            fg_color=self.ENTRY_BG,
            border_width=0,
            text_color=self.TEXT_WHITE,
            font=ctk.CTkFont("Segoe UI", 12),
            height=40,
            corner_radius=8
        )
        entry.grid(row=0, column=0, sticky="ew", padx=(4, 0))
        entry.bind("<Button-1>", lambda event: self._open_date_picker())
        entry.bind("<Key>", lambda event: "break")
        self.date_entry = entry

        ctk.CTkButton(
            date_frame,
            text="📅",
            width=40,
            height=40,
            fg_color=self.ENTRY_BG,
            hover_color=self.SECONDARY_BG,
            text_color=self.TEXT_MUTED,
            font=ctk.CTkFont("Segoe UI", 16),
            corner_radius=8,
            command=self._open_date_picker
        ).grid(row=0, column=1, padx=(0, 4))

    def _on_location_typing(self, key):
        query = self._autocomplete_frames[key]["entry"].get()
        if not query or len(query.strip()) < 1:
            self._hide_autocomplete(key)
            return

        suggestions = search_locations(query.strip())
        self._render_autocomplete_suggestions(key, suggestions)

    def _render_autocomplete_suggestions(self, key, suggestions):
        frame_data = self._autocomplete_frames.get(key)
        if frame_data is None:
            return
            
        frame = frame_data["suggestions"]
        entry = frame_data["entry"]

        for widget in frame.winfo_children():
            widget.destroy()

        if not suggestions:
            frame.place_forget()
            return

        for suggestion in suggestions:
            button = ctk.CTkButton(
                frame,
                text=suggestion,
                font=ctk.CTkFont("Segoe UI", 11),
                fg_color=self.ENTRY_BG,
                hover_color=self.ACCENT,
                text_color=self.TEXT_WHITE,
                corner_radius=8,
                height=34,
                anchor="w",
                command=lambda value=suggestion, k=key: self._select_autocomplete(k, value)
            )
            button.pack(fill="x", pady=2, padx=2)

        frame.place(in_=entry, relx=0, rely=1.0, y=4, relwidth=1.0)
        frame.tkraise()

    def _select_autocomplete(self, key, value):
        entry = self._autocomplete_frames[key]["entry"]
        entry.delete(0, "end")
        entry.insert(0, value)
        self._hide_autocomplete(key)

    def _hide_autocomplete(self, key):
        frame_data = self._autocomplete_frames.get(key)
        if frame_data is not None:
            frame_data["suggestions"].place_forget()

    def _open_date_picker(self):
        if self._calendar_popup and self._calendar_popup.winfo_exists():
            return

        self._calendar_popup = ctk.CTkToplevel(self)
        self._calendar_popup.title("Select Travel Date")
        self._calendar_popup.geometry("320x380")
        
        self._calendar_popup.update_idletasks()
        app = self.winfo_toplevel()
        x = app.winfo_rootx() + (app.winfo_width() // 2) - 160
        y = app.winfo_rooty() + (app.winfo_height() // 2) - 190
        self._calendar_popup.geometry(f"+{int(x)}+{int(y)}")
        
        self._calendar_popup.transient(app)
        self._calendar_popup.grab_set()
        self._calendar_popup.focus_force()

        header = ctk.CTkFrame(self._calendar_popup, fg_color=self.CARD_BG)
        header.pack(fill="x", padx=16, pady=(16, 8))
        header.grid_columnconfigure(0, weight=1)

        self._calendar_title = ctk.CTkLabel(
            header,
            text="",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_WHITE
        )
        self._calendar_title.grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            header,
            text="←",
            width=36,
            fg_color=self.CARD_BG,
            hover_color=self.ACCENT,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            command=self._calendar_prev_month
        ).grid(row=0, column=1, padx=(8, 0))

        ctk.CTkButton(
            header,
            text="→",
            width=36,
            fg_color=self.CARD_BG,
            hover_color=self.ACCENT,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            command=self._calendar_next_month
        ).grid(row=0, column=2, padx=(8, 0))

        self._calendar_days = ctk.CTkFrame(self._calendar_popup, fg_color=self.CARD_BG)
        self._calendar_days.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        # reset selection state
        self._calendar_selected_date = None
        self._calendar_day_buttons = {}

        self._render_calendar()

        # Footer with actions
        footer = ctk.CTkFrame(self._calendar_popup, fg_color=self.CARD_BG)
        footer.pack(fill="x", padx=16, pady=(8, 16))
        footer.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(
            footer,
            text="OK",
            width=100,
            height=36,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            command=self._confirm_calendar_date
        ).pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            footer,
            text="Cancel",
            width=100,
            height=36,
            fg_color=self.CARD_BG,
            hover_color=self.SECONDARY_BG,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            command=self._cancel_calendar_date
        ).pack(side="right")

    def _calendar_prev_month(self):
        self._calendar_month -= 1
        if self._calendar_month < 1:
            self._calendar_month = 12
            self._calendar_year -= 1
        self._render_calendar()

    def _calendar_next_month(self):
        self._calendar_month += 1
        if self._calendar_month > 12:
            self._calendar_month = 1
            self._calendar_year += 1
        self._render_calendar()

    def _render_calendar(self):
        for widget in self._calendar_days.winfo_children():
            widget.destroy()

        self._calendar_title.configure(
            text=f"{calendar.month_name[self._calendar_month]} {self._calendar_year}"
        )

        # Header row with day names
        for idx, day_name in enumerate(calendar.day_abbr):
            ctk.CTkLabel(
                self._calendar_days,
                text=day_name,
                font=ctk.CTkFont("Segoe UI", 10, "bold"),
                text_color=self.TEXT_LABEL,
                width=40
            ).grid(row=0, column=idx, padx=2, pady=(0, 8))

        weeks = calendar.Calendar().monthdatescalendar(self._calendar_year, self._calendar_month)

        # Create day buttons in a 7-column grid so layout is consistent
        self._calendar_day_buttons = {}
        for w_idx, week in enumerate(weeks, start=1):
            for d_idx, day in enumerate(week):
                enabled = (day.month == self._calendar_month)
                fg = self.ENTRY_BG if enabled else self.CARD_BG
                fg_text = self.TEXT_WHITE if enabled else self.TEXT_MUTED
                btn = ctk.CTkButton(
                    self._calendar_days,
                    text=str(day.day),
                    width=40,
                    height=36,
                    fg_color=fg,
                    hover_color=self.ACCENT,
                    text_color=fg_text,
                    corner_radius=8,
                    command=(lambda selected=day, enabled=enabled: self._select_calendar_date(selected) if enabled else None)
                )
                btn.grid(row=w_idx, column=d_idx, padx=2, pady=2)

                if enabled:
                    self._calendar_day_buttons[day] = btn

    def _select_calendar_date(self, date_value):
        # mark selection, highlight button
        prev = self._calendar_selected_date
        self._calendar_selected_date = date_value

        # update button styles
        for d, btn in self._calendar_day_buttons.items():
            if d == date_value:
                btn.configure(fg_color=self.ACCENT, text_color=self.TEXT_WHITE)
            else:
                btn.configure(fg_color=self.ENTRY_BG, text_color=self.TEXT_WHITE)

    def _confirm_calendar_date(self):
        if not self._calendar_selected_date:
            CustomDialog.show_warning("No Date Selected", "Please select a date before confirming.", parent=self._calendar_popup)
            return

        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, self._calendar_selected_date.strftime("%Y-%m-%d"))
        if self._calendar_popup and self._calendar_popup.winfo_exists():
            self._calendar_popup.destroy()

    def _cancel_calendar_date(self):
        if self._calendar_popup and self._calendar_popup.winfo_exists():
            self._calendar_popup.destroy()

    def _on_search(self):
        source = self._autocomplete_frames["from"]["entry"].get().strip()
        destination = self._autocomplete_frames["to"]["entry"].get().strip()
        travel_date = self.date_entry.get().strip()

        if not source:
            CustomDialog.show_error("Validation Error", "Please select a departure city.", parent=self.winfo_toplevel())
            return
        if not destination:
            CustomDialog.show_error("Validation Error", "Please select a destination city.", parent=self.winfo_toplevel())
            return
        if source.lower() == destination.lower():
            CustomDialog.show_error("Validation Error", "Source and destination cannot be the same.", parent=self.winfo_toplevel())
            return
        if not travel_date:
            CustomDialog.show_error("Validation Error", "Please select a travel date.", parent=self.winfo_toplevel())
            return

        self.winfo_toplevel().show_loading("Searching...", "Finding available buses...")
        self.after(100, lambda: self._execute_search(source, destination, travel_date))
        
    def _execute_search(self, source, destination, travel_date):
        buses = search_available_buses(source, destination, travel_date)
        def on_complete():
            if not buses:
                CustomDialog.show_info("No Buses Found", "No available buses were found for the selected route and date.", parent=self.winfo_toplevel())
                return
            if self._navigate:
                self._navigate("available_buses", {
                    "results": buses, "source": source, "destination": destination, "travel_date": travel_date
                })
        self.winfo_toplevel().complete_loading(on_complete)

    # ── Middle Section: Quick Actions + Popular Routes ─────────────────
    def _build_middle_section(self, parent):
        row_frame = ctk.CTkFrame(parent, fg_color="transparent")
        row_frame.grid(row=2, column=0, sticky="ew", padx=28, pady=(20, 0))
        row_frame.grid_columnconfigure(0, weight=3)
        row_frame.grid_columnconfigure(1, weight=2)

        self._build_quick_actions(row_frame)
        self._build_popular_routes(row_frame)

    def _build_quick_actions(self, parent):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=self.CARD_BORDER
        )
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        card.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=4, sticky="w", padx=18, pady=(16, 8))

        ctk.CTkLabel(
            header,
            text="⚡",
            font=ctk.CTkFont("Segoe UI", 15),
            text_color="#F5C518"
        ).pack(side="left", padx=(0, 6))

        ctk.CTkLabel(
            header,
            text="Quick Actions",
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(side="left")

        # Action buttons
        actions = [
            ("wallet",        "👛", "My\nWallet",       "Manage balance",         self.ACCENT,   "#0D1F3C"),
            ("bookings",      "🎫", "My\nBookings",     "View your tickets",      self.PURPLE,   "#1A0A2E"),
            ("profile",       "👤", "Profile",          "Manage profile",         self.GREEN,    "#0A2010"),
            ("notifications", "🔔", "Notifications",    "Latest updates",         self.ORANGE,   "#2A1500"),
        ]

        def _bind_click(w, tgt):
            w.bind("<Button-1>", lambda e, t=tgt: self._navigate(t) if self._navigate else None)
            try: w.configure(cursor="hand2") 
            except Exception: pass
            for c in w.winfo_children():
                _bind_click(c, tgt)

        for col, (target, icon, title, subtitle, icon_color, icon_bg) in enumerate(actions):
            btn_frame = ctk.CTkFrame(
                card,
                fg_color=self.ENTRY_BG,
                corner_radius=10,
                border_width=1,
                border_color=self.CARD_BORDER
            )
            btn_frame.grid(row=1, column=col, padx=8, pady=(0, 16), sticky="ew")

            icon_circle = ctk.CTkFrame(
                btn_frame, fg_color=icon_bg, corner_radius=24, width=48, height=48
            )
            icon_circle.pack(pady=(14, 6))
            icon_circle.pack_propagate(False)
            ctk.CTkLabel(
                icon_circle,
                text=icon,
                font=ctk.CTkFont("Segoe UI", 20),
                text_color=icon_color
            ).place(relx=0.5, rely=0.5, anchor="center")

            ctk.CTkLabel(
                btn_frame,
                text=title,
                font=ctk.CTkFont("Segoe UI", 12, "bold"),
                text_color=self.TEXT_WHITE,
                justify="center"
            ).pack()

            ctk.CTkLabel(
                btn_frame,
                text=subtitle,
                font=ctk.CTkFont("Segoe UI", 10),
                text_color=self.TEXT_MUTED,
                justify="center"
            ).pack(pady=(2, 14))

            _bind_click(btn_frame, target)

        # Safety banner
        banner = ctk.CTkFrame(
            card,
            fg_color=self.ENTRY_BG,
            corner_radius=10,
            border_width=1,
            border_color=self.CARD_BORDER
        )
        banner.grid(row=2, column=0, columnspan=4, sticky="ew", padx=8, pady=(0, 16))
        banner.grid_columnconfigure(1, weight=1)

        shield_bg = ctk.CTkFrame(banner, fg_color="#0D1F3C", corner_radius=24, width=48, height=48)
        shield_bg.grid(row=0, column=0, padx=14, pady=14)
        shield_bg.grid_propagate(False)
        ctk.CTkLabel(
            shield_bg, text="🛡️",
            font=ctk.CTkFont("Segoe UI", 22),
            text_color=self.ACCENT
        ).place(relx=0.5, rely=0.5, anchor="center")

        text_frame = ctk.CTkFrame(banner, fg_color="transparent")
        text_frame.grid(row=0, column=1, sticky="w")

        ctk.CTkLabel(
            text_frame,
            text="Safe Journey, Better Experience",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(anchor="w")

        ctk.CTkLabel(
            text_frame,
            text="We ensure your safety and comfort with our trusted bus partners.",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_MUTED
        ).pack(anchor="w")

    def _build_popular_routes(self, parent):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=self.CARD_BORDER
        )
        card.grid(row=0, column=1, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 4))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="🛣  Popular Routes",
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            text_color=self.TEXT_WHITE
        ).grid(row=0, column=0, sticky="w")

        db_routes = get_popular_routes(5)
        colors = [self.ACCENT, self.GREEN, self.PURPLE, self.ORANGE, "#F5C518"]

        for i, route_data in enumerate(db_routes, start=1):
            icon = "🚌"
            color = colors[(i - 1) % len(colors)]
            frm = route_data["source"]
            to = route_data["destination"]
            info = f"{route_data['schedule_count']} Buses Available • {route_data['estimated_time']}"
            price = f"From Rs. {float(route_data['starting_fare']):,.0f}"

            row_frame = ctk.CTkFrame(
                card,
                fg_color=self.ENTRY_BG,
                corner_radius=8,
                border_width=1,
                border_color=self.CARD_BORDER
            )
            row_frame.grid(row=i, column=0, sticky="ew", padx=14, pady=4)
            row_frame.grid_columnconfigure(1, weight=1)

            icon_bg = ctk.CTkFrame(row_frame, fg_color=self.BG, corner_radius=8, width=36, height=36)
            icon_bg.grid(row=0, column=0, padx=10, pady=10)
            icon_bg.grid_propagate(False)
            ctk.CTkLabel(
                icon_bg, text=icon,
                font=ctk.CTkFont("Segoe UI", 16),
                text_color=color
            ).place(relx=0.5, rely=0.5, anchor="center")

            info_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            info_frame.grid(row=0, column=1, sticky="w", pady=8)

            ctk.CTkLabel(
                info_frame,
                text=f"{frm}  →  {to}",
                font=ctk.CTkFont("Segoe UI", 12, "bold"),
                text_color=self.TEXT_WHITE
            ).pack(anchor="w")

            ctk.CTkLabel(
                info_frame,
                text=info,
                font=ctk.CTkFont("Segoe UI", 10),
                text_color=self.TEXT_MUTED
            ).pack(anchor="w")

            ctk.CTkLabel(
                row_frame,
                text=price,
                font=ctk.CTkFont("Segoe UI", 12, "bold"),
                text_color=self.ACCENT
            ).grid(row=0, column=2, padx=14)

        card.grid_rowconfigure(5, weight=1)

    # ── Stats Row ─────────────────────────────────────────────────────
    def _build_stats(self, parent):
        stats_frame = ctk.CTkFrame(parent, fg_color="transparent")
        stats_frame.grid(row=3, column=0, sticky="ew", padx=28, pady=(20, 28))
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        stats_data = get_system_stats()

        stats = [
            ("🚌", self.STAT_BLUE_BG,  self.ACCENT,  str(stats_data.get('total_buses', 0)),    "Total Buses"),
            ("🗺",  self.STAT_GRN_BG,   self.GREEN,   str(stats_data.get('total_routes', 0)),   "Total Routes"),
            ("🎫", self.STAT_PUR_BG,   self.PURPLE,  str(stats_data.get('total_bookings', 0)), "Total Bookings"),
            ("👥", self.STAT_ORG_BG,   self.ORANGE,  str(stats_data.get('total_users', 0)),    "Registered Users"),
        ]

        for col, (icon, bg, color, number, label) in enumerate(stats):
            card = ctk.CTkFrame(
                stats_frame,
                fg_color=self.CARD_BG,
                corner_radius=12,
                border_width=1,
                border_color=self.CARD_BORDER
            )
            card.grid(row=0, column=col, sticky="ew", padx=6)
            card.grid_columnconfigure(1, weight=1)

            icon_bg = ctk.CTkFrame(card, fg_color=bg, corner_radius=24, width=52, height=52)
            icon_bg.grid(row=0, column=0, padx=16, pady=20)
            icon_bg.grid_propagate(False)
            ctk.CTkLabel(
                icon_bg, text=icon,
                font=ctk.CTkFont("Segoe UI", 22),
                text_color=color
            ).place(relx=0.5, rely=0.5, anchor="center")

            text_frame = ctk.CTkFrame(card, fg_color="transparent")
            text_frame.grid(row=0, column=1, sticky="w")

            ctk.CTkLabel(
                text_frame,
                text=number,
                font=ctk.CTkFont("Segoe UI", 22, "bold"),
                text_color=self.TEXT_WHITE
            ).pack(anchor="w")

            ctk.CTkLabel(
                text_frame,
                text=label,
                font=ctk.CTkFont("Segoe UI", 11),
                text_color=self.TEXT_MUTED
            ).pack(anchor="w")
import customtkinter as ctk
from services.booking_service import get_user_bookings


class BookingsPage(ctk.CTkFrame):

    # ── Colour palette ────────────────────────────────────────────────
    BG           = "#020B2D"
    CARD_BG      = "#0A1628"
    CARD_BORDER  = "#1A3A6B"
    ACCENT       = "#1A6FDB"
    ACCENT_HOVER = "#1558B0"
    GREEN        = "#1DB954"
    GREEN_BG     = "#0A2010"
    RED          = "#E05555"
    RED_BG       = "#1A0A0A"
    YELLOW       = "#FFB81C"
    YELLOW_BG    = "#2A2010"
    TEXT_WHITE   = "#FFFFFF"
    TEXT_MUTED   = "#8899AA"
    TEXT_LABEL   = "#AABBCC"
    ENTRY_BG     = "#0D1F3C"
    ENTRY_BORDER = "#1A3A6B"

    def __init__(self, parent, navigate_callback=None, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self._navigate = navigate_callback
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._active_tab = "all"
        self._bookings = []  # Will hold DB bookings
        self._build_ui()
        self._load_bookings()

    def set_context(self, context):
        """Reload bookings and set tab state when page is opened."""
        target_tab = (context or {}).get("tab", "all")
        self._switch_tab(target_tab)
        self._load_bookings()

    def _load_bookings(self):
        """Fetch bookings from database."""
        try:
            self._bookings = get_user_bookings()
        except Exception as e:
            print(f"Error loading bookings: {e}")
            self._bookings = []
        self._refresh_content()

    # ──────────────────────────────────────────────────────────────────
    def _build_ui(self):
        self._scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=self.BG,
            scrollbar_button_color=self.CARD_BORDER,
            scrollbar_button_hover_color=self.ACCENT
        )
        self._scroll.grid(row=0, column=0, sticky="nsew")
        self._scroll.grid_columnconfigure(0, weight=1)

        self._build_header(self._scroll)
        self._build_tabs(self._scroll)
        self._build_content(self._scroll)

    # ── Page Header ───────────────────────────────────────────────────
    def _build_header(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 0))
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frame,
            text="My Bookings",
            font=ctk.CTkFont("Segoe UI", 28, "bold"),
            text_color=self.TEXT_WHITE
        ).grid(row=0, column=0, sticky="w")


    # ── Tabs ──────────────────────────────────────────────────────────
    def _build_tabs(self, parent):
        tab_frame = ctk.CTkFrame(parent, fg_color="transparent")
        tab_frame.grid(row=1, column=0, sticky="ew", padx=28, pady=(16, 0))

        self._tab_btns = {}
        tabs = [("all", "All Bookings"), ("pending", "Pending"), ("confirmed", "Confirmed"), ("cancelled", "Cancelled")]

        for key, label in tabs:
            btn = ctk.CTkButton(
                tab_frame,
                text=label,
                font=ctk.CTkFont("Segoe UI", 13),
                height=36,
                fg_color="transparent",
                hover_color=self.ENTRY_BG,
                text_color=self.TEXT_MUTED,
                corner_radius=6,
                width=140,
                command=lambda k=key: self._switch_tab(k)
            )
            btn.pack(side="left", padx=(0, 4))
            self._tab_btns[key] = btn

        # Floating underline indicator
        self._tab_underline = ctk.CTkFrame(tab_frame, fg_color=self.ACCENT, height=2, corner_radius=0)

        # Highlight the default active tab without calling _refresh_content
        self._active_tab = "all"
        for k, btn in self._tab_btns.items():
            if k == "all":
                btn.configure(text_color=self.ACCENT, fg_color=self.ENTRY_BG)
                self._tab_underline.place(in_=btn, relx=0, rely=1.0, y=-2, relwidth=1.0)
                self._tab_underline.tkraise()
            else:
                btn.configure(text_color=self.TEXT_MUTED, fg_color="transparent")

    def _switch_tab(self, key):
        self._active_tab = key
        for k, btn in self._tab_btns.items():
            if k == key:
                btn.configure(text_color=self.ACCENT, fg_color=self.ENTRY_BG)
                self._tab_underline.place(in_=btn, relx=0, rely=1.0, y=-2, relwidth=1.0)
                self._tab_underline.tkraise()
            else:
                btn.configure(text_color=self.TEXT_MUTED, fg_color="transparent")
        self._refresh_content()

    # ── Content Area ──────────────────────────────────────────────────
    def _build_content(self, parent):
        self._content_frame = ctk.CTkFrame(parent, fg_color="transparent")
        self._content_frame.grid(row=3, column=0, sticky="ew", padx=28, pady=(16, 28))
        self._content_frame.grid_columnconfigure(0, weight=1)
        self._refresh_content()

    def _refresh_content(self):
        for w in self._content_frame.winfo_children():
            w.destroy()

        tab = self._active_tab
        row = 0

        # Group bookings by status
        pending = [b for b in self._bookings if b.get('bookingstatus', '').upper() == 'PENDING']
        confirmed = [b for b in self._bookings if b.get('bookingstatus', '').upper() in ('CONFIRMED', 'MODIFIED', 'COMPLETED')]
        cancelled = [b for b in self._bookings if b.get('bookingstatus', '').upper() == 'CANCELLED']
        expired = [b for b in self._bookings if b.get('bookingstatus', '').upper() == 'EXPIRED']

        # ── Empty state (All tab, no bookings) ────────────────────────
        if tab == "all" and not self._bookings:
            self._build_empty_state(self._content_frame, row)
            return

        # ── Pending ──────────────────────────────────────────────────
        if tab in ("all", "pending"):
            if pending:
                ctk.CTkLabel(
                    self._content_frame,
                    text="Pending Bookings",
                    font=ctk.CTkFont("Segoe UI", 15, "bold"),
                    text_color=self.TEXT_WHITE
                ).grid(row=row, column=0, sticky="w", pady=(0, 10))
                row += 1

                for booking in pending:
                    self._build_booking_card(self._content_frame, booking, row)
                    row += 1

            elif tab == "pending":
                self._build_empty_state(self._content_frame, row)
                return

        # ── Confirmed ────────────────────────────────────────────────
        if tab in ("all", "confirmed"):
            if confirmed:
                ctk.CTkLabel(
                    self._content_frame,
                    text="Confirmed, Modified & Completed Bookings",
                    font=ctk.CTkFont("Segoe UI", 15, "bold"),
                    text_color=self.TEXT_WHITE
                ).grid(row=row, column=0, sticky="w", pady=(16 if row > 0 else 0, 10))
                row += 1

                for booking in confirmed:
                    self._build_booking_card(self._content_frame, booking, row)
                    row += 1

            elif tab == "confirmed":
                self._build_empty_state(self._content_frame, row)
                return

        # ── Cancelled ────────────────────────────────────────────────
        if tab in ("all", "cancelled"):
            if cancelled or expired:
                ctk.CTkLabel(
                    self._content_frame,
                    text="Cancelled & Expired Bookings",
                    font=ctk.CTkFont("Segoe UI", 15, "bold"),
                    text_color=self.TEXT_WHITE
                ).grid(row=row, column=0, sticky="w", pady=(16 if row > 0 else 0, 10))
                row += 1

                for booking in cancelled + expired:
                    self._build_booking_card(self._content_frame, booking, row)
                    row += 1

            elif tab == "cancelled":
                self._build_empty_state(self._content_frame, row)
                return

        # ── Footer count ──────────────────────────────────────────────
        if self._bookings:
            ctk.CTkLabel(
                self._content_frame,
                text=f"Showing {len(self._bookings)} booking(s)",
                font=ctk.CTkFont("Segoe UI", 12),
                text_color=self.TEXT_MUTED
            ).grid(row=row, column=0, pady=(16, 0))

    # ── Empty State ───────────────────────────────────────────────────
    def _build_empty_state(self, parent, row):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=self.CARD_BORDER
        )
        card.grid(row=row, column=0, sticky="ew", pady=(0, 16))

        ctk.CTkLabel(
            card,
            text="🎫",
            font=ctk.CTkFont("Segoe UI", 48),
            text_color=self.TEXT_MUTED
        ).pack(pady=(40, 8))

        ctk.CTkLabel(
            card,
            text="No Record Found",
            font=ctk.CTkFont("Segoe UI", 18, "bold"),
            text_color=self.TEXT_WHITE
        ).pack()

        ctk.CTkLabel(
            card,
            text="You don't have any bookings yet.",
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=self.TEXT_MUTED
        ).pack(pady=(4, 0))

        ctk.CTkButton(
            card,
            text="🔍  Search Buses",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            height=42,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            width=180,
            command=self._on_search_buses_clicked
        ).pack(pady=(16, 40))

    def _on_search_buses_clicked(self):
        print("Search Buses button clicked")
        if self._navigate:
            self._navigate("home")

    # ── Booking Card ──────────────────────────────────────────────────
    def _build_booking_card(self, parent, booking, row):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=self.CARD_BORDER
        )
        card.grid(row=row, column=0, sticky="ew", pady=(0, 12))
        card.grid_columnconfigure(2, weight=1)

        # Bus icon
        icon_bg = ctk.CTkFrame(card, fg_color=self.ENTRY_BG, corner_radius=10, width=52, height=52)
        icon_bg.grid(row=0, column=0, padx=16, pady=20)
        icon_bg.grid_propagate(False)
        ctk.CTkLabel(
            icon_bg, text="🚌",
            font=ctk.CTkFont("Segoe UI", 22),
            text_color=self.ACCENT
        ).place(relx=0.5, rely=0.5, anchor="center")

        # Booking ID + status + route
        id_frame = ctk.CTkFrame(card, fg_color="transparent")
        id_frame.grid(row=0, column=1, sticky="w", padx=(0, 20), pady=16)

        ctk.CTkLabel(
            id_frame,
            text="Booking ID",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=self.TEXT_MUTED
        ).pack(anchor="w")

        ctk.CTkLabel(
            id_frame,
            text=f"#{booking.get('booking_id', 'N/A')}",
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(anchor="w")

        # Status badge
        status = booking.get('bookingstatus', 'Unknown').upper()
        if status in ('CONFIRMED', 'MODIFIED', 'COMPLETED'):
            status_color = self.GREEN
            status_bg = self.GREEN_BG
        elif status == 'PENDING':
            status_color = self.YELLOW
            status_bg = self.YELLOW_BG
        else:
            status_color = self.RED
            status_bg = self.RED_BG

        status_pill = ctk.CTkFrame(id_frame, fg_color=status_bg, corner_radius=6)
        status_pill.pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(
            status_pill,
            text=status,
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            text_color=status_color
        ).pack(padx=10, pady=2)

        # Route (dots line)
        route_frame = ctk.CTkFrame(card, fg_color="transparent")
        route_frame.grid(row=0, column=2, sticky="w", pady=16)

        ctk.CTkLabel(
            route_frame,
            text="⬤",
            font=ctk.CTkFont("Segoe UI", 8),
            text_color=self.ACCENT
        ).pack(anchor="w")

        from_location = booking.get('source', 'N/A')
        ctk.CTkLabel(
            route_frame,
            text=from_location,
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(anchor="w")

        ctk.CTkLabel(
            route_frame,
            text="│",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=self.TEXT_MUTED
        ).pack(anchor="w")

        ctk.CTkLabel(
            route_frame,
            text="⬤",
            font=ctk.CTkFont("Segoe UI", 8),
            text_color=self.TEXT_MUTED
        ).pack(anchor="w")

        to_location = booking.get('destination', 'N/A')
        ctk.CTkLabel(
            route_frame,
            text=to_location,
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(anchor="w")

        # Date of journey
        date_frame = ctk.CTkFrame(card, fg_color="transparent")
        date_frame.grid(row=0, column=3, sticky="w", padx=20, pady=16)

        ctk.CTkLabel(
            date_frame,
            text="Travel Date",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=self.TEXT_MUTED
        ).pack(anchor="w")

        travel_date = booking.get('travel_date', 'N/A')
        ctk.CTkLabel(
            date_frame,
            text=str(travel_date),
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(anchor="w")

        departure_time = booking.get('departure_time', 'N/A')
        ctk.CTkLabel(
            date_frame,
            text=str(departure_time),
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_MUTED
        ).pack(anchor="w")

        # Bus Info
        bus_frame = ctk.CTkFrame(card, fg_color="transparent")
        bus_frame.grid(row=0, column=4, sticky="w", padx=20, pady=16)

        ctk.CTkLabel(
            bus_frame,
            text="Bus",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=self.TEXT_MUTED
        ).pack(anchor="w")

        bus_number = booking.get('bus_number', 'N/A')
        ctk.CTkLabel(
            bus_frame,
            text=str(bus_number),
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(anchor="w")

        operator_name = booking.get('operator_name', 'N/A')
        ctk.CTkLabel(
            bus_frame,
            text=str(operator_name),
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_MUTED
        ).pack(anchor="w")

        seat_numbers = booking.get('seat_numbers', '')
        if seat_numbers:
            ctk.CTkLabel(
                bus_frame,
                text=f"Seats: {seat_numbers}",
                font=ctk.CTkFont("Segoe UI", 10, "bold"),
                text_color=self.ACCENT
            ).pack(anchor="w", pady=(2, 0))

        # Amount
        amount_frame = ctk.CTkFrame(card, fg_color="transparent")
        amount_frame.grid(row=0, column=5, sticky="w", padx=20, pady=16)

        ctk.CTkLabel(
            amount_frame,
            text="Amount",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=self.TEXT_MUTED
        ).pack(anchor="w")

        finalamount = booking.get('finalamount', 0.0)
        ctk.CTkLabel(
            amount_frame,
            text=f"PKR {finalamount:,.2f}",
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(anchor="w")

        # View Details button
        ctk.CTkButton(
            card,
            text="👁  View Details",
            font=ctk.CTkFont("Segoe UI", 12),
            height=36,
            fg_color=self.ENTRY_BG,
            hover_color=self.ACCENT,
            text_color=self.TEXT_LABEL,
            corner_radius=8,
            border_width=1,
            border_color=self.CARD_BORDER,
            width=130,
            command=lambda b=booking: self._open_booking_details(b)
        ).grid(row=0, column=6, padx=16, pady=20)

    def _open_booking_details(self, booking):
        if self._navigate:
            self._navigate("booking_details", {"booking_id": booking.get("booking_id")})

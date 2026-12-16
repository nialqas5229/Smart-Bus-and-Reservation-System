import customtkinter as ctk
from datetime import datetime
from utils.session_manager import get_current_user
from utils.modification_manager import ModificationNavigationManager


class DashboardFrame(ctk.CTkFrame):

    # ── Colour palette (matches login/signup) ─────────────────────────
    BG_OUTER       = "#020B2D"
    BG_SIDEBAR     = "#0A1628"
    SIDEBAR_BORDER = "#1A3A6B"
    ACCENT         = "#1A6FDB"
    ACCENT_HOVER   = "#1558B0"
    TEXT_WHITE     = "#FFFFFF"
    TEXT_MUTED     = "#8899AA"
    TEXT_LABEL     = "#AABBCC"
    LOGOUT_FG      = "#E05555"
    LOGOUT_BG      = "#1A0A0A"
    LOGOUT_BORDER  = "#8B1A1A"
    LOGOUT_HOVER   = "#6B1414"
    HEADER_BG      = "#0D1F3C"
    NAV_HOVER      = "#142848"
    NAV_ACTIVE     = "#1A6FDB"

    def __init__(self, parent, switch_to_login_callback, **kwargs):
        super().__init__(parent, fg_color=self.BG_OUTER, **kwargs)
        self._switch_to_login = switch_to_login_callback
        self._active_page     = None
        self._nav_buttons     = {}
        self._page_frames     = {}
        self._clock_label     = None
        self._active_booking_context = None  # Track active booking for navigation safety
        self.mod_manager      = ModificationNavigationManager(self._show_page)
        self._build_ui()

    # ──────────────────────────────────────────────────────────────────
    #  UI Construction
    # ──────────────────────────────────────────────────────────────────
    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self._build_sidebar()
        self._build_content_area()

    # ── Sidebar ───────────────────────────────────────────────────────
    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self,
            fg_color=self.BG_SIDEBAR,
            corner_radius=0,
            border_width=1,
            border_color=self.SIDEBAR_BORDER,
            width=200
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(8, weight=1)
        sidebar.grid_columnconfigure(0, weight=1)
        sidebar.grid_propagate(False)

        # ── Logo ──────────────────────────────────────────────────────
        logo_frame = ctk.CTkFrame(sidebar, fg_color=self.BG_SIDEBAR)
        logo_frame.grid(row=0, column=0, pady=(24, 8), padx=16, sticky="ew")

        ctk.CTkLabel(
            logo_frame,
            text="🚌",
            font=ctk.CTkFont("Segoe UI", 36),
            text_color=self.ACCENT
        ).pack()

        ctk.CTkLabel(
            logo_frame,
            text="SMART BUS",
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            text_color=self.TEXT_WHITE
        ).pack()

        ctk.CTkLabel(
            logo_frame,
            text="Reservation System",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=self.TEXT_MUTED
        ).pack()

        # ── Divider ───────────────────────────────────────────────────
        ctk.CTkFrame(
            sidebar, fg_color=self.SIDEBAR_BORDER, height=1
        ).grid(row=1, column=0, sticky="ew", padx=12, pady=(4, 8))

        # ── Nav items ─────────────────────────────────────────────────
        nav_items = [
            ("home",          "🏠",  "Home"),
            ("bookings",      "🎫",  "My Bookings"),
            ("wallet",        "👛",  "Wallet"),
            ("profile",       "👤",  "Profile"),
            ("notifications", "🔔",  "Notifications"),
        ]

        for i, (page_key, icon, label) in enumerate(nav_items, start=2):
            btn = ctk.CTkButton(
                sidebar,
                text=f"  {icon}   {label}",
                font=ctk.CTkFont("Segoe UI", 13),
                height=44,
                anchor="w",
                fg_color="transparent",
                hover_color=self.NAV_HOVER,
                text_color=self.TEXT_LABEL,
                corner_radius=8,
                command=lambda k=page_key: self._show_page(k)
            )
            btn.grid(row=i, column=0, sticky="ew", padx=10, pady=2)
            self._nav_buttons[page_key] = btn

        # ── Logout ────────────────────────────────────────────────────
        ctk.CTkButton(
            sidebar,
            text="  🚪   Logout",
            font=ctk.CTkFont("Segoe UI", 13),
            height=44,
            anchor="w",
            fg_color=self.LOGOUT_BG,
            hover_color=self.LOGOUT_HOVER,
            text_color=self.LOGOUT_FG,
            corner_radius=8,
            border_width=1,
            border_color=self.LOGOUT_BORDER,
            command=self._on_logout
        ).grid(row=9, column=0, sticky="ew", padx=10, pady=(0, 20))

    # ── Content Area ──────────────────────────────────────────────────
# ── Content Area ──────────────────────────────────────────────────
    def _build_content_area(self):
        content_wrapper = ctk.CTkFrame(self, fg_color=self.BG_OUTER, corner_radius=0)
        content_wrapper.grid(row=0, column=1, sticky="nsew")
        content_wrapper.grid_rowconfigure(1, weight=1)
        content_wrapper.grid_columnconfigure(0, weight=1)

        # ── Top Header ────────────────────────────────────────────────
        header = ctk.CTkFrame(
            content_wrapper,
            fg_color=self.BG_SIDEBAR,
            corner_radius=0,
            border_width=1,
            border_color=self.SIDEBAR_BORDER,
            height=70
        )
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)
        header.grid_columnconfigure(1, weight=0)
        header.grid_propagate(False)

        # ── Current User ──────────────────────────────────────────────
        user = get_current_user()
        name = user.get("name", "User") if user else "User"

        # ── Left: Welcome Section ─────────────────────────────────────
        welcome_frame = ctk.CTkFrame(header, fg_color="transparent")
        welcome_frame.grid(row=0, column=0, sticky="w", padx=30, pady=8)

        ctk.CTkLabel(
            welcome_frame,
            text="Welcome back,",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_MUTED
        ).pack(anchor="w")

        self._lbl_welcome_name = ctk.CTkLabel(
            welcome_frame,
            text=f"{name} 👋",
            font=ctk.CTkFont("Segoe UI", 16, "bold"),
            text_color=self.TEXT_WHITE
        )
        self._lbl_welcome_name.pack(anchor="w")

        # ── Right: Date/Time + Bell + Avatar ──────────────────────────
        # Reduced right padding from 80 → 24 to move whole section left
        right_frame = ctk.CTkFrame(header, fg_color="transparent")
        right_frame.grid(row=0, column=1, sticky="e", padx=(0, 24), pady=0)
        right_frame.grid_rowconfigure(0, weight=1)

        # ── Date/Time Pill ────────────────────────────────────────────
        dt_frame = ctk.CTkFrame(
            right_frame,
            fg_color=self.HEADER_BG,
            width=230,
            height=42,
            corner_radius=21,
            border_width=1,
            border_color=self.SIDEBAR_BORDER
        )
        dt_frame.pack(side="left", padx=(0, 10))
        dt_frame.pack_propagate(False)

        date_str = datetime.now().strftime("%b %d, %Y")

        ctk.CTkLabel(
            dt_frame,
            text=f"📅  {date_str}",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_WHITE
        ).pack(side="left", padx=(14, 6))

        ctk.CTkFrame(
            dt_frame,
            fg_color=self.SIDEBAR_BORDER,
            width=1
        ).pack(side="left", fill="y", pady=8)

        self._clock_label = ctk.CTkLabel(
            dt_frame,
            text="",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_WHITE
        )
        self._clock_label.pack(side="left", padx=(6, 14))
        self._update_clock()

        # ── Notification Bell Button ───────────────────────────────────
        # Styled as a proper circular button with badge — matches image
        bell_frame = ctk.CTkFrame(
            right_frame,
            fg_color=self.HEADER_BG,
            width=42,
            height=42,
            corner_radius=21,
            border_width=1,
            border_color=self.SIDEBAR_BORDER
        )
        bell_frame.pack(side="left", padx=(0, 10))
        bell_frame.pack_propagate(False)

        bell_btn = ctk.CTkButton(
            bell_frame,
            text="🔔",
            width=42,
            height=42,
            fg_color="transparent",
            hover_color=self.NAV_HOVER,
            text_color=self.TEXT_WHITE,
            font=ctk.CTkFont("Segoe UI", 16),
            corner_radius=21,
            command=lambda: self._show_page("notifications")
        )
        bell_btn.place(relx=0.5, rely=0.5, anchor="center")

        # Red badge with unread count
        self._notification_badge = ctk.CTkLabel(
            bell_frame,
            text="",
            width=18,
            height=18,
            corner_radius=9,
            fg_color="#FF3B30",
            text_color="#FFFFFF",
            font=ctk.CTkFont("Segoe UI", 10, "bold")
        )

        self.refresh_notification_badge()

        # ── Avatar Circle ─────────────────────────────────────────────
        avatar_frame = ctk.CTkFrame(
            right_frame,
            fg_color=self.HEADER_BG,
            width=42,
            height=42,
            corner_radius=21,
            border_width=2,
            border_color=self.ACCENT
        )
        avatar_frame.pack(side="left")
        avatar_frame.pack_propagate(False)

        ctk.CTkLabel(
            avatar_frame,
            text="👤",
            font=ctk.CTkFont("Segoe UI", 18),
            text_color=self.TEXT_WHITE
        ).place(relx=0.5, rely=0.5, anchor="center")

        # Green online dot
        online_dot = ctk.CTkFrame(
            avatar_frame,
            width=10,
            height=10,
            corner_radius=5,
            fg_color="#22C55E",
            border_width=1,
            border_color=self.BG_SIDEBAR
        )
        online_dot.place(relx=0.65, rely=0.65)

        # ── Page Container ────────────────────────────────────────────
        self._page_container = ctk.CTkFrame(
            content_wrapper, fg_color=self.BG_OUTER, corner_radius=0
        )
        self._page_container.grid(row=1, column=0, sticky="nsew")
        self._page_container.grid_rowconfigure(0, weight=1)
        self._page_container.grid_columnconfigure(0, weight=1)

    def _on_profile_updated(self):
        """Callback to refresh the global header when profile data changes."""
        user = get_current_user()
        if user:
            self._lbl_welcome_name.configure(text=f"{user.get('name', 'User')} 👋")
    # ──────────────────────────────────────────────────────────────────
    #  Page Management
    # ──────────────────────────────────────────────────────────────────
    def _get_page(self, key):
        """Lazy-load pages on first visit."""
        if key not in self._page_frames:
            if key == "home":
                from ui.dashboard.pages.home_page import HomePage
                frame = HomePage(self._page_container, navigate_callback=self._show_page)
            elif key == "bookings":
                from ui.dashboard.pages.bookings_page import BookingsPage
                frame = BookingsPage(self._page_container, navigate_callback=self._show_page)
            elif key == "wallet":
                from ui.dashboard.pages.wallet_page import WalletPage
                frame = WalletPage(self._page_container)
            elif key == "profile":
                from ui.dashboard.pages.profile_page import ProfilePage
                frame = ProfilePage(self._page_container, profile_updated_callback=self._on_profile_updated)
            elif key == "notifications":
                from ui.dashboard.pages.notifications_page import NotificationsPage
                frame = NotificationsPage(self._page_container)
            elif key == "available_buses":
                from ui.dashboard.pages.available_buses_page import AvailableBusesPage
                frame = AvailableBusesPage(self._page_container, navigate_callback=self._show_page)
            elif key == "seat_selection":
                from ui.dashboard.pages.seat_selection_page import SeatSelectionPage
                frame = SeatSelectionPage(self._page_container, navigate_callback=self._show_page)
            elif key == "passenger_details":
                from ui.dashboard.pages.passenger_details_page import PassengerDetailsPage
                frame = PassengerDetailsPage(self._page_container, navigate_callback=self._show_page, mod_manager=self.mod_manager)
            elif key == "payment":
                from ui.dashboard.pages.payment_page import PaymentPage
                frame = PaymentPage(self._page_container, navigate_callback=self._show_page, mod_manager=self.mod_manager)
            elif key == "booking_confirmation":
                from ui.dashboard.pages.booking_confirmation_page import BookingConfirmationPage
                frame = BookingConfirmationPage(self._page_container, navigate_callback=self._show_page)
            elif key == "booking_details":
                from ui.dashboard.pages.booking_details_page import BookingDetailsPage
                frame = BookingDetailsPage(self._page_container, navigate_callback=self._show_page, mod_manager=self.mod_manager)
            elif key == "booking_modification":
                from ui.dashboard.pages.booking_modification_page import BookingModificationPage
                frame = BookingModificationPage(self._page_container, navigate_callback=self._show_page, mod_manager=self.mod_manager)
            elif key == "seat_selection":
                from ui.dashboard.pages.seat_selection_page import SeatSelectionPage
                frame = SeatSelectionPage(self._page_container, navigate_callback=self._show_page, mod_manager=self.mod_manager)
            else:
                return None

            frame.grid(row=0, column=0, sticky="nsew")
            self._page_frames[key] = frame

        return self._page_frames[key]

    def _show_page(self, key, context=None):
        """Switch visible page and highlight active nav button."""
        # Navigation safety check: warn if booking is in progress
        booking_pages = {'seat_selection', 'passenger_details', 'payment'}
        
        # Only trigger warning if abandoning booking for a core sidebar page
        sidebar_links = {'home', 'bookings', 'wallet', 'profile', 'notifications'}
        
        # If navigating away from booking flow to a safe page, check for pending booking
        if self._active_page in booking_pages and key in sidebar_links and self._active_booking_context:
            self._show_navigation_safety_dialog(key)
            return
        
        page = self._get_page(key)
        if page is None:
            return

        if context is not None and hasattr(page, "set_context"):
            page.set_context(context)
            # Track active booking for navigation safety
            if key in booking_pages and context.get('booking_id'):
                self._active_booking_context = context
            elif key in sidebar_links.union({'booking_confirmation'}):
                self._active_booking_context = None

            # Trigger background refresh of bookings from PostgreSQL if requested
            if context.get("trigger_refresh") and "bookings" in self._page_frames:
                self._page_frames["bookings"]._load_bookings()

        page.tkraise()

        for k, btn in self._nav_buttons.items():
            if k == key:
                btn.configure(fg_color=self.NAV_ACTIVE, text_color=self.TEXT_WHITE)
            else:
                btn.configure(fg_color="transparent", text_color=self.TEXT_LABEL)

        self._active_page = key

    def _show_navigation_safety_dialog(self, target_page):
        """Show dialog when user tries to leave booking flow."""
        # Double check DB status to prevent false "unfinished" warnings for confirmed bookings
        if self._active_booking_context and 'booking_id' in self._active_booking_context:
            try:
                from services.booking_service import get_booking_details
                b = get_booking_details(self._active_booking_context['booking_id'])
                if b and str(b.get('bookingstatus', '')).upper() != 'PENDING':
                    self._active_booking_context = None
                    self._show_page(target_page)
                    return
            except Exception:
                pass

        from ui.dashboard.pages.custom_dialog import CustomDialog
        result = CustomDialog.show_confirm(
            'Booking In Progress',
            'You have an unfinished booking.\n\nDo you want to continue your booking?',
            parent=self.winfo_toplevel()
        )
        
        if not result:
            # User chose to discard booking
            self._active_booking_context = None
            self._show_page(target_page)
        # else: stay on current page

    def open_home(self):
        """Called by App after loading screen completes or Home button clicked."""
        # Check for active booking before navigating home
        booking_pages = {'seat_selection', 'passenger_details', 'payment'}
        if self._active_page in booking_pages and self._active_booking_context:
            self._show_navigation_safety_dialog('home')
        else:
            self._show_page("home")

    # ──────────────────────────────────────────────────────────────────
    #  Helpers
    # ──────────────────────────────────────────────────────────────────
    def _update_clock(self):
        if self._clock_label and self._clock_label.winfo_exists():
            self._clock_label.configure(text=datetime.now().strftime("%I:%M %p"))
            self.after(1000, self._update_clock)

    def refresh_notification_badge(self):
        """Fetch and update the unread notification badge."""
        try:
            from services.notification_service import get_unread_count
            unread = get_unread_count()
            if unread > 0:
                self._notification_badge.configure(text=str(unread))
                self._notification_badge.place(relx=0.60, rely=0.05)
            else:
                self._notification_badge.place_forget()
        except Exception:
            if hasattr(self, '_notification_badge'):
                self._notification_badge.place_forget()

    def _on_logout(self):
        from utils.session_manager import clear_session
        clear_session()
        for frame in self._page_frames.values():
            frame.destroy()
        self._page_frames.clear()
        self._active_page = None
        self._switch_to_login()

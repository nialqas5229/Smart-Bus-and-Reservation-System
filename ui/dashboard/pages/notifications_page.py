"""
notifications_page.py
──────────────────────
Notifications page for the Smart Bus Reservation System dashboard.

Consumes data exclusively through notification_service so that future
PostgreSQL integration requires zero changes here.
"""

import customtkinter as ctk
from services.notification_service import (
    get_notifications_by_category,
    get_counts,
    mark_all_as_read,
    mark_as_read,
    delete_notification,
    clear_all_notifications
)


class NotificationsPage(ctk.CTkFrame):

    # ── Colour palette (identical to existing pages) ──────────────────
    BG           = "#020B2D"
    CARD_BG      = "#0A1628"
    CARD_BORDER  = "#1A3A6B"
    ACCENT       = "#1A6FDB"
    ACCENT_HOVER = "#1558B0"
    GREEN        = "#1DB954"
    GREEN_BG     = "#0A2010"
    RED          = "#E05555"
    TEXT_WHITE   = "#FFFFFF"
    TEXT_MUTED   = "#8899AA"
    TEXT_LABEL   = "#AABBCC"
    ENTRY_BG     = "#0D1F3C"
    ENTRY_BORDER = "#1A3A6B"
    UNREAD_DOT   = "#1A6FDB"

    # Tab definitions: (key, display_label)
    _TABS = [
        ("all",     "All"),
        ("unread",  "Unread"),
        ("booking", "Bookings"),
        ("payment", "Payments"),
        ("system",  "System"),
    ]

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._active_tab    = "all"
        self.current_page   = 1
        self.items_per_page = 10
        self._tab_buttons   = {}
        self._counts        = {}
        self._list_container = None   # rebuilt on tab switch
        self._scroll        = None

        self._build_ui()
        self.after(200, self._do_initial_load)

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
        self._build_list_area(self._scroll)

    # ── Page Header ───────────────────────────────────────────────────
    def _build_header(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 0))
        frame.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(frame, fg_color="transparent")
        top_row.grid(row=0, column=0, sticky="ew")
        top_row.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_row,
            text="Notifications",
            font=ctk.CTkFont("Segoe UI", 28, "bold"),
            text_color=self.TEXT_WHITE
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            top_row,
            text="↻ Refresh",
            font=ctk.CTkFont("Segoe UI", 13),
            height=36,
            fg_color=self.ENTRY_BG,
            hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_LABEL,
            corner_radius=8,
            border_width=1,
            border_color=self.CARD_BORDER,
            width=100,
            command=self._on_refresh_clicked
        ).grid(row=0, column=1, sticky="e")

        ctk.CTkLabel(
            frame,
            text="Stay updated with your booking and account activity",
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=self.TEXT_MUTED
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

    # ── Tab Bar ───────────────────────────────────────────────────────
    def _build_tabs(self, parent):
        tab_wrapper = ctk.CTkFrame(parent, fg_color="transparent")
        tab_wrapper.grid(row=1, column=0, sticky="ew", padx=28, pady=(20, 0))
        tab_wrapper.grid_columnconfigure(0, weight=1)

        # Inner row: tabs left, "Mark all as read" button right
        row_frame = ctk.CTkFrame(tab_wrapper, fg_color="transparent")
        row_frame.grid(row=0, column=0, sticky="ew")
        row_frame.grid_columnconfigure(0, weight=1)

        tabs_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        tabs_frame.grid(row=0, column=0, sticky="w")

        for key, label in self._TABS:
            count = self._counts.get(key, 0)
            btn = self._make_tab_button(tabs_frame, key, label, count)
            btn.pack(side="left", padx=(0, 4))
            self._tab_buttons[key] = btn

        # Mark all as read button
        mark_read_btn = ctk.CTkButton(
            row_frame,
            text="✓  Mark all as read",
            font=ctk.CTkFont("Segoe UI", 12),
            height=36,
            fg_color=self.ENTRY_BG,
            hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_LABEL,
            corner_radius=8,
            border_width=1,
            border_color=self.CARD_BORDER,
            width=160,
            command=self._on_mark_all_read
        )
        mark_read_btn.grid(row=0, column=1, sticky="e")

        # Clear All button
        ctk.CTkButton(
            row_frame,
            text="🗑  Clear All",
            font=ctk.CTkFont("Segoe UI", 12),
            height=36,
            fg_color=self.ENTRY_BG,
            hover_color=self.RED,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            command=self._on_clear_all
        ).grid(row=0, column=2, sticky="e", padx=(10, 0))

        # Underline divider
        ctk.CTkFrame(tab_wrapper, fg_color=self.CARD_BORDER, height=1).grid(
            row=1, column=0, sticky="ew", pady=(8, 0)
        )

        self._highlight_tab(self._active_tab)

    def _make_tab_button(self, parent, key, label, count):
        display = f"{label}  {count}" if count > 0 else label
        btn = ctk.CTkButton(
            parent,
            text=display,
            font=ctk.CTkFont("Segoe UI", 13),
            height=36,
            fg_color="transparent",
            hover_color=self.ENTRY_BG,
            text_color=self.TEXT_MUTED,
            corner_radius=6,
            command=lambda k=key: self._switch_tab(k)
        )
        return btn

    def _highlight_tab(self, active_key):
        for key, btn in self._tab_buttons.items():
            if key == active_key:
                btn.configure(text_color=self.ACCENT, fg_color=self.ENTRY_BG)
            else:
                btn.configure(text_color=self.TEXT_MUTED, fg_color="transparent")

    def _switch_tab(self, key):
        self._active_tab = key
        self.current_page = 1
        self._highlight_tab(key)
        self._rebuild_list()

    # ── Notification List Area ────────────────────────────────────────
    def _build_list_area(self, parent):
        self._list_container = ctk.CTkFrame(parent, fg_color="transparent")
        self._list_container.grid(row=2, column=0, sticky="ew", padx=28, pady=(12, 28))
        self._list_container.grid_columnconfigure(0, weight=1)

    def _rebuild_list(self):
        """Destroy and re-render the list when the tab changes."""
        for widget in self._list_container.winfo_children():
            widget.destroy()
        self._render_notifications()

    def _render_notifications(self):
        notifications = get_notifications_by_category(self._active_tab, page=self.current_page, limit=self.items_per_page)

        if not notifications:
            self._build_empty_state(self._list_container)
            return

        # Group by "Today" / "Earlier"
        groups = {}
        for n in notifications:
            g = n.get("group", "Earlier")
            groups.setdefault(g, []).append(n)

        # Render in order: Today first, then Earlier
        row_idx = 0
        for group_name in ["Today", "Earlier"]:
            if group_name not in groups:
                continue

            # Group label
            ctk.CTkLabel(
                self._list_container,
                text=group_name,
                font=ctk.CTkFont("Segoe UI", 13, "bold"),
                text_color=self.TEXT_LABEL
            ).grid(row=row_idx, column=0, sticky="w", pady=(8, 6))
            row_idx += 1

            # Card containing all items in this group
            group_card = ctk.CTkFrame(
                self._list_container,
                fg_color=self.CARD_BG,
                corner_radius=12,
                border_width=1,
                border_color=self.CARD_BORDER
            )
            group_card.grid(row=row_idx, column=0, sticky="ew", pady=(0, 12))
            group_card.grid_columnconfigure(0, weight=1)
            row_idx += 1

            items = groups[group_name]
            for i, notif in enumerate(items):
                self._build_notification_row(group_card, notif, item_row=i)
                if i < len(items) - 1:
                    ctk.CTkFrame(
                        group_card, fg_color=self.ENTRY_BG, height=1
                    ).grid(row=i * 2 + 1, column=0, sticky="ew", padx=16)

        # Pagination footer
        total = self._counts.get(self._active_tab, 0)
        start_idx = ((self.current_page - 1) * self.items_per_page) + 1 if total > 0 else 0
        end_idx = min(self.current_page * self.items_per_page, total)
        self._build_footer(self._list_container, row_idx, start_idx, end_idx, total)

    def _build_notification_row(self, parent, notif, item_row):
        row_frame = ctk.CTkFrame(parent, fg_color="transparent")
        row_frame.grid(row=item_row * 2, column=0, sticky="ew", padx=16, pady=4)
        row_frame.grid_columnconfigure(2, weight=1)

        # Unread dot
        dot_color = self.UNREAD_DOT if not notif["is_read"] else self.ENTRY_BG
        ctk.CTkLabel(
            row_frame,
            text="●",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=dot_color,
            width=14
        ).grid(row=0, column=0, padx=(0, 8), pady=16)

        # Icon circle
        icon_bg = ctk.CTkFrame(
            row_frame,
            fg_color=notif["icon_bg"],
            corner_radius=22,
            width=44, height=44
        )
        icon_bg.grid(row=0, column=1, padx=(0, 14), pady=10)
        icon_bg.grid_propagate(False)
        ctk.CTkLabel(
            icon_bg,
            text=notif["icon"],
            font=ctk.CTkFont("Segoe UI", 18),
            text_color=notif["icon_color"]
        ).place(relx=0.5, rely=0.5, anchor="center")

        # Title + message
        text_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        text_frame.grid(row=0, column=2, sticky="ew", pady=10)

        ctk.CTkLabel(
            text_frame,
            text=notif["title"],
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_WHITE,
            anchor="w"
        ).pack(anchor="w")

        ctk.CTkLabel(
            text_frame,
            text=notif["message"],
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_MUTED,
            anchor="w",
            wraplength=580,
            justify="left"
        ).pack(anchor="w", pady=(2, 0))

        # Time + Actions
        right_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        right_frame.grid(row=0, column=3, sticky="e", padx=(12, 0))

        ctk.CTkLabel(
            right_frame,
            text=notif["time"],
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_MUTED
        ).pack(side="left", padx=(0, 12))

        if not notif["is_read"]:
            ctk.CTkButton(
                right_frame, text="✓", width=28, height=28, fg_color=self.ENTRY_BG, hover_color=self.GREEN, text_color=self.TEXT_WHITE,
                command=lambda n=notif["id"]: self._on_mark_read(n)
            ).pack(side="left", padx=2)

        ctk.CTkButton(
            right_frame, text="🗑", width=28, height=28, fg_color=self.ENTRY_BG, hover_color=self.RED, text_color=self.TEXT_WHITE,
            command=lambda n=notif["id"]: self._on_delete(n)
        ).pack(side="left", padx=2)

    # ── Empty State ───────────────────────────────────────────────────
    def _build_empty_state(self, parent):
        frame = ctk.CTkFrame(
            parent,
            fg_color=self.CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=self.CARD_BORDER
        )
        frame.grid(row=0, column=0, sticky="ew", pady=(8, 0))

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(pady=60)

        # Bell icon in dashed-style circle
        icon_ring = ctk.CTkFrame(
            inner,
            fg_color=self.ENTRY_BG,
            corner_radius=40,
            width=80, height=80,
            border_width=2,
            border_color=self.CARD_BORDER
        )
        icon_ring.pack()
        icon_ring.pack_propagate(False)
        ctk.CTkLabel(
            icon_ring,
            text="🔔",
            font=ctk.CTkFont("Segoe UI", 30),
            text_color=self.TEXT_MUTED
        ).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            inner,
            text="No Notifications Available",
            font=ctk.CTkFont("Segoe UI", 16, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(pady=(18, 4))

        ctk.CTkLabel(
            inner,
            text="You're all caught up! Check back later for updates.",
            font=ctk.CTkFont("Segoe UI", 12),
            text_color=self.TEXT_MUTED
        ).pack()

    # ── Pagination Footer ─────────────────────────────────────────────
    def _build_footer(self, parent, row, start_idx, end_idx, total):
        footer = ctk.CTkFrame(parent, fg_color="transparent")
        footer.grid(row=row, column=0, sticky="ew", pady=(4, 0))
        footer.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            footer,
            text=f"Showing {start_idx} to {end_idx} of {total} notifications",
            font=ctk.CTkFont("Segoe UI", 12),
            text_color=self.TEXT_MUTED
        ).grid(row=0, column=0, sticky="w")

        page_frame = ctk.CTkFrame(footer, fg_color="transparent")
        page_frame.grid(row=0, column=1, sticky="e")

        ctk.CTkButton(
            page_frame, text="‹", width=32, height=32,
            fg_color=self.ENTRY_BG, hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_LABEL, corner_radius=6, border_width=1, border_color=self.CARD_BORDER,
            command=self._prev_page
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            page_frame, text=str(self.current_page), width=32, height=32,
            fg_color=self.ACCENT, hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_WHITE, corner_radius=6, state="disabled"
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            page_frame, text="›", width=32, height=32,
            fg_color=self.ENTRY_BG, hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_LABEL, corner_radius=6, border_width=1, border_color=self.CARD_BORDER,
            command=self._next_page
        ).pack(side="left", padx=2)

    def _prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self._rebuild_list()

    def _next_page(self):
        total = self._counts.get(self._active_tab, 0)
        total_pages = (total + self.items_per_page - 1) // self.items_per_page
        if self.current_page < total_pages:
            self.current_page += 1
            self._rebuild_list()

    # ── Mark all as read ──────────────────────────────────────────────
    def _on_mark_all_read(self):
        from ui.dashboard.pages.custom_dialog import CustomDialog
        if CustomDialog.show_confirm("Mark All Read", "Are you sure you want to mark all notifications as read?", parent=self.winfo_toplevel()):
            mark_all_as_read()
            self._refresh_data()

    def _on_mark_read(self, notif_id):
        mark_as_read(notif_id)
        self._refresh_data()

    def _on_delete(self, notif_id):
        from ui.dashboard.pages.custom_dialog import CustomDialog
        if CustomDialog.show_confirm("Delete Notification", "Are you sure you want to delete this notification?", parent=self.winfo_toplevel()):
            delete_notification(notif_id)
            self._refresh_data()

    def _on_clear_all(self):
        from ui.dashboard.pages.custom_dialog import CustomDialog
        if CustomDialog.show_confirm("Clear All", "Are you sure you want to delete ALL notifications?", parent=self.winfo_toplevel()):
            clear_all_notifications()
            self._refresh_data()

    def _do_initial_load(self):
        app = self.winfo_toplevel()
        if hasattr(app, "show_loading"):
            app.show_loading("Loading Notifications...")
        self.after(100, self._fetch_notifications)

    def _refresh_data(self):
        app = self.winfo_toplevel()
        if hasattr(app, "show_loading"):
            app.show_loading("Refreshing...")
        self.after(100, self._fetch_notifications)
        
    def _on_refresh_clicked(self):
        app = self.winfo_toplevel()
        if hasattr(app, "show_loading"):
            app.show_loading("Refreshing Notifications...")
        self.after(3000, self._fetch_notifications)

    def _fetch_notifications(self):
        self._counts = get_counts()
        def on_complete():
            total = self._counts.get(self._active_tab, 0)
            max_page = max(1, (total + self.items_per_page - 1) // self.items_per_page)
            if self.current_page > max_page:
                self.current_page = max_page
            self._rebuild_list()
            for key, btn in self._tab_buttons.items():
                label = dict(self._TABS)[key]
                count = self._counts.get(key, 0)
                display = f"{label}  {count}" if count > 0 else label
                btn.configure(text=display)
                
        app = self.winfo_toplevel()
        if hasattr(app, "complete_loading"):
            app.complete_loading(on_complete)
        else:
            on_complete()
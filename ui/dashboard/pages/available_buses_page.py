import customtkinter as ctk


class AvailableBusesPage(ctk.CTkFrame):

    BG            = "#020B2D"
    CARD_BG       = "#0A1628"
    CARD_BORDER   = "#1A3A6B"
    ACCENT        = "#1A6FDB"
    ACCENT_HOVER  = "#1558B0"
    TEXT_WHITE    = "#FFFFFF"
    TEXT_MUTED    = "#8899AA"
    TEXT_LABEL    = "#AABBCC"

    def __init__(self, parent, navigate_callback, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self._navigate = navigate_callback
        self._context = None
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _build_ui(self):
        self._scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=self.BG,
            scrollbar_button_color=self.CARD_BORDER,
            scrollbar_button_hover_color=self.ACCENT
        )
        self._scroll.grid(row=0, column=0, sticky="nsew")
        self._scroll.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self._scroll, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 16))
        header.grid_columnconfigure(0, weight=1)
        header.grid_columnconfigure(1, weight=0)

        title = ctk.CTkLabel(
            header,
            text="Available Buses",
            font=ctk.CTkFont("Segoe UI", 28, "bold"),
            text_color=self.TEXT_WHITE
        )
        title.grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            header,
            text="← Back to Search",
            font=ctk.CTkFont("Segoe UI", 12),
            height=36,
            width=150,
            fg_color=self.CARD_BG,
            hover_color=self.ACCENT,
            text_color=self.TEXT_LABEL,
            corner_radius=10,
            border_width=1,
            border_color=self.CARD_BORDER,
            command=lambda: self._navigate("home")
        ).grid(row=0, column=1, sticky="e")

        self._summary_label = ctk.CTkLabel(
            self._scroll,
            text="Search for your travel date and select a bus.",
            font=ctk.CTkFont("Segoe UI", 12),
            text_color=self.TEXT_MUTED
        )
        self._summary_label.grid(row=1, column=0, sticky="w", padx=28, pady=(0, 16))

        self._results_container = ctk.CTkFrame(self._scroll, fg_color="transparent")
        self._results_container.grid(row=2, column=0, sticky="nsew", padx=28, pady=(0, 28))
        self._results_container.grid_columnconfigure(0, weight=1)

    def set_context(self, context: dict):
        self._context = context or {}
        results = self._context.get("results", [])
        source = self._context.get("source", "")
        destination = self._context.get("destination", "")
        travel_date = self._context.get("travel_date", "")
        self._summary_label.configure(
            text=f"{len(results)} bus(es) found from {source} to {destination} on {travel_date}."
        )
        self._render_results(results)

    def _render_results(self, results):
        for child in self._results_container.winfo_children():
            child.destroy()

        if not results:
            empty = ctk.CTkFrame(
                self._results_container,
                fg_color=self.CARD_BG,
                corner_radius=12,
                border_width=1,
                border_color=self.CARD_BORDER
            )
            empty.grid(row=0, column=0, sticky="ew")
            ctk.CTkLabel(
                empty,
                text="No buses found for the selected route and date.",
                font=ctk.CTkFont("Segoe UI", 14),
                text_color=self.TEXT_MUTED
            ).pack(padx=24, pady=24)
            return

        for index, bus in enumerate(results):
            card = ctk.CTkFrame(
                self._results_container,
                fg_color=self.CARD_BG,
                corner_radius=14,
                border_width=1,
                border_color=self.CARD_BORDER
            )
            card.grid(row=index, column=0, sticky="ew", pady=8)
            card.grid_columnconfigure(0, weight=1)
            card.grid_columnconfigure(1, weight=0)

            summary = ctk.CTkFrame(card, fg_color="transparent")
            summary.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
            summary.grid_columnconfigure(0, weight=1)

            header_row = ctk.CTkFrame(summary, fg_color="transparent")
            header_row.grid(row=0, column=0, sticky="ew")
            header_row.grid_columnconfigure(0, weight=1)
            header_row.grid_columnconfigure(1, weight=0)

            ctk.CTkLabel(
                header_row,
                text=f"{bus['operator_name']} — {bus['bus_type']}",
                font=ctk.CTkFont("Segoe UI", 15, "bold"),
                text_color=self.TEXT_WHITE
            ).grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(
                header_row,
                text=f"Bus {bus['bus_number']}",
                font=ctk.CTkFont("Segoe UI", 12),
                text_color=self.ACCENT
            ).grid(row=0, column=1, sticky="e")

            info_frame = ctk.CTkFrame(summary, fg_color="transparent")
            info_frame.grid(row=1, column=0, sticky="ew", pady=(12, 0))
            info_frame.grid_columnconfigure((0, 1, 2), weight=1)

            self._build_info_column(info_frame, 0, "Departure", f"{bus['departure_time']}", bus['source'])
            self._build_info_column(info_frame, 1, "Arrival", f"{bus['arrival_time']}", bus['destination'])
            self._build_info_column(info_frame, 2, "Travel Date", bus['travel_date'], bus['estimated_time'])

            ctk.CTkButton(
                card,
                text="Select Bus",
                font=ctk.CTkFont("Segoe UI", 13, "bold"),
                height=40,
                fg_color=self.ACCENT,
                hover_color=self.ACCENT_HOVER,
                text_color=self.TEXT_WHITE,
                corner_radius=10,
                command=lambda schedule=bus: self._on_select_bus(schedule)
            ).grid(row=0, column=1, padx=20, pady=20)

    def _build_info_column(self, parent, column, label, value, subvalue=None):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=column, sticky="ew", padx=8)

        ctk.CTkLabel(
            frame,
            text=label,
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_LABEL
        ).pack(anchor="w")

        ctk.CTkLabel(
            frame,
            text=value,
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(anchor="w", pady=(4, 0))

        if subvalue:
            ctk.CTkLabel(
                frame,
                text=subvalue,
                font=ctk.CTkFont("Segoe UI", 11),
                text_color=self.TEXT_MUTED
            ).pack(anchor="w", pady=(4, 0))

    def _on_select_bus(self, schedule):
        if self._navigate:
            self._navigate("seat_selection", {"schedule": schedule})

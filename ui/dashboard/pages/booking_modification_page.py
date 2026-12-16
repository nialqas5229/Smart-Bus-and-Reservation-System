import customtkinter as ctk

from services.booking_service import get_booking_details
from services.search_service import get_modification_schedules
from ui.dashboard.pages.custom_dialog import CustomDialog


class BookingModificationPage(ctk.CTkFrame):
    BG = "#020B2D"
    CARD_BG = "#0A1628"
    CARD_BORDER = "#1A3A6B"
    ACCENT = "#1A6FDB"
    ACCENT_HOVER = "#1558B0"
    TEXT_WHITE = "#FFFFFF"
    TEXT_MUTED = "#8899AA"
    TEXT_LABEL = "#AABBCC"

    def __init__(self, parent, navigate_callback, mod_manager=None, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self._navigate = navigate_callback
        self._mod_manager = mod_manager
        self._booking = None
        self._schedules = []
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _build_ui(self):
        self._scroll = ctk.CTkScrollableFrame(self, fg_color=self.BG, scrollbar_button_color=self.CARD_BORDER, scrollbar_button_hover_color=self.ACCENT)
        self._scroll.grid(row=0, column=0, sticky="nsew")
        self._scroll.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self._scroll, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 12))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="Modify Booking", font=ctk.CTkFont("Segoe UI", 28, "bold"), text_color=self.TEXT_WHITE).grid(row=0, column=0, sticky="w")
        ctk.CTkButton(header, text="< Back", width=110, fg_color=self.CARD_BG, hover_color=self.ACCENT, text_color=self.TEXT_LABEL, command=self._go_back).grid(row=0, column=1, sticky="e")

        self._summary = ctk.CTkLabel(self._scroll, text="", text_color=self.TEXT_MUTED, justify="left")
        self._summary.grid(row=1, column=0, sticky="w", padx=28, pady=(0, 16))

        self._results = ctk.CTkFrame(self._scroll, fg_color="transparent")
        self._results.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 28))
        self._results.grid_columnconfigure(0, weight=1)

    def set_context(self, context):
        booking_id = (context or {}).get("booking_id")
        try:
            self._booking = get_booking_details(booking_id)
            if not self._booking:
                raise ValueError("Booking not found.")
            self._schedules = get_modification_schedules(
                self._booking.get("source"),
                self._booking.get("destination"),
                self._booking.get("travel_date"),
                exclude_schedule_id=self._booking.get("schedule_id"),
            )
        except Exception as exc:
            self._booking = None
            self._schedules = []
            CustomDialog.show_error("Modification Error", f"Unable to load modification options: {exc}", parent=self.winfo_toplevel())

        self._render()

    def _render(self):
        for child in self._results.winfo_children():
            child.destroy()

        if not self._booking:
            self._summary.configure(text="No booking selected.")
            return

        self._summary.configure(
            text=(
                f"Route locked: {self._booking.get('source')} to {self._booking.get('destination')}\n"
                f"Current travel date: {self._booking.get('travel_date')}\n"
                "Select a new schedule from the next 5 days."
            )
        )

        if not self._schedules:
            empty = ctk.CTkFrame(self._results, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
            empty.grid(row=0, column=0, sticky="ew")
            ctk.CTkLabel(empty, text="No same-route schedules found for the next 5 days.", text_color=self.TEXT_MUTED).pack(padx=18, pady=18)
            return

        for index, schedule in enumerate(self._schedules):
            card = ctk.CTkFrame(self._results, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
            card.grid(row=index, column=0, sticky="ew", pady=(0, 10))
            card.grid_columnconfigure(0, weight=1)

            text = (
                f"{schedule.get('travel_date')} | {schedule.get('departure_time')} - {schedule.get('arrival_time')}\n"
                f"{schedule.get('operator_name')} | Bus {schedule.get('bus_number')} | {schedule.get('bus_type')}"
            )
            ctk.CTkLabel(card, text=text, justify="left", text_color=self.TEXT_WHITE, font=ctk.CTkFont("Segoe UI", 13, "bold")).grid(row=0, column=0, sticky="w", padx=16, pady=16)
            ctk.CTkButton(card, text="Select Schedule", fg_color=self.ACCENT, hover_color=self.ACCENT_HOVER, text_color=self.TEXT_WHITE, command=lambda s=schedule: self._select_schedule(s)).grid(row=0, column=1, sticky="e", padx=16, pady=16)

    def _select_schedule(self, schedule):
        ctx = {
            "booking_id": self._booking.get("booking_id"),
            "existing_booking": True,
            "modification_mode": True,
            "schedule": schedule,
            "old_booking": self._booking,
            "selected_seat_ids": [],
        }
        if self._mod_manager:
            self._mod_manager.push("seat_selection", ctx)
        else:
            self._navigate("seat_selection", ctx)

    def _go_back(self):
        if self._mod_manager:
            self._mod_manager.pop()
        else:
            if self._booking:
                self._navigate("booking_details", {"booking_id": self._booking.get("booking_id")})
            else:
                        self._navigate("bookings", {"tab": "all"})

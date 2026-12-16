import customtkinter as ctk


class BookingConfirmationPage(ctk.CTkFrame):

    BG = "#020B2D"
    CARD_BG = "#0A1628"
    CARD_BORDER = "#1A3A6B"
    ACCENT = "#1A6FDB"
    TEXT_WHITE = "#FFFFFF"
    TEXT_MUTED = "#8899AA"

    def __init__(self, parent, navigate_callback, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self._navigate = navigate_callback
        self._context = None
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _build_ui(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color=self.BG, scrollbar_button_color=self.CARD_BORDER, scrollbar_button_hover_color=self.ACCENT)
        scroll.grid(row=0, column=0, sticky='nsew')
        scroll.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(scroll, fg_color='transparent')
        header.grid(row=0, column=0, sticky='ew', padx=28, pady=(28, 12))
        ctk.CTkLabel(header, text='Booking Confirmed', font=ctk.CTkFont('Segoe UI', 28, 'bold'), text_color=self.TEXT_WHITE).pack(anchor='w')

        self.card = ctk.CTkFrame(scroll, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
        self.card.grid(row=1, column=0, sticky='ew', padx=28, pady=(12, 28))
        self.card.grid_columnconfigure(0, weight=1)

        self.lbl_info = ctk.CTkLabel(self.card, text='Loading booking details...', text_color=self.TEXT_MUTED)
        self.lbl_info.pack(padx=16, pady=16)

        ctk.CTkButton(self.card, text='Return Home', command=lambda: self._navigate('home'), fg_color=self.ACCENT, hover_color=self.ACCENT).pack(pady=(0, 16))

    def set_context(self, context: dict):
        self._context = context or {}
        booking_id = self._context.get('booking_id')
        schedule = self._context.get('schedule') or {}
        seats = self._context.get('seats', [])
        passenger_id = self._context.get('passenger_id')

        info_lines = [
            f"Booking ID: {booking_id}",
            f"Route: {schedule.get('source')} → {schedule.get('destination')}",
            f"Bus: {schedule.get('bus_number')} ({schedule.get('operator_name')})",
            f"Seats: {', '.join([str(s) for s in seats])}",
            f"Travel Date: {schedule.get('travel_date')}"
        ]
        
        if passenger_id is not None:
            info_lines.insert(1, f"Passenger ID: {passenger_id}")
            
        info = "\n".join(info_lines)
        self.lbl_info.configure(text=info)

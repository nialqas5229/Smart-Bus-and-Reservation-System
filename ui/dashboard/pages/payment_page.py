import customtkinter as ctk

from services.payment_service import process_wallet_payment, get_wallet_balance
from ui.dashboard.pages.custom_dialog import CustomDialog


class PaymentPage(ctk.CTkFrame):

    BG = "#020B2D"
    CARD_BG = "#0A1628"
    CARD_BORDER = "#1A3A6B"
    ACCENT = "#1A6FDB"
    TEXT_WHITE = "#FFFFFF"
    TEXT_MUTED = "#8899AA"
    TEXT_LABEL = "#AABBCC"

    BASE_FARE_PER_SEAT = 1200.00

    def __init__(self, parent, navigate_callback, mod_manager=None, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self._navigate = navigate_callback
        self._mod_manager = mod_manager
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
        ctk.CTkLabel(header, text='Payment', font=ctk.CTkFont('Segoe UI', 28, 'bold'), text_color=self.TEXT_WHITE).pack(anchor='w')

        self.summary_card = ctk.CTkFrame(scroll, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
        self.summary_card.grid(row=1, column=0, sticky='ew', padx=28, pady=(12, 12))
        self.summary_card.grid_columnconfigure(0, weight=1)

        self.lbl_summary = ctk.CTkLabel(self.summary_card, text='Booking summary will appear here.', text_color=self.TEXT_MUTED)
        self.lbl_summary.pack(padx=16, pady=16)

        payment_frame = ctk.CTkFrame(scroll, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
        payment_frame.grid(row=2, column=0, sticky='ew', padx=28, pady=(0, 12))
        payment_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(payment_frame, text='Payment Method', text_color=self.TEXT_LABEL).pack(anchor='w', padx=16, pady=(12, 6))
        ctk.CTkLabel(payment_frame, text='💳 Wallet Payment', font=ctk.CTkFont('Segoe UI', 13, 'bold'), text_color=self.TEXT_WHITE).pack(anchor='w', padx=16, pady=(0, 12))

        self.lbl_balance = ctk.CTkLabel(payment_frame, text='', text_color=self.TEXT_MUTED)
        self.lbl_balance.pack(anchor='w', padx=16)
        self.lbl_shortage = ctk.CTkLabel(payment_frame, text='', text_color="#E05555", justify='left')
        self.lbl_shortage.pack(anchor='w', padx=16, pady=(8, 12))

        btn_row = ctk.CTkFrame(scroll, fg_color='transparent')
        btn_row.grid(row=3, column=0, sticky='ew', padx=28, pady=(12, 28))
        btn_row.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(btn_row, text='← Back', command=self._on_back, fg_color=self.CARD_BG, hover_color=self.ACCENT, text_color=self.TEXT_LABEL).grid(row=0, column=0, sticky='w')

        self.deposit_btn = ctk.CTkButton(btn_row, text='Deposit Money', command=lambda: self._navigate('wallet'), fg_color=self.CARD_BG, hover_color=self.ACCENT, text_color=self.TEXT_LABEL)
        self.pay_btn = ctk.CTkButton(btn_row, text='Confirm Payment', command=self._on_pay, fg_color=self.ACCENT, hover_color=self.ACCENT, text_color=self.TEXT_WHITE)
        self.deposit_btn.grid(row=0, column=1, sticky='e', padx=(0, 10))
        self.pay_btn.grid(row=0, column=2, sticky='e')

    def set_context(self, context: dict):
        self._context = context or {}
        seats = self._context.get('selected_seat_ids', [])
        schedule = self._context.get('schedule') or {}
        passenger_id = self._context.get('passenger_id')

        num_seats = len(seats)
        fare = self._context.get('fare')
        if fare is None:
            fare = num_seats * self.BASE_FARE_PER_SEAT
        fare = float(fare or 0)
        self._context['fare'] = fare

        summary = (
            f"Route: {schedule.get('source')} → {schedule.get('destination')}\n"
            f"Date: {schedule.get('travel_date')} | Departure: {schedule.get('departure_time')}\n"
            f"Seats: {', '.join([str(s) for s in seats])}\n"
            f"Passenger ID: {passenger_id or 'N/A'}\n"
            f"Booking Amount: PKR {fare:,.2f}"
        )
        self.lbl_summary.configure(text=summary)

        try:
            balance = get_wallet_balance()
            self.lbl_balance.configure(text=f"Wallet Balance: PKR {balance:,.2f}")
            if balance >= fare:
                self.lbl_shortage.configure(text="")
                self.deposit_btn.grid_remove()
                self.pay_btn.configure(state='normal')
            else:
                need = fare - balance
                self.lbl_shortage.configure(
                    text=(
                        "Insufficient Balance\n"
                        f"Required: PKR {fare:,.2f}\n"
                        f"Available: PKR {balance:,.2f}\n"
                        f"Need: PKR {need:,.2f}"
                    )
                )
                self.deposit_btn.grid()
                self.pay_btn.configure(state='disabled')
        except Exception:
            self.lbl_balance.configure(text="Wallet Balance: N/A")
            self.lbl_shortage.configure(text="")
            self.deposit_btn.grid_remove()
            self.pay_btn.configure(state='disabled')

    def _on_pay(self):
        seats = self._context.get('selected_seat_ids', [])
        schedule = self._context.get('schedule') or {}
        booking_id = self._context.get('booking_id')
        fare = self._context.get('fare') or (len(seats) * self.BASE_FARE_PER_SEAT)

        if not booking_id or not seats or not schedule:
            CustomDialog.show_error('Error', 'Missing booking context.', parent=self.winfo_toplevel())
            return

        self.winfo_toplevel().show_loading("Processing Payment...")
        self.after(100, lambda: self._execute_payment(booking_id, fare, seats, schedule))

    def _execute_payment(self, booking_id, fare, seats, schedule):
        try:
            if self._context.get('modification_payment'):
                # Modification Flow: atomically applies payment and modification
                from services.booking_service import apply_paid_booking_modification
                modification = self._context.get('modification') or {}
                apply_paid_booking_modification(
                    booking_id,
                    modification.get('new_schedule_id'),
                    modification.get('selected_seat_ids', []),
                    modification.get('new_passenger_ids', []),
                    modification.get('fare_per_seat', self.BASE_FARE_PER_SEAT),
                )
                
                def mod_success():
                    CustomDialog.show_success('Booking Modified', 'Additional payment received and booking modified successfully.', parent=self.winfo_toplevel())
                    if self._mod_manager:
                        self._mod_manager.clear()
                    self._navigate('booking_details', {'booking_id': booking_id, 'trigger_refresh': True})
                    
                self.winfo_toplevel().complete_loading(mod_success)
                return

            # Normal Payment Flow: atomically deducts wallet and confirms booking
            process_wallet_payment(booking_id, fare)
            # Navigate to confirmation
            def pay_success():
                self._navigate('booking_confirmation', {
                    'booking_id': booking_id,
                    'schedule': schedule,
                    'seats': seats,
                    'trigger_refresh': True
                })
            self.winfo_toplevel().complete_loading(pay_success)

        except Exception as e:
            def pay_error():
                CustomDialog.show_error('Wallet Payment Error', f'Unable to complete payment: {e}', parent=self.winfo_toplevel())
            self.winfo_toplevel().complete_loading(pay_error)

    def _on_back(self):
        if self._context and self._context.get('existing_booking'):
            if self._context.get('modification_payment') and self._mod_manager:
                self._mod_manager.pop()
                return
            self._navigate('booking_details', {'booking_id': self._context.get('booking_id')})
        else:
            self._navigate('passenger_details')

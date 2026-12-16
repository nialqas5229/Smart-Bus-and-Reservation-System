import customtkinter as ctk
from services.seat_service import get_bus_seats
from ui.dashboard.pages.custom_dialog import CustomDialog


MAX_SEATS = 5

class SeatSelectionPage(ctk.CTkFrame):

    BG = "#020B2D"
    CARD_BG = "#0A1628"
    CARD_BORDER = "#1A3A6B"
    ACCENT = "#1A6FDB"
    TEXT_WHITE = "#FFFFFF"
    TEXT_MUTED = "#8899AA"
    TEXT_LABEL = "#AABBCC"

    SEAT_COL_MAP = {"A": 0, "B": 1, "C": 2, "D": 3}


    def __init__(self, parent, navigate_callback, mod_manager=None, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self._navigate = navigate_callback
        self._mod_manager = mod_manager
        self._schedule = None
        self._seats = []
        self._selected_seat_ids = set()
        self._selected_seats = {}  # seat_id -> seat dict
        self._seat_buttons = {}    # seat_id -> button widget

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _build_ui(self):
        self._scroll = ctk.CTkScrollableFrame(
            self, fg_color=self.BG, scrollbar_button_color=self.CARD_BORDER, scrollbar_button_hover_color=self.ACCENT
        )
        self._scroll.grid(row=0, column=0, sticky="nsew")
        self._scroll.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self._scroll, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 16))
        header.grid_columnconfigure(0, weight=1)
        header.grid_columnconfigure(1, weight=0)

        ctk.CTkLabel(header, text="Seat Selection", font=ctk.CTkFont("Segoe UI", 28, "bold"), text_color=self.TEXT_WHITE).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            header,
            text="← Back",
            font=ctk.CTkFont("Segoe UI", 12),
            height=36,
            width=110,
            fg_color=self.CARD_BG,
            hover_color=self.ACCENT,
            text_color=self.TEXT_LABEL,
            corner_radius=10,
            border_width=1,
            border_color=self.CARD_BORDER,
            command=self._on_back
        ).grid(row=0, column=1, sticky="e")

        self._details_label = ctk.CTkLabel(self._scroll, text="Select your preferred seat for the chosen bus.", font=ctk.CTkFont("Segoe UI", 12), text_color=self.TEXT_MUTED)
        self._details_label.grid(row=1, column=0, sticky="w", padx=28, pady=(0, 16))

        self._seats_card = ctk.CTkFrame(self._scroll, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
        self._seats_card.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 12))
        self._seats_card.grid_columnconfigure(0, weight=1)

        self._seat_grid_frame = ctk.CTkFrame(self._seats_card, fg_color="transparent")
        self._seat_grid_frame.pack(padx=16, pady=16)

        # Legend and continue
        legend = ctk.CTkFrame(self._scroll, fg_color="transparent")
        legend.grid(row=3, column=0, sticky="ew", padx=28, pady=(6, 16))
        ctk.CTkLabel(legend, text="Available", text_color="#09BD48", font=ctk.CTkFont("Segoe UI", 11)).pack(side="left", padx=8)
        ctk.CTkLabel(legend, text="Selected", text_color="#2B8AF7", font=ctk.CTkFont("Segoe UI", 11)).pack(side="left", padx=8)
        ctk.CTkLabel(legend, text="Pending Reservation", text_color="#F6AA30", font=ctk.CTkFont("Segoe UI", 11)).pack(side="left", padx=8)
        ctk.CTkLabel(legend, text="Booked", text_color="#A61010", font=ctk.CTkFont("Segoe UI", 11)).pack(side="left", padx=8)

        actions = ctk.CTkFrame(self._scroll, fg_color="transparent")
        actions.grid(row=4, column=0, sticky="ew", padx=28, pady=(0, 28))
        actions.grid_columnconfigure(0, weight=1)

        self._selected_label = ctk.CTkLabel(actions, text="0 seats selected", text_color=self.TEXT_MUTED, font=ctk.CTkFont("Segoe UI", 12))
        self._selected_label.grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            actions,
            text="Continue",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            height=40,
            width=160,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            command=self._on_continue
        ).grid(row=0, column=1, sticky="e")

        # Bottom summary panel for selected seats and fare
        self._summary_frame = ctk.CTkFrame(self._scroll, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
        self._summary_frame.grid(row=5, column=0, sticky="ew", padx=28, pady=(0, 28))
        self._summary_frame.grid_columnconfigure(0, weight=1)

        self._chips_frame = ctk.CTkFrame(self._summary_frame, fg_color='transparent')
        self._chips_frame.pack(fill='x', padx=12, pady=(12, 8))

        self._fare_per_seat = 0.0
        self._lbl_fare = ctk.CTkLabel(self._summary_frame, text="Fare per seat: PKR 0.00 | Total: PKR 0.00", text_color=self.TEXT_WHITE)
        self._lbl_fare.pack(anchor='e', padx=12, pady=(0, 12))

    def set_context(self, context: dict):
        self._context = context or {}
        self._selected_seat_ids.clear()
        self._selected_seats.clear()
        self._seat_buttons.clear()
        self._schedule = context.get("schedule") if context else None
        if not self._schedule:
            self._details_label.configure(text="Select a schedule from Available Buses first.")
            return

        route = f"{self._schedule.get('source')} → {self._schedule.get('destination')}"
        details = (
            f"Operator: {self._schedule.get('operator_name')} | "
            f"Bus: {self._schedule.get('bus_number')} | "
            f"Date: {self._schedule.get('travel_date')} | "
            f"Departure: {self._schedule.get('departure_time')}"
        )
        prefix = "Modify booking - " if self._context.get('modification_mode') else ""
        self._details_label.configure(text=f"{prefix}{route} — {details}")

        # Load seats from DB
        schedule_id = self._schedule.get('schedule_id')
        try:
            self._seats = get_bus_seats(schedule_id, self._context.get('booking_id'))
        except Exception as e:
            CustomDialog.show_error("Error", f"Failed to load seats: {e}", parent=self.winfo_toplevel())
            self._seats = []

        # determine fare per seat from payment page default
        try:
            from ui.dashboard.pages.payment_page import PaymentPage
            self._fare_per_seat = getattr(PaymentPage, 'BASE_FARE_PER_SEAT', 0.0)
        except Exception:
            self._fare_per_seat = 0.0

        self._render_seat_grid()
        self._preselect_current_booking_seats()
        self._render_selected_chips()

    def _preselect_current_booking_seats(self):
        current_ids = set()
        for value in self._context.get('selected_seat_ids', []):
            try:
                current_ids.add(int(value))
            except (TypeError, ValueError):
                pass

        for seat in self._seats:
            sid = seat.get('seat_id')
            if sid in current_ids:
                self._selected_seat_ids.add(sid)
                seat_copy = dict(seat)
                seat_copy['gender'] = seat_copy.get('gender', 'Male')
                self._selected_seats[sid] = seat_copy
                btn = self._seat_buttons.get(sid)
                if btn:
                    btn.configure(fg_color=self.ACCENT)

    def _render_seat_grid(self):
        for w in self._seat_grid_frame.winfo_children():
            w.destroy()

        if not self._seats:
            ctk.CTkLabel(self._seat_grid_frame, text="No seat data available.", text_color=self.TEXT_MUTED).pack()
            return

        # Determine max row
        seat_map = {}
        max_row = 0
        for seat in self._seats:
            num_part = ''.join(ch for ch in seat['seat_number'] if ch.isdigit())
            letter_part = ''.join(ch for ch in seat['seat_number'] if ch.isalpha())
            try:
                row_num = int(num_part)
            except Exception:
                row_num = 0
            col_idx = self.SEAT_COL_MAP.get(letter_part, 0)
            max_row = max(max_row, row_num)
            seat_map.setdefault(row_num, {})[col_idx] = seat

        for r in range(1, max_row + 1):
            row_frame = ctk.CTkFrame(self._seat_grid_frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=2)
            for col in range(4):
                seat = seat_map.get(r, {}).get(col)
                if seat:
                    status = seat.get('status')
                    if status == 'Booked':
                        fg = '#E05555'
                        state = 'disabled'
                    elif status == 'Pending':
                        fg = '#F5A623'
                        state = 'disabled'
                    else:
                        fg = '#1DB954'
                        state = 'normal'

                    btn = ctk.CTkButton(
                        row_frame,
                        text=seat['seat_number'],
                        width=64,
                        height=42,
                        fg_color=fg,
                        hover_color=self.ACCENT,
                        text_color=self.TEXT_WHITE,
                        corner_radius=8,
                        command=(lambda s=seat: self._prompt_gender_then_select(s)) if state == 'normal' else None
                    )
                    btn.pack(side='left', padx=6)
                    # keep reference to update color/state later
                    self._seat_buttons[seat.get('seat_id')] = btn
                else:
                    spacer = ctk.CTkFrame(row_frame, fg_color='transparent', width=64, height=42)
                    spacer.pack(side='left', padx=6)

        self._update_selected_label()

    def _prompt_gender_then_select(self, seat):
        # If already selected, do nothing (deselect via chips)
        sid = seat.get('seat_id')
        if sid in self._selected_seat_ids:
            return

        # Create modal to choose gender/type before selecting seat
        top = ctk.CTkToplevel(self)
        top.title('Select Passenger Type')
        top.geometry('320x180')
        
        top.update_idletasks()
        app = self.winfo_toplevel()
        x = app.winfo_rootx() + (app.winfo_width() // 2) - 160
        y = app.winfo_rooty() + (app.winfo_height() // 2) - 90
        top.geometry(f"+{int(x)}+{int(y)}")
        
        top.transient(app)
        top.grab_set()
        top.focus_force()

        sel = ctk.StringVar(value='Male')

        lbl = ctk.CTkLabel(top, text='Select Passenger Type', text_color=self.TEXT_WHITE, font=ctk.CTkFont('Segoe UI', 12, 'bold'))
        lbl.pack(pady=(12, 6))

        opts = ctk.CTkFrame(top, fg_color='transparent')
        opts.pack(padx=16, pady=6)

        def choose(v):
            sel.set(v)
            # update visuals of buttons below
            for b in (male_btn, female_btn, other_btn):
                b.configure(fg_color=self.CARD_BG)
            # highlight selected
            if sel.get() == 'Male':
                male_btn.configure(fg_color=self.ACCENT)
            elif sel.get() == 'Female':
                female_btn.configure(fg_color=self.ACCENT)
            else:
                other_btn.configure(fg_color=self.ACCENT)

        male_btn = ctk.CTkButton(opts, text='Male', width=80, command=lambda: choose('Male'))
        male_btn.grid(row=0, column=0, padx=6)
        female_btn = ctk.CTkButton(opts, text='Female', width=80, command=lambda: choose('Female'))
        female_btn.grid(row=0, column=1, padx=6)
        other_btn = ctk.CTkButton(opts, text='Other', width=80, command=lambda: choose('Other'))
        other_btn.grid(row=0, column=2, padx=6)

        # default highlight
        male_btn.configure(fg_color=self.ACCENT)

        btn_row = ctk.CTkFrame(top, fg_color='transparent')
        btn_row.pack(fill='x', pady=(12, 8), padx=12)

        def on_confirm():
            # enforce max seats
            if len(self._selected_seat_ids) >= MAX_SEATS:
                CustomDialog.show_warning('Limit Reached', f'You can select up to {MAX_SEATS} seats only.', parent=top)
                return
            gender = sel.get()
            top.destroy()
            self._select_seat_with_gender(seat, gender)

        ctk.CTkButton(btn_row, text='Cancel', width=100, fg_color=self.CARD_BG, hover_color=self.ACCENT, command=top.destroy).pack(side='left')
        ctk.CTkButton(btn_row, text='Confirm', width=100, fg_color=self.ACCENT, hover_color=self.ACCENT, command=on_confirm).pack(side='right')

    def _select_seat_with_gender(self, seat, gender):
        # select seat and store gender
        sid = seat.get('seat_id')
        if sid in self._selected_seat_ids:
            return
        if len(self._selected_seat_ids) >= MAX_SEATS:
            CustomDialog.show_warning('Limit Reached', f'You can select up to {MAX_SEATS} seats only.', parent=self.winfo_toplevel())
            return

        self._selected_seat_ids.add(sid)
        seat_copy = dict(seat)
        seat_copy['gender'] = gender
        self._selected_seats[sid] = seat_copy
        btn = self._seat_buttons.get(sid)
        if btn:
            btn.configure(fg_color=self.ACCENT)

        self._update_selected_label()
        self._render_selected_chips()

    def _toggle_seat_selection(self, seat):
        sid = seat.get('seat_id')
        # Select / deselect logic with max cap
        if sid in self._selected_seat_ids:
            self._selected_seat_ids.remove(sid)
            self._selected_seats.pop(sid, None)
            # restore button color
            btn = self._seat_buttons.get(sid)
            if btn:
                btn.configure(fg_color='#1DB954')
        else:
            if len(self._selected_seat_ids) >= MAX_SEATS:
                CustomDialog.show_warning('Limit Reached', f'You can select up to {MAX_SEATS} seats only.', parent=self.winfo_toplevel())
                return
            self._selected_seat_ids.add(sid)
            self._selected_seats[sid] = seat
            # highlight selected
            btn = self._seat_buttons.get(sid)
            if btn:
                btn.configure(fg_color=self.ACCENT)

        # update UI
        self._update_selected_label()
        self._render_selected_chips()

    def _update_selected_label(self):
        count = len(self._selected_seat_ids)
        self._selected_label.configure(text=f"{count} seats selected")
        total = count * self._fare_per_seat
        self._lbl_fare.configure(text=f"Fare per seat: PKR {self._fare_per_seat:,.2f} | Total: PKR {total:,.2f}")

    def _render_selected_chips(self):
        # clear chips
        for w in self._chips_frame.winfo_children():
            w.destroy()

        for sid, seat in self._selected_seats.items():
            chip = ctk.CTkFrame(self._chips_frame, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
            chip.pack(side='left', padx=6, pady=4)
            ctk.CTkLabel(chip, text=f"[{seat.get('seat_number')}]", text_color=self.TEXT_WHITE).pack(side='left', padx=(8,4), pady=6)
            # remove button
            rem = ctk.CTkButton(chip, text='×', width=28, height=28, fg_color='#8B1A1A', hover_color='#6B1414', text_color=self.TEXT_WHITE, command=lambda s_id=sid: self._deselect_seat(s_id))
            rem.pack(side='left', padx=(0,8), pady=6)

        # also update fare label
        self._update_selected_label()

    def _deselect_seat(self, seat_id):
        if seat_id in self._selected_seat_ids:
            self._selected_seat_ids.remove(seat_id)
        self._selected_seats.pop(seat_id, None)
        # restore button color
        btn = self._seat_buttons.get(seat_id)
        if btn:
            btn.configure(fg_color='#1DB954')
        self._render_selected_chips()
        self._update_selected_label()

    def _on_back(self):
        if self._context and self._context.get('modification_mode') and self._mod_manager:
            self._mod_manager.pop()
        else:
            self._navigate("available_buses")

    def _on_continue(self):
        if not self._selected_seat_ids:
            CustomDialog.show_error("Selection Required", "Please select at least one seat to continue.", parent=self.winfo_toplevel())
            return
        seats = [self._selected_seats[sid] for sid in self._selected_seat_ids]
        ctx = dict(self._context) if self._context else {}
        ctx['schedule'] = self._schedule
        ctx['selected_seats'] = seats
        
        if self._mod_manager:
            self._mod_manager.push('passenger_details', ctx)
        else:
            self._navigate('passenger_details', ctx)

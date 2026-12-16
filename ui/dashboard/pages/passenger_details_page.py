import customtkinter as ctk
from services.passenger_service import create_passenger_record
from services.booking_service import create_booking_record, add_booking_seat, clear_booking_passengers, link_booking_passenger, add_booking_history
from services.passenger_availability_service import run_passenger_analysis
from ui.dashboard.pages.custom_dialog import CustomDialog
from utils.session_manager import get_current_user
import re


class PassengerDetailsPage(ctk.CTkFrame):

    BG = "#020B2D"
    CARD_BG = "#0A1628"
    CARD_BORDER = "#1A3A6B"
    ENTRY_BG = "#0D1F3C"
    ACCENT = "#1A6FDB"
    TEXT_WHITE = "#FFFFFF"
    TEXT_MUTED = "#8899AA"
    TEXT_LABEL = "#AABBCC"

    def __init__(self, parent, navigate_callback, mod_manager=None, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self._navigate = navigate_callback
        self._mod_manager = mod_manager
        self._context = None
        self._passenger_cards = []  # list of dicts with widgets per passenger
        self._gender_modal = None
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _build_ui(self):
        # Main container - grid-based, fully expandable
        main = ctk.CTkFrame(self, fg_color=self.BG)
        main.grid(row=0, column=0, sticky="nsew")
        main.grid_rowconfigure(1, weight=1)  # Content area expands
        main.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkFrame(main, fg_color='transparent')
        header.grid(row=0, column=0, sticky='ew', padx=28, pady=(28, 12))
        ctk.CTkLabel(header, text='Passenger Details', font=ctk.CTkFont('Segoe UI', 28, 'bold'), text_color=self.TEXT_WHITE).pack(anchor='w')

        # Scrollable content area (row=1, weight=1 so it expands)
        scroll = ctk.CTkScrollableFrame(main, fg_color=self.BG, scrollbar_button_color=self.CARD_BORDER, scrollbar_button_hover_color=self.ACCENT)
        scroll.grid(row=1, column=0, sticky='nsew', padx=28, pady=(0, 12))
        scroll.grid_columnconfigure(0, weight=1)

        # Forms container (will hold all passenger cards)
        self._forms_area = ctk.CTkFrame(scroll, fg_color='transparent')
        self._forms_area.grid(row=0, column=0, sticky='nsew', padx=0, pady=0)
        self._forms_area.grid_columnconfigure(0, weight=1)

        # Navigation buttons container (at bottom, outside scroll)
        btn_frame = ctk.CTkFrame(main, fg_color='transparent')
        btn_frame.grid(row=2, column=0, sticky='ew', padx=28, pady=(12, 28))
        btn_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(btn_frame, text='← Back', command=lambda: self._navigate('seat_selection'), fg_color=self.CARD_BG, hover_color=self.ACCENT, text_color=self.TEXT_LABEL).grid(row=0, column=0, sticky='w')

        ctk.CTkButton(btn_frame, text='Continue to Payment', command=self._on_continue, fg_color=self.ACCENT, hover_color=self.ACCENT, text_color=self.TEXT_WHITE).grid(row=0, column=1, sticky='e')

    def set_context(self, context: dict):
        self._context = context or {}
        # Build forms dynamically based on selected seats
        for w in self._forms_area.winfo_children():
            w.destroy()
        self._passenger_cards.clear()

        seats = self._context.get('selected_seats', [])
        if not seats:
            ctk.CTkLabel(self._forms_area, text='No seats selected.', text_color=self.TEXT_MUTED).grid(row=0, column=0, sticky='w', padx=12, pady=12)
            return

        existing_passengers = []
        if self._context.get('modification_mode') and self._context.get('booking_id'):
            from services.booking_service import get_booking_passengers
            existing_passengers = get_booking_passengers(self._context['booking_id'])

        for idx, seat in enumerate(seats):
            p_data = existing_passengers[idx] if idx < len(existing_passengers) else {}
            # Passenger card
            card = ctk.CTkFrame(self._forms_area, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
            card.grid(row=idx, column=0, sticky='ew', pady=12, padx=0)
            card.grid_columnconfigure(0, weight=1)

            # Card header
            ctk.CTkLabel(card, text=f'Passenger {idx + 1} — Seat {seat.get("seat_number")}', font=ctk.CTkFont('Segoe UI', 14, 'bold'), text_color=self.TEXT_WHITE).grid(row=0, column=0, sticky='w', padx=16, pady=(16, 12))

            # Form fields container - use grid for proper expansion
            form_frame = ctk.CTkFrame(card, fg_color='transparent')
            form_frame.grid(row=1, column=0, sticky='ew', padx=16, pady=(0, 16))
            form_frame.grid_columnconfigure(0, weight=1)

            # Full Name
            ctk.CTkLabel(form_frame, text='Full Name', font=ctk.CTkFont('Segoe UI', 12), text_color=self.TEXT_LABEL).grid(row=0, column=0, sticky='w', pady=(0, 4))
            name_entry = ctk.CTkEntry(form_frame, placeholder_text='Enter full name', fg_color=self.ENTRY_BG, text_color=self.TEXT_WHITE, height=50)
            if p_data.get('name'): name_entry.insert(0, p_data['name'])
            name_entry.grid(row=1, column=0, sticky='ew', pady=(0, 12))

            # CNIC
            ctk.CTkLabel(form_frame, text='CNIC (5-7-1 or 13 digits)', font=ctk.CTkFont('Segoe UI', 12), text_color=self.TEXT_LABEL).grid(row=2, column=0, sticky='w', pady=(0, 4))
            cnic_entry = ctk.CTkEntry(form_frame, placeholder_text='xxxxx-xxxxxxx-x or 13 digits', fg_color=self.ENTRY_BG, text_color=self.TEXT_WHITE, height=50)
            if p_data.get('cnic'): cnic_entry.insert(0, p_data['cnic'])
            cnic_entry.grid(row=3, column=0, sticky='ew', pady=(0, 12))

            # Phone Number
            ctk.CTkLabel(form_frame, text='Phone Number', font=ctk.CTkFont('Segoe UI', 12), text_color=self.TEXT_LABEL).grid(row=4, column=0, sticky='w', pady=(0, 4))
            phone_entry = ctk.CTkEntry(form_frame, placeholder_text='03XXXXXXXXX', fg_color=self.ENTRY_BG, text_color=self.TEXT_WHITE, height=50)
            if p_data.get('phone'): phone_entry.insert(0, p_data['phone'])
            phone_entry.grid(row=5, column=0, sticky='ew', pady=(0, 12))

            # Email
            ctk.CTkLabel(form_frame, text='Email Address', font=ctk.CTkFont('Segoe UI', 12), text_color=self.TEXT_LABEL).grid(row=6, column=0, sticky='w', pady=(0, 4))
            email_entry = ctk.CTkEntry(form_frame, placeholder_text='example@email.com', fg_color=self.ENTRY_BG, text_color=self.TEXT_WHITE, height=50)
            if p_data.get('email'): email_entry.insert(0, p_data['email'])
            email_entry.grid(row=7, column=0, sticky='ew', pady=(0, 12))

            # Gender
            ctk.CTkLabel(form_frame, text='Passenger Type', font=ctk.CTkFont('Segoe UI', 12), text_color=self.TEXT_LABEL).grid(row=8, column=0, sticky='w', pady=(0, 4))
            gender_val = p_data.get('gender') or seat.get('gender', 'Male')
            gender_var = ctk.StringVar(value=gender_val)
            gender_btn = ctk.CTkButton(form_frame, textvariable=gender_var, width=140, height=50, fg_color=self.CARD_BG, hover_color=self.ACCENT, text_color=self.TEXT_WHITE, border_width=1, border_color=self.CARD_BORDER, command=lambda v=gender_var: self._open_gender_modal(v))
            gender_btn.grid(row=9, column=0, sticky='w', pady=(0, 0))

            # Store card widgets
            self._passenger_cards.append({
                'seat': seat,
                'name': name_entry,
                'cnic': cnic_entry,
                'phone': phone_entry,
                'email': email_entry,
                'gender_var': gender_var,
                'frame': card
            })

    def _open_gender_modal(self, var):
        # Create a small modal with explicit choices (no messageboxes)
        if self._gender_modal and self._gender_modal.winfo_exists():
            self._gender_modal.destroy()

        top = ctk.CTkToplevel(self)
        self._gender_modal = top
        top.title('Select Gender')
        top.geometry('240x140')
        
        top.update_idletasks()
        app = self.winfo_toplevel()
        x = app.winfo_rootx() + (app.winfo_width() // 2) - 120
        y = app.winfo_rooty() + (app.winfo_height() // 2) - 70
        top.geometry(f"+{int(x)}+{int(y)}")
        
        top.transient(app)
        top.grab_set()
        top.focus_force()

        def choose(v):
            var.set(v)
            top.destroy()
            
        top.bind('<Return>', lambda e: choose(var.get()))

        ctk.CTkButton(top, text='Male', command=lambda: choose('Male'), fg_color=self.CARD_BG, hover_color=self.ACCENT, text_color=self.TEXT_WHITE).pack(fill='x', padx=12, pady=6)
        ctk.CTkButton(top, text='Female', command=lambda: choose('Female'), fg_color=self.CARD_BG, hover_color=self.ACCENT, text_color=self.TEXT_WHITE).pack(fill='x', padx=12, pady=6)
        ctk.CTkButton(top, text='Other', command=lambda: choose('Other'), fg_color=self.CARD_BG, hover_color=self.ACCENT, text_color=self.TEXT_WHITE).pack(fill='x', padx=12, pady=6)

    def _on_continue(self):
        # 1. Validation only!
        passengers_data = []
        for idx, card in enumerate(self._passenger_cards, start=1):
            name = card['name'].get().strip()
            cnic = card['cnic'].get().strip()
            phone = card['phone'].get().strip()
            email = card['email'].get().strip()
            gender = card['gender_var'].get().strip()

            # required fields
            if not name or not cnic or not phone or not email:
                CustomDialog.show_error('Validation Error', f'All fields are required for Passenger {idx}.', parent=self.winfo_toplevel())
                return

            # CNIC validation: accept 13 digits or 5-7-1 with dashes
            if not (re.match(r'^\d{13}$', cnic) or re.match(r'^\d{5}-\d{7}-\d{1}$', cnic)):
                CustomDialog.show_error('Validation Error', f'Invalid CNIC format for Passenger {idx}. Use xxxxx-xxxxxxx-x or 13 digits.', parent=self.winfo_toplevel())
                return

            # Pakistani phone validation
            if not (re.match(r'^03\d{9}$', phone) or re.match(r'^\+92\s?3\d{9}$', phone)):
                CustomDialog.show_error('Validation Error', f'Invalid Pakistani phone for Passenger {idx}.', parent=self.winfo_toplevel())
                return

            # simple email check
            if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
                CustomDialog.show_error('Validation Error', f'Invalid email for Passenger {idx}.', parent=self.winfo_toplevel())
                return

            passengers_data.append({
                'seat_id': card['seat'].get('seat_id'),
                'seat_number': card['seat'].get('seat_number'),
                'name': name,
                'cnic': cnic,
                'phone': phone,
                'email': email,
                'gender': gender
            })

        app = self.winfo_toplevel()
        schedule = self._context.get('schedule', {})
        num_seats = len(passengers_data)
        
        def do_analyze_and_book():
            # 2. Save passengers to DB
            passengers = []
            for idx, pdata in enumerate(passengers_data, start=1):
                try:
                    pid = create_passenger_record(cnic=pdata['cnic'], gender=pdata['gender'], email=pdata['email'], phone=pdata['phone'], dateofbirth=None, address=None, name=pdata['name'])
                except Exception as e:
                    CustomDialog.show_error('Error', f'Failed to save passenger {idx}: {e}', parent=app)
                    return
                pdata['passenger_id'] = pid
                passengers.append(pdata)

            # 3. Analyze Risk
            user = get_current_user()
            if user and 'user_id' in user:
                try:
                    for p in passengers:
                        analysis = run_passenger_analysis(user['user_id'], p['cnic'], schedule, 1)

                        if analysis.decision.value == "BLOCK":
                            CustomDialog.show_error("Booking Blocked", f"Booking for passenger {p['name']} cannot be completed.\n\nReason: {analysis.reason}\nRisk Score: {analysis.risk_score}/100", parent=app)
                            return
                        elif analysis.decision.value == "WARNING":
                            msg = f"Notice for passenger {p['name']}: {analysis.reason}\n\nRisk Score: {analysis.risk_score}/100\n\nDo you want to proceed anyway?"
                            if not CustomDialog.show_confirm("Booking Warning", msg, parent=app):
                                return
                except Exception as e:
                    print(f"Analyzer Integration Error: {e}")
            
            if self._context.get('modification_mode'):
                self._execute_modification(passengers, schedule, num_seats)
            else:
                self._execute_booking_creation(passengers, schedule, num_seats)
            
        app.show_loading("Please wait...", "Confirming passenger details...")
        app.complete_loading(do_analyze_and_book)

    def _execute_booking_creation(self, passengers, schedule, num_seats):
        app = self.winfo_toplevel()
        # Use BASE_FARE_PER_SEAT from payment page (1200.00 PKR per seat)
        from ui.dashboard.pages.payment_page import PaymentPage
        fare_per_seat = getattr(PaymentPage, 'BASE_FARE_PER_SEAT', 1200.00)
        total_fare = num_seats * fare_per_seat

        try:
            bookingid = create_booking_record(
                scheduleid=schedule.get('schedule_id'),
                fare=total_fare,
                finalamount=total_fare,
                bookingstatus='PENDING',
                paymentstatus='Unpaid'
            )
            # Attach seats to booking
            clear_booking_passengers(bookingid)
            for p in passengers:
                add_booking_seat(bookingid, p['seat_id'])
                link_booking_passenger(bookingid, p['passenger_id'])
            
            # Record history
            add_booking_history(bookingid, 'Booking Created', None, f'Created with {num_seats} passengers')

            CustomDialog.show_info("Booking Pending", "Your booking has been created and temporarily reserved.\n\nPlease complete payment to confirm your booking.", parent=app)
            ctx = self._context or {}
            ctx['passengers'] = passengers
            ctx['selected_seat_ids'] = [p['seat_id'] for p in passengers]
            ctx['booking_id'] = bookingid
            ctx['trigger_refresh'] = True
            self._navigate('payment', ctx)
            
        except Exception as e:
            CustomDialog.show_error('Error', f'Failed to create booking: {e}', parent=app)

    def _execute_modification(self, passengers, schedule, num_seats):
        app = self.winfo_toplevel()
        try:
            from services.booking_service import apply_booking_modification, get_modification_quote
            from ui.dashboard.pages.payment_page import PaymentPage
            fare_per_seat = getattr(PaymentPage, 'BASE_FARE_PER_SEAT', 1200.00)

            booking_id = self._context.get('booking_id')
            selected_ids = [p['seat_id'] for p in passengers]
            passenger_ids = [p['passenger_id'] for p in passengers]

            quote = get_modification_quote(booking_id, selected_ids, fare_per_seat)
            
            if quote['additional_payment'] > 0:
                ctx = dict(self._context)
                ctx.update({
                    'existing_booking': True,
                    'modification_payment': True,
                    'modification': {
                        'new_schedule_id': schedule.get('schedule_id'),
                        'selected_seat_ids': selected_ids,
                        'new_passenger_ids': passenger_ids,
                        'fare_per_seat': fare_per_seat,
                    },
                    'passengers': passengers,
                    'selected_seat_ids': selected_ids,
                    'fare': quote['additional_payment'],
                })
                
                if hasattr(self, '_mod_manager') and self._mod_manager:
                    self._mod_manager.push('payment', ctx)
                else:
                    self._navigate('payment', ctx)
                return

            apply_booking_modification(booking_id, schedule.get('schedule_id'), selected_ids, passenger_ids, fare_per_seat)

            if quote['refund_amount'] > 0:
                CustomDialog.show_success('Booking Modified', f"Booking modified. Refund credited: PKR {quote['refund_amount']:,.2f}", parent=app)
            else:
                CustomDialog.show_success("Booking Modified", "Your booking has been modified successfully.", parent=app)
                
            if hasattr(self, '_mod_manager') and self._mod_manager:
                self._mod_manager.clear()
            self._navigate('booking_details', {'booking_id': booking_id, 'trigger_refresh': True})

        except Exception as e:
            CustomDialog.show_error('Modification Error', f'Unable to modify booking: {e}', parent=app)

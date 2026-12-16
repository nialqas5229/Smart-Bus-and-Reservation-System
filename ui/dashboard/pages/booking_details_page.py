import os
from datetime import date, datetime, timedelta, time
from tkinter import filedialog

import customtkinter as ctk

from services.booking_service import cancel_booking_record, get_booking_details, get_cancellation_quote
from services.pdf_service import generate_ticket_pdf_for_booking
from ui.dashboard.pages.custom_dialog import CustomDialog


class BookingDetailsPage(ctk.CTkFrame):
    BG = "#020B2D"
    CARD_BG = "#0A1628"
    CARD_BORDER = "#1A3A6B"
    ENTRY_BG = "#0D1F3C"
    ACCENT = "#1A6FDB"
    ACCENT_HOVER = "#1558B0"
    GREEN = "#1DB954"
    RED = "#E05555"
    TEXT_WHITE = "#FFFFFF"
    TEXT_MUTED = "#8899AA"
    TEXT_LABEL = "#AABBCC"

    def __init__(self, parent, navigate_callback, mod_manager=None, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self._navigate = navigate_callback
        self._mod_manager = mod_manager
        self._booking = None
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    def _build_ui(self):
        self._scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=self.BG,
            scrollbar_button_color=self.CARD_BORDER,
            scrollbar_button_hover_color=self.ACCENT,
        )
        self._scroll.grid(row=0, column=0, sticky="nsew")
        self._scroll.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self._scroll, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 12))
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            header,
            text="< Back",
            width=110,
            height=36,
            fg_color=self.CARD_BG,
            hover_color=self.ACCENT,
            text_color=self.TEXT_LABEL,
            corner_radius=8,
            border_width=1,
            border_color=self.CARD_BORDER,
            command=lambda: self._navigate("bookings", {"tab": "all"}),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            text="Booking Details",
            font=ctk.CTkFont("Segoe UI", 28, "bold"),
            text_color=self.TEXT_WHITE,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(18, 0))

        self._info_card = ctk.CTkFrame(
            self._scroll,
            fg_color=self.CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=self.CARD_BORDER,
        )
        self._info_card.grid(row=1, column=0, sticky="ew", padx=28, pady=(12, 16))
        self._info_card.grid_columnconfigure((0, 1), weight=1)

        self._actions = ctk.CTkFrame(self._scroll, fg_color="transparent")
        self._actions.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 28))

    def set_context(self, context):
        booking_id = (context or {}).get("booking_id")
        if not booking_id:
            self._booking = None
        else:
            try:
                self._booking = get_booking_details(booking_id)
            except Exception as exc:
                self._booking = None
                CustomDialog.show_error("Error", f"Unable to load booking details: {exc}", parent=self.winfo_toplevel())

        self._render()

    def _render(self):
        for child in self._info_card.winfo_children():
            child.destroy()
        for child in self._actions.winfo_children():
            child.destroy()

        if not self._booking:
            ctk.CTkLabel(
                self._info_card,
                text="Booking information is not available.",
                text_color=self.TEXT_MUTED,
            ).grid(row=0, column=0, sticky="w", padx=18, pady=18)
            return

        booking = self._booking
        route = f"{self._value('source')} to {self._value('destination')}"
        fields = [
            ("Booking ID", f"#{self._value('booking_id')}"),
            ("Booking Status", self._value("bookingstatus")),
            ("Booking Date", self._format_value(booking.get("bookingdate"))),
            ("Passenger Name(s)", self._value("passenger_names")),
            ("CNIC(s)", self._value("passenger_cnics")),
            ("Phone Number(s)", self._value("passenger_phones")),
            ("Route", route),
            ("Source", self._value("source")),
            ("Destination", self._value("destination")),
            ("Operator", self._value("operator_name")),
            ("Bus Number", self._value("bus_number")),
            ("Bus Type", self._value("bus_type")),
            ("Seat Number(s)", self._value("seat_numbers")),
            ("Travel Date", self._format_value(booking.get("travel_date"))),
            ("Departure Time", self._format_value(booking.get("departure_time"))),
            ("Arrival Time", self._format_value(booking.get("arrival_time"))),
            ("Total Fare", f"PKR {float(booking.get('finalamount') or 0):,.2f}"),
            ("Payment Status", self._value("paymentstatus")),
        ]

        for index, (label, value) in enumerate(fields):
            self._build_field(self._info_card, index // 2, index % 2, label, value)

        self._render_actions()

    def _build_field(self, parent, row, column, label, value):
        frame = ctk.CTkFrame(parent, fg_color=self.ENTRY_BG, corner_radius=8)
        frame.grid(row=row, column=column, sticky="ew", padx=12, pady=8)
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frame,
            text=label,
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_LABEL,
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 2))
        ctk.CTkLabel(
            frame,
            text=str(value or "N/A"),
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_WHITE,
            wraplength=420,
            justify="left",
        ).grid(row=1, column=0, sticky="w", padx=12, pady=(0, 10))

    def _render_actions(self):
        status = str(self._booking.get("bookingstatus") or "").upper()
        upcoming = self._is_upcoming()
        buttons = []

        managed_status = status in ("CONFIRMED", "MODIFIED")
        downloadable_status = status in ("CONFIRMED", "MODIFIED", "COMPLETED")

        if status == "PENDING":
            buttons = [
                ("Confirm Payment", self.ACCENT, self._confirm_payment),
                ("Cancel Booking", self.RED, self._cancel_booking),
            ]
        elif managed_status and upcoming:
            buttons = [
                ("Modify Booking", self.ACCENT, self._modify_booking),
                ("Cancel Booking", self.RED, self._cancel_booking),
                ("Download Ticket PDF", self.GREEN, self._download_pdf),
            ]
        elif downloadable_status:
            buttons = [("Download Ticket PDF", self.GREEN, self._download_pdf)]

        for index, (text, color, command) in enumerate(buttons):
            ctk.CTkButton(
                self._actions,
                text=text,
                height=40,
                width=150,
                fg_color=color,
                hover_color=color,
                text_color=self.TEXT_WHITE,
                corner_radius=8,
                command=command,
            ).grid(row=0, column=index, sticky="w", padx=(0, 10))

    def _confirm_payment(self):
        self._navigate("payment", self._payment_context())

    def _modify_booking(self):
        if self._mod_manager:
            self._mod_manager.clear()
            self._mod_manager.push("booking_details", {"booking_id": self._booking.get("booking_id")})
            self._mod_manager.push("booking_modification", {"booking_id": self._booking.get("booking_id")})
        else:
            self._navigate("booking_modification", {"booking_id": self._booking.get("booking_id")})

    def _cancel_booking(self):
        booking_id = self._booking.get("booking_id")
        try:
            quote = get_cancellation_quote(booking_id)
        except Exception as exc:
            CustomDialog.show_error("Cancellation Error", f"Unable to prepare cancellation: {exc}", parent=self.winfo_toplevel())
            return

        dialog = ctk.CTkToplevel(self)
        dialog.title("Cancel Booking")
        dialog.geometry("400x280")
        
        dialog.update_idletasks()
        app = self.winfo_toplevel()
        x = app.winfo_rootx() + (app.winfo_width() // 2) - 200
        y = app.winfo_rooty() + (app.winfo_height() // 2) - 140
        dialog.geometry(f"+{int(x)}+{int(y)}")
        
        dialog.transient(app)
        dialog.grab_set()
        dialog.focus_force()

        ctk.CTkLabel(
            dialog,
            text="Cancel Booking",
            font=ctk.CTkFont("Segoe UI", 18, "bold"),
            text_color=self.TEXT_WHITE,
        ).pack(anchor="w", padx=18, pady=(18, 10))
        ctk.CTkLabel(
            dialog,
            text=(
                f"Booking Amount: PKR {quote['booking_amount']:,.2f}\n"
                f"Cancellation Fee: PKR {quote['cancellation_fee']:,.2f}\n"
                f"Refund: PKR {quote['refund_amount']:,.2f}"
            ),
            justify="left",
            text_color=self.TEXT_LABEL,
        ).pack(anchor="w", padx=18, pady=(0, 18))

        actions = ctk.CTkFrame(dialog, fg_color="transparent")
        actions.pack(fill="x", padx=18, pady=(10, 18))

        def confirm():
            dialog.destroy()
            self.winfo_toplevel().show_loading("Cancelling Booking...")
            self.after(100, execute_cancel)
            
        def execute_cancel():
            try:
                cancel_booking_record(booking_id)
                def success():
                    CustomDialog.show_success("Booking Cancelled", "Your booking has been cancelled.", parent=self.winfo_toplevel())
                    self._navigate("bookings", {"tab": "cancelled"})
                self.winfo_toplevel().complete_loading(success)
            except Exception as exc:
                def error():
                    CustomDialog.show_error("Cancellation Error", f"Unable to cancel booking: {exc}", parent=self.winfo_toplevel())
                self.winfo_toplevel().complete_loading(error)

        ctk.CTkButton(actions, text="Back", fg_color=self.CARD_BG, hover_color=self.ACCENT, text_color=self.TEXT_LABEL, command=dialog.destroy).pack(side="left")
        ctk.CTkButton(actions, text="Confirm Cancellation", fg_color=self.RED, hover_color=self.RED, text_color=self.TEXT_WHITE, command=confirm).pack(side="right")

    def _download_pdf(self):
        booking_id = self._booking.get("booking_id")
        path = filedialog.asksaveasfilename(
            title="Save ticket PDF",
            defaultextension=".pdf",
            initialfile=f"ticket_{booking_id}.pdf",
            filetypes=[("PDF files", "*.pdf")],
        )
        if not path:
            return

        self.winfo_toplevel().show_loading("Generating PDF...")
        self.after(100, lambda: self._execute_pdf_generation(booking_id, path))

    def _execute_pdf_generation(self, booking_id, path):
        try:
            generate_ticket_pdf_for_booking(booking_id, path)
            def success():
                CustomDialog.show_success("PDF Saved", "Ticket downloaded successfully.", parent=self.winfo_toplevel())
                folder = os.path.dirname(path)
                if folder:
                    os.startfile(folder)
            self.winfo_toplevel().complete_loading(success)
        except Exception as exc:
            def error():
                CustomDialog.show_error("PDF Error", f"Unable to generate ticket PDF: {exc}", parent=self.winfo_toplevel())
            self.winfo_toplevel().complete_loading(error)

    def _payment_context(self):
        seat_ids = [
            int(value.strip())
            for value in str(self._booking.get("seat_ids") or "").split(",")
            if value.strip().isdigit()
        ]
        return {
            "booking_id": self._booking.get("booking_id"),
            "existing_booking": True,
            "selected_seat_ids": seat_ids,
            "fare": float(self._booking.get("finalamount") or 0),
            "schedule": {
                "schedule_id": self._booking.get("schedule_id"),
                "source": self._booking.get("source"),
                "destination": self._booking.get("destination"),
                "operator_name": self._booking.get("operator_name"),
                "bus_number": self._booking.get("bus_number"),
                "bus_type": self._booking.get("bus_type"),
                "travel_date": self._booking.get("travel_date"),
                "departure_time": self._booking.get("departure_time"),
                "arrival_time": self._booking.get("arrival_time"),
            },
        }

    def _is_upcoming(self):
        travel_date = self._booking.get("travel_date")
        departure_time = self._booking.get("departure_time")
        
        if not travel_date or not departure_time:
            return False
            
        if isinstance(travel_date, datetime):
            travel_date = travel_date.date()
        elif not isinstance(travel_date, date):
            try:
                travel_date = datetime.strptime(str(travel_date), "%Y-%m-%d").date()
            except ValueError:
                return False
                
        if isinstance(departure_time, str):
            try:
                time_format = "%H:%M:%S" if len(departure_time) == 8 else "%H:%M"
                departure_time = datetime.strptime(departure_time, time_format).time()
            except ValueError:
                return False
                
        try:
            departure_datetime = datetime.combine(travel_date, departure_time)
            # Lock modifications/cancellations 1 hour before departure
            return departure_datetime > datetime.now() + timedelta(hours=1)
        except Exception:
            return False

    def _value(self, key):
        value = self._booking.get(key)
        return value if value not in (None, "") else "N/A"

    def _format_value(self, value):
        if value in (None, ""):
            return "N/A"
        return str(value)

import customtkinter as ctk
from tkinter import messagebox

from validators.auth_validator import validate_signup_form
from services.auth_service import register_user


class SignupPage(ctk.CTkFrame):
    # ── Colour palette (identical to LoginPage) ───────────────────────
    BG_OUTER      = "#020B2D"
    BG_CARD       = "#0A1628"
    CARD_BORDER   = "#1A3A6B"
    ACCENT        = "#1A6FDB"
    ACCENT_HOVER  = "#1558B0"
    SECONDARY_BG  = "#0D1F3C"
    SEC_HOVER     = "#142848"
    TEXT_WHITE    = "#FFFFFF"
    TEXT_MUTED    = "#8899AA"
    TEXT_LABEL    = "#AABBCC"
    TEXT_LINK     = "#4A9EFF"
    ENTRY_BG      = "#0D1F3C"
    ENTRY_BORDER  = "#1A3A6B"
    ENTRY_TEXT    = "#FFFFFF"
    PLACEHOLDER   = "#4A6A8A"
    ICON_BG       = "#0D2A5A"
    ICON_BORDER   = "#1A6FDB"

    def __init__(self, parent, switch_to_login_callback, **kwargs):
        super().__init__(parent, fg_color=self.BG_OUTER, **kwargs)
        self._switch_to_login   = switch_to_login_callback
        self._show_password     = False
        self._show_confirm      = False
        self._build_ui()

    # ──────────────────────────────────────────────────────────────────
    #  UI Construction
    # ──────────────────────────────────────────────────────────────────
    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Scrollable outer so the form never gets clipped on small screens
        self._scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=self.BG_OUTER,
            scrollbar_button_color=self.CARD_BORDER,
            scrollbar_button_hover_color=self.ACCENT
        )
        self._scroll.grid(row=0, column=0, sticky="nsew")
        self._scroll.grid_columnconfigure(0, weight=1)

        # Centre wrapper – limits card width and centres it
        wrapper = ctk.CTkFrame(self._scroll, fg_color=self.BG_OUTER)
        wrapper.grid(row=0, column=0, sticky="ew")
        wrapper.grid_columnconfigure(0, weight=1)
        wrapper.grid_columnconfigure(1, weight=0)
        wrapper.grid_columnconfigure(2, weight=1)

        center = ctk.CTkFrame(wrapper, fg_color=self.BG_OUTER)
        center.grid(row=0, column=1, sticky="n")
        center.grid_columnconfigure(0, weight=1)

        self._build_card(center)
        self._build_footer(center)

    # ── Card ──────────────────────────────────────────────────────────
    def _build_card(self, parent):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.BG_CARD,
            corner_radius=16,
            border_width=1,
            border_color=self.CARD_BORDER,
            width=520
        )
        card.grid(row=0, column=0, padx=0, pady=(40, 0))
        card.grid_columnconfigure(0, weight=1)
        card.grid_propagate(True)

        inner = ctk.CTkFrame(card, fg_color=self.BG_CARD)
        inner.grid(row=0, column=0, padx=44, pady=(36, 36), sticky="ew")
        inner.grid_columnconfigure(0, weight=1)

        row = 0

        # ── Avatar icon ───────────────────────────────────────────────
        icon_outer = ctk.CTkFrame(
            inner,
            width=50, height=50,
            fg_color=self.ICON_BG,
            corner_radius=32,
            border_width=2,
            border_color=self.ICON_BORDER
        )
        icon_outer.grid(row=row, column=0, pady=(0, 10))
        icon_outer.grid_propagate(False)
        icon_outer.grid_rowconfigure(0, weight=1)
        icon_outer.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            icon_outer,
            text="👤+",
            font=ctk.CTkFont("Segoe UI", 22),
            text_color=self.TEXT_WHITE
        ).grid(row=0, column=0)
        row += 1

        # ── Title ─────────────────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="CREATE ACCOUNT",
            font=ctk.CTkFont("Segoe UI", 20, "bold"),
            text_color=self.TEXT_WHITE
        ).grid(row=row, column=0, pady=(0, 4))
        row += 1

        # ── Subtitle ──────────────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="Join Smart Bus Ticket Reservation System",
            font=ctk.CTkFont("Segoe UI", 12),
            text_color=self.TEXT_MUTED
        ).grid(row=row, column=0, pady=(0, 4))
        row += 1

        # ── Divider dot ───────────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="─────────────  •  ─────────────",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.CARD_BORDER
        ).grid(row=row, column=0, pady=(0, 18))
        row += 1

        # ── Full Name ─────────────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="  👤   Full Name",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_LABEL,
            anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=(0, 4))
        row += 1

        self.name_entry = ctk.CTkEntry(
            inner,
            placeholder_text="Enter your full name",
            placeholder_text_color=self.PLACEHOLDER,
            fg_color=self.ENTRY_BG,
            border_color=self.ENTRY_BORDER,
            text_color=self.ENTRY_TEXT,
            font=ctk.CTkFont("Segoe UI", 13),
            height=44,
            corner_radius=8
        )
        self.name_entry.grid(row=row, column=0, sticky="ew", pady=(0, 14))
        row += 1

        # ── Email Address ─────────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="  ✉   Email Address",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_LABEL,
            anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=(0, 4))
        row += 1

        self.email_entry = ctk.CTkEntry(
            inner,
            placeholder_text="Enter your email address",
            placeholder_text_color=self.PLACEHOLDER,
            fg_color=self.ENTRY_BG,
            border_color=self.ENTRY_BORDER,
            text_color=self.ENTRY_TEXT,
            font=ctk.CTkFont("Segoe UI", 13),
            height=44,
            corner_radius=8
        )
        self.email_entry.grid(row=row, column=0, sticky="ew", pady=(0, 14))
        row += 1

        # ── Username ──────────────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="  👤   Username",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_LABEL,
            anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=(0, 4))
        row += 1

        self.username_entry = ctk.CTkEntry(
            inner,
            placeholder_text="Enter your username",
            placeholder_text_color=self.PLACEHOLDER,
            fg_color=self.ENTRY_BG,
            border_color=self.ENTRY_BORDER,
            text_color=self.ENTRY_TEXT,
            font=ctk.CTkFont("Segoe UI", 13),
            height=44,
            corner_radius=8
        )
        self.username_entry.grid(row=row, column=0, sticky="ew", pady=(0, 14))
        row += 1

        # ── Password ──────────────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="  🔒   Password",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_LABEL,
            anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=(0, 4))
        row += 1

        self.password_entry, _ = self._make_password_row(
            inner, row, "Enter your password", "_show_password",
            self._toggle_password
        )
        row += 1

        # ── Confirm Password ──────────────────────────────────────────
        ctk.CTkLabel(
            inner,
            text="  🔒   Confirm Password",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=self.TEXT_LABEL,
            anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=(0, 4))
        row += 1

        self.confirm_entry, _ = self._make_password_row(
            inner, row, "Confirm your password", "_show_confirm",
            self._toggle_confirm
        )
        row += 1

        # ── Terms & Conditions ────────────────────────────────────────
        terms_row = ctk.CTkFrame(inner, fg_color=self.BG_CARD)
        terms_row.grid(row=row, column=0, sticky="w", pady=(6, 18))

        self.terms_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            terms_row,
            text="",
            variable=self.terms_var,
            width=24,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            border_color=self.CARD_BORDER,
            checkmark_color=self.TEXT_WHITE
        ).pack(side="left")

        ctk.CTkLabel(
            terms_row,
            text="I accept the ",
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=self.TEXT_LABEL
        ).pack(side="left")

        ctk.CTkLabel(
            terms_row,
            text="Terms & Conditions",
            font=ctk.CTkFont("Segoe UI", 13, weight="normal", underline=True),
            text_color=self.TEXT_LINK
        ).pack(side="left")
        row += 1

        # ── CREATE ACCOUNT button ─────────────────────────────────────
        ctk.CTkButton(
            inner,
            text="  👤+   CREATE ACCOUNT",
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            height=48,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            command=self._on_create_account
        ).grid(row=row, column=0, sticky="ew", pady=(0, 10))
        row += 1

        # ── GO TO LOGIN button ────────────────────────────────────────
        ctk.CTkButton(
            inner,
            text="  ➤   GO TO LOGIN",
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            height=48,
            fg_color=self.SECONDARY_BG,
            hover_color=self.SEC_HOVER,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            border_width=1,
            border_color=self.CARD_BORDER,
            command=self._switch_to_login
        ).grid(row=row, column=0, sticky="ew")

    # ── Footer ────────────────────────────────────────────────────────
    def _build_footer(self, parent):
        footer = ctk.CTkFrame(parent, fg_color=self.BG_OUTER)
        footer.grid(row=1, column=0, pady=(14, 30))
        footer.grid_columnconfigure(0, weight=1)
        footer.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            footer,
            text="Version 1.0.0",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_MUTED
        ).grid(row=0, column=0, sticky="w", padx=(10, 40))

        dev_row = ctk.CTkFrame(footer, fg_color=self.BG_OUTER)
        dev_row.grid(row=0, column=1, sticky="e", padx=(40, 10))

        ctk.CTkLabel(
            dev_row,
            text="Developed by ",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_MUTED
        ).pack(side="left")

        ctk.CTkLabel(
            dev_row,
            text="Muhammad Saqlain",
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            text_color=self.TEXT_LINK
        ).pack(side="left")

    # ──────────────────────────────────────────────────────────────────
    #  Helpers
    # ──────────────────────────────────────────────────────────────────
    def _make_password_row(self, parent, grid_row,
                           placeholder, show_attr, toggle_cmd):
        """
        Build a password entry with an eye-toggle button.
        Returns (entry_widget, frame_widget).
        """
        frame = ctk.CTkFrame(
            parent,
            fg_color=self.ENTRY_BG,
            corner_radius=8,
            border_width=2,
            border_color=self.ENTRY_BORDER
        )
        frame.grid(row=grid_row, column=0, sticky="ew", pady=(0, 14))
        frame.grid_columnconfigure(0, weight=1)

        entry = ctk.CTkEntry(
            frame,
            placeholder_text=placeholder,
            placeholder_text_color=self.PLACEHOLDER,
            fg_color=self.ENTRY_BG,
            border_width=0,
            text_color=self.ENTRY_TEXT,
            font=ctk.CTkFont("Segoe UI", 13),
            height=40,
            corner_radius=8,
            show="•"
        )
        entry.grid(row=0, column=0, sticky="ew", padx=(4, 0))

        ctk.CTkButton(
            frame,
            text="👁",
            width=40, height=40,
            fg_color=self.ENTRY_BG,
            hover_color=self.SECONDARY_BG,
            text_color=self.TEXT_MUTED,
            font=ctk.CTkFont("Segoe UI", 16),
            corner_radius=8,
            command=toggle_cmd
        ).grid(row=0, column=1, padx=(0, 2))

        return entry, frame

    # ──────────────────────────────────────────────────────────────────
    #  Event Handlers
    # ──────────────────────────────────────────────────────────────────
    def _toggle_password(self):
        self._show_password = not self._show_password
        self.password_entry.configure(
            show="" if self._show_password else "•"
        )

    def _toggle_confirm(self):
        self._show_confirm = not self._show_confirm
        self.confirm_entry.configure(
            show="" if self._show_confirm else "•"
        )

    def _on_create_account(self):
        """Validate all fields sequentially, then register."""
        name     = self.name_entry.get()
        email    = self.email_entry.get()
        username = self.username_entry.get()
        password = self.password_entry.get()
        confirm  = self.confirm_entry.get()
        terms    = self.terms_var.get()

        # ── Sequential validation ─────────────────────────────────────
        valid, message = validate_signup_form(
            name, email, username, password, confirm, terms
        )
        if not valid:
            messagebox.showerror("Validation Error", message)
            return

        self.winfo_toplevel().show_loading("Creating Account...", "Please wait while we set up your profile.")
        self.after(100, lambda: self._process_signup(name, email, username, password))
        
    def _process_signup(self, name, email, username, password):
        success, message = register_user(name, email, username, password)
        def on_complete():
            if success:
                messagebox.showinfo("Success", message)
                self._clear_form()
                self._switch_to_login()
            else:
                messagebox.showerror("Registration Failed", message)
        self.winfo_toplevel().complete_loading(on_complete)

    def _clear_form(self):
        """Reset all fields after successful registration."""
        self.name_entry.delete(0, "end")
        self.email_entry.delete(0, "end")
        self.username_entry.delete(0, "end")
        self.password_entry.delete(0, "end")
        self.confirm_entry.delete(0, "end")
        self.terms_var.set(False)
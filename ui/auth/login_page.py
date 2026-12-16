import customtkinter as ctk
from tkinter import messagebox

from validators.auth_validator import validate_login_form
from services.auth_service     import login_user


class LoginPage(ctk.CTkFrame):

    # ── Colour palette (identical to SignupPage) ───────────────────────
    BG_OUTER      = "#020B2D"
    BG_CARD       = "#0A1628"
    CARD_BORDER   = "#1A3A6B"
    ACCENT        = "#1A6FDB"
    ACCENT_HOVER  = "#1558B0"
    EXIT_BG       = "#1A0A0A"
    EXIT_BORDER   = "#8B1A1A"
    EXIT_HOVER    = "#6B1414"
    EXIT_FG       = "#E05555"
    SECONDARY_BG  = "#0D1F3C"
    SEC_HOVER     = "#142848"
    TEXT_WHITE    = "#FFFFFF"
    TEXT_MUTED    = "#8899AA"
    TEXT_LABEL    = "#AABBCC"
    ENTRY_BG      = "#0D1F3C"
    ENTRY_BORDER  = "#1A3A6B"
    ENTRY_TEXT    = "#FFFFFF"
    PLACEHOLDER   = "#4A6A8A"

    def __init__(self, parent, switch_to_signup_callback,
                 switch_to_dashboard_callback, **kwargs):          # ← added
        super().__init__(parent, fg_color=self.BG_OUTER, **kwargs)
        self._switch_to_signup    = switch_to_signup_callback
        self._switch_to_dashboard = switch_to_dashboard_callback   # ← stored
        self._show_password       = False
        self._build_ui()

    # ──────────────────────────────────────────────────────────────────
    #  UI Construction — mirrors SignupPage structure exactly
    # ──────────────────────────────────────────────────────────────────
    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=self.BG_OUTER,
            scrollbar_button_color=self.CARD_BORDER,
            scrollbar_button_hover_color=self.ACCENT
        )
        self._scroll.grid(row=0, column=0, sticky="nsew")
        self._scroll.grid_columnconfigure(0, weight=1)

        wrapper = ctk.CTkFrame(self._scroll, fg_color=self.BG_OUTER)
        wrapper.grid(row=0, column=0, sticky="ew")
        wrapper.grid_columnconfigure(0, weight=1)
        wrapper.grid_columnconfigure(1, weight=0)
        wrapper.grid_columnconfigure(2, weight=1)

        center = ctk.CTkFrame(wrapper, fg_color=self.BG_OUTER)
        center.grid(row=0, column=1, sticky="n")
        center.grid_columnconfigure(0, weight=1, minsize=520)

        self._build_header(center)
        self._build_card(center)
        self._build_footer(center)

    # ── Header ────────────────────────────────────────────────────────
    def _build_header(self, parent):
        header = ctk.CTkFrame(parent, fg_color=self.BG_OUTER)
        header.grid(row=0, column=0, pady=(14, 0))

        ctk.CTkLabel(
            header,
            text="——  WELCOME TO  ——",
            font=ctk.CTkFont("Segoe UI", 14),
            text_color=self.TEXT_MUTED
        ).pack()

        ctk.CTkLabel(
            header,
            text="SMART BUS TICKET",
            font=ctk.CTkFont("Segoe UI", 38, "bold"),
            text_color=self.TEXT_WHITE
        ).pack()

        ctk.CTkLabel(
            header,
            text="RESERVATION SYSTEM",
            font=ctk.CTkFont("Segoe UI", 38, "bold"),
            text_color=self.ACCENT
        ).pack()

        ctk.CTkLabel(
            header,
            text="━━━━━━  🚌  ━━━━━━",
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=self.ACCENT
        ).pack(pady=(8, 0))

        ctk.CTkLabel(
            header,
            text="Safe Journey, Better Experience",
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=self.TEXT_MUTED
        ).pack(pady=(4, 0))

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
        card.grid(row=1, column=0, padx=0, pady=(40, 0), sticky="ew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_propagate(True)

        inner = ctk.CTkFrame(card, fg_color=self.BG_CARD)
        inner.grid(row=0, column=0, padx=44, pady=(36, 36), sticky="ew")
        inner.grid_columnconfigure(0, weight=1)

        row = 0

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

        pwd_frame = ctk.CTkFrame(
            inner,
            fg_color=self.ENTRY_BG,
            corner_radius=8,
            border_width=2,
            border_color=self.ENTRY_BORDER
        )
        pwd_frame.grid(row=row, column=0, sticky="ew", pady=(0, 14))
        pwd_frame.grid_columnconfigure(0, weight=1)

        self.password_entry = ctk.CTkEntry(
            pwd_frame,
            placeholder_text="Enter your password",
            placeholder_text_color=self.PLACEHOLDER,
            fg_color=self.ENTRY_BG,
            border_width=0,
            text_color=self.ENTRY_TEXT,
            font=ctk.CTkFont("Segoe UI", 13),
            height=40,
            corner_radius=8,
            show="•"
        )
        self.password_entry.grid(row=0, column=0, sticky="ew", padx=(4, 0))

        self.toggle_pwd_btn = ctk.CTkButton(
            pwd_frame,
            text="👁",
            width=40, height=40,
            fg_color=self.ENTRY_BG,
            hover_color=self.SECONDARY_BG,
            text_color=self.TEXT_MUTED,
            font=ctk.CTkFont("Segoe UI", 16),
            corner_radius=8,
            command=self._toggle_password
        )
        self.toggle_pwd_btn.grid(row=0, column=1, padx=(0, 2))
        row += 1

        # ── Remember Me ───────────────────────────────────────────────
        self.remember_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            inner,
            text="Remember Me",
            variable=self.remember_var,
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=self.TEXT_LABEL,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            border_color=self.CARD_BORDER,
            checkmark_color=self.TEXT_WHITE
        ).grid(row=row, column=0, sticky="w", pady=(4, 20))
        row += 1

        # ── LOGIN button ──────────────────────────────────────────────
        ctk.CTkButton(
            inner,
            text="  ➤   LOGIN",
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            height=48,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            command=self._on_login
        ).grid(row=row, column=0, sticky="ew", pady=(0, 10))
        row += 1

        # ── SIGN UP button ────────────────────────────────────────────
        ctk.CTkButton(
            inner,
            text="  👤+   SIGN UP (Ctrl+S)",
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            height=48,
            fg_color=self.SECONDARY_BG,
            hover_color=self.SEC_HOVER,
            text_color=self.TEXT_WHITE,
            corner_radius=8,
            border_width=1,
            border_color=self.CARD_BORDER,
            command=self._switch_to_signup
        ).grid(row=row, column=0, sticky="ew", pady=(0, 10))
        row += 1

        # ── EXIT button ───────────────────────────────────────────────
        ctk.CTkButton(
            inner,
            text="  ⏻   EXIT",
            font=ctk.CTkFont("Segoe UI", 14, "bold"),
            height=48,
            fg_color=self.EXIT_BG,
            hover_color=self.EXIT_HOVER,
            text_color=self.EXIT_FG,
            corner_radius=8,
            border_width=1,
            border_color=self.EXIT_BORDER,
            command=self._on_exit
        ).grid(row=row, column=0, sticky="ew")

    # ── Footer ────────────────────────────────────────────────────────
    def _build_footer(self, parent):
        footer = ctk.CTkFrame(parent, fg_color=self.BG_OUTER)
        footer.grid(row=2, column=0, pady=(14, 30))

        ctk.CTkLabel(
            footer,
            text="•  ———————  Version 1.0.0  ———————  •",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_MUTED
        ).pack()

    # ──────────────────────────────────────────────────────────────────
    #  Event Handlers
    # ──────────────────────────────────────────────────────────────────
    def _toggle_password(self):
        self._show_password = not self._show_password
        if self._show_password:
            self.password_entry.configure(show="")
            self.toggle_pwd_btn.configure(text="🙈")
        else:
            self.password_entry.configure(show="•")
            self.toggle_pwd_btn.configure(text="👁")

    def _on_login(self):
        """Validate inputs, call auth service, switch to dashboard on success."""
        username = self.username_entry.get()
        password = self.password_entry.get()

        valid, message = validate_login_form(username, password)
        if not valid:
            messagebox.showerror("Validation Error", message)
            return

        self.winfo_toplevel().show_loading("Please wait...", "Loading Dashboard...")
        self.after(100, lambda: self._process_login(username, password))
        
    def _process_login(self, username, password):
        success, message = login_user(username, password)
        
        def on_complete():
            if success:
                self.username_entry.delete(0, "end")
                self.password_entry.delete(0, "end")
                self._switch_to_dashboard()
            else:
                messagebox.showerror("Login Failed", message)
                
        self.winfo_toplevel().complete_loading(on_complete)

    def _on_exit(self):
        self.winfo_toplevel().destroy()
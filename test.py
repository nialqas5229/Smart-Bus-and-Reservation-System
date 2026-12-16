import customtkinter as ctk


class WalletPage(ctk.CTkFrame):

    # ── Colour palette ────────────────────────────────────────────────
    BG           = "#020B2D"
    CARD_BG      = "#0A1628"
    CARD_BORDER  = "#1A3A6B"
    ACCENT       = "#1A6FDB"
    ACCENT_HOVER = "#1558B0"
    GREEN        = "#1DB954"
    GREEN_BG     = "#0A2010"
    RED          = "#E05555"
    RED_BG       = "#1A0A0A"
    PURPLE       = "#7B2FBE"
    PURPLE_BG    = "#1A0A2E"
    TEXT_WHITE   = "#FFFFFF"
    TEXT_MUTED   = "#8899AA"
    TEXT_LABEL   = "#AABBCC"
    ENTRY_BG     = "#0D1F3C"
    ENTRY_BORDER = "#1A3A6B"

    # ── Sample hardcoded data ─────────────────────────────────────────
    TRANSACTIONS = [
        {
            "date":    "May 21, 2025\n11:20 AM",
            "desc":    "Funds Added",
            "sub":     "Added to wallet",
            "type":    "Credit",
            "amount":  "+ PKR 500.00",
            "balance": "PKR 2,450.00",
        },
        {
            "date":    "May 20, 2025\n08:45 PM",
            "desc":    "Booking Payment",
            "sub":     "Booking ID: NTBM42197070512",
            "type":    "Debit",
            "amount":  "- PKR 1,200.00",
            "balance": "PKR 1,950.00",
        },
        {
            "date":    "May 18, 2025\n04:10 PM",
            "desc":    "Funds Added",
            "sub":     "Added to wallet",
            "type":    "Credit",
            "amount":  "+ PKR 2,000.00",
            "balance": "PKR 3,150.00",
        },
        {
            "date":    "May 15, 2025\n10:30 AM",
            "desc":    "Booking Payment",
            "sub":     "Booking ID: NTBM77017747226",
            "type":    "Debit",
            "amount":  "- PKR 850.00",
            "balance": "PKR 1,150.00",
        },
        {
            "date":    "May 12, 2025\n09:15 PM",
            "desc":    "Funds Added",
            "sub":     "Added to wallet",
            "type":    "Credit",
            "amount":  "+ PKR 2,000.00",
            "balance": "PKR 2,000.00",
        },
    ]

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_ui()

    # ──────────────────────────────────────────────────────────────────
    def _build_ui(self):
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=self.BG,
            scrollbar_button_color=self.CARD_BORDER,
            scrollbar_button_hover_color=self.ACCENT
        )
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        self._build_header(scroll)
        self._build_summary_cards(scroll)
        self._build_transaction_table(scroll)

    # ── Page Header ───────────────────────────────────────────────────
    def _build_header(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 0))

        ctk.CTkLabel(
            frame,
            text="My Wallet",
            font=ctk.CTkFont("Segoe UI", 28, "bold"),
            text_color=self.TEXT_WHITE
        ).pack(anchor="w")

        ctk.CTkLabel(
            frame,
            text="Manage your balance and transactions",
            font=ctk.CTkFont("Segoe UI", 13),
            text_color=self.TEXT_MUTED
        ).pack(anchor="w", pady=(4, 0))

    # ── Summary Cards ─────────────────────────────────────────────────
    def _build_summary_cards(self, parent):
        row_frame = ctk.CTkFrame(parent, fg_color="transparent")
        row_frame.grid(row=1, column=0, sticky="ew", padx=28, pady=(20, 0))
        row_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # ── Current Balance (special card) ────────────────────────────
        balance_card = ctk.CTkFrame(
            row_frame,
            fg_color=self.CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=self.CARD_BORDER
        )
        balance_card.grid(row=0, column=0, sticky="ew", padx=(0, 8), pady=0)

        inner = ctk.CTkFrame(balance_card, fg_color="transparent")
        inner.pack(padx=20, pady=20, fill="x")
        inner.grid_columnconfigure(1, weight=1)

        icon_bg = ctk.CTkFrame(inner, fg_color=self.ACCENT, corner_radius=24, width=48, height=48)
        icon_bg.grid(row=0, column=0, rowspan=2, padx=(0, 14))
        icon_bg.grid_propagate(False)
        ctk.CTkLabel(
            icon_bg, text="👛",
            font=ctk.CTkFont("Segoe UI", 20),
            text_color=self.TEXT_WHITE
        ).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            inner,
            text="Current Balance",
            font=ctk.CTkFont("Segoe UI", 12),
            text_color=self.TEXT_LABEL
        ).grid(row=0, column=1, sticky="w")

        ctk.CTkLabel(
            inner,
            text="PKR 2,450.00",
            font=ctk.CTkFont("Segoe UI", 22, "bold"),
            text_color=self.TEXT_WHITE
        ).grid(row=1, column=1, sticky="w")

        ctk.CTkButton(
            balance_card,
            text="＋  Add Funds",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            height=40,
            fg_color=self.ACCENT,
            hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_WHITE,
            corner_radius=8
        ).pack(padx=20, pady=(0, 20), fill="x")

        # ── Total Added ───────────────────────────────────────────────
        self._stat_card(
            row_frame, col=1,
            icon="⬇", icon_color=self.GREEN, icon_bg=self.GREEN_BG,
            label="Total Added", value="PKR 6,500.00", value_color=self.GREEN,
            sub="This Month"
        )

        # ── Total Spent ───────────────────────────────────────────────
        self._stat_card(
            row_frame, col=2,
            icon="⬆", icon_color=self.RED, icon_bg=self.RED_BG,
            label="Total Spent", value="PKR 4,050.00", value_color=self.RED,
            sub="This Month"
        )

        # ── Last Transaction ──────────────────────────────────────────
        self._stat_card(
            row_frame, col=3,
            icon="🕐", icon_color=self.PURPLE, icon_bg=self.PURPLE_BG,
            label="Last Transaction", value="May 21, 2025\n11:20 AM",
            value_color=self.TEXT_WHITE, sub="+ PKR 500.00", sub_color=self.GREEN
        )

    def _stat_card(self, parent, col, icon, icon_color, icon_bg,
                   label, value, value_color, sub, sub_color=None):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=self.CARD_BORDER
        )
        card.grid(row=0, column=col, sticky="ew", padx=4)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=20, pady=20, fill="x")
        inner.grid_columnconfigure(1, weight=1)

        bg = ctk.CTkFrame(inner, fg_color=icon_bg, corner_radius=24, width=48, height=48)
        bg.grid(row=0, column=0, rowspan=3, padx=(0, 14))
        bg.grid_propagate(False)
        ctk.CTkLabel(
            bg, text=icon,
            font=ctk.CTkFont("Segoe UI", 18),
            text_color=icon_color
        ).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            inner,
            text=label,
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_LABEL
        ).grid(row=0, column=1, sticky="w")

        ctk.CTkLabel(
            inner,
            text=value,
            font=ctk.CTkFont("Segoe UI", 15, "bold"),
            text_color=value_color,
            justify="left"
        ).grid(row=1, column=1, sticky="w")

        ctk.CTkLabel(
            inner,
            text=sub,
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=sub_color if sub_color else self.TEXT_MUTED
        ).grid(row=2, column=1, sticky="w")

    # ── Transaction Table ─────────────────────────────────────────────
    def _build_transaction_table(self, parent):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=self.CARD_BORDER
        )
        card.grid(row=2, column=0, sticky="ew", padx=28, pady=(20, 28))
        card.grid_columnconfigure(0, weight=1)

        # Table header row
        header_row = ctk.CTkFrame(card, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 4))
        header_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header_row,
            text="Transaction History",
            font=ctk.CTkFont("Segoe UI", 15, "bold"),
            text_color=self.TEXT_WHITE
        ).grid(row=0, column=0, sticky="w")

        # Filter button
        ctk.CTkButton(
            header_row,
            text="All Transactions  ▼",
            font=ctk.CTkFont("Segoe UI", 12),
            height=34,
            fg_color=self.ENTRY_BG,
            hover_color=self.ACCENT,
            text_color=self.TEXT_LABEL,
            corner_radius=8,
            border_width=1,
            border_color=self.CARD_BORDER,
            width=160
        ).grid(row=0, column=1, sticky="e")

        # Divider
        ctk.CTkFrame(card, fg_color=self.CARD_BORDER, height=1).grid(
            row=1, column=0, sticky="ew", padx=20, pady=(4, 0)
        )

        # Column headers
        col_frame = ctk.CTkFrame(card, fg_color="transparent")
        col_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(8, 4))
        col_frame.grid_columnconfigure(1, weight=1)

        headers = ["", "Date & Time", "Description", "Type", "Amount", "Balance"]
        widths  = [40, 140, 0, 100, 130, 130]

        for i, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(
                col_frame,
                text=h,
                font=ctk.CTkFont("Segoe UI", 11),
                text_color=self.TEXT_MUTED,
                width=w if w else 0,
                anchor="w"
            ).grid(row=0, column=i, sticky="w", padx=(0, 8))

        col_frame.grid_columnconfigure(2, weight=1)

        # Divider
        ctk.CTkFrame(card, fg_color=self.CARD_BORDER, height=1).grid(
            row=3, column=0, sticky="ew", padx=20
        )

        # Transaction rows
        for idx, tx in enumerate(self.TRANSACTIONS):
            self._build_tx_row(card, tx, row=4 + idx)

        # Divider
        ctk.CTkFrame(card, fg_color=self.CARD_BORDER, height=1).grid(
            row=4 + len(self.TRANSACTIONS), column=0, sticky="ew", padx=20
        )

        # Footer — count + pagination
        footer = ctk.CTkFrame(card, fg_color="transparent")
        footer.grid(row=5 + len(self.TRANSACTIONS), column=0, sticky="ew", padx=20, pady=(12, 16))
        footer.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            footer,
            text=f"Showing 1 to {len(self.TRANSACTIONS)} of 8 transactions",
            font=ctk.CTkFont("Segoe UI", 12),
            text_color=self.TEXT_MUTED
        ).grid(row=0, column=0)

        # Pagination
        page_frame = ctk.CTkFrame(footer, fg_color="transparent")
        page_frame.grid(row=0, column=1, sticky="e")

        ctk.CTkButton(
            page_frame, text="‹", width=32, height=32,
            fg_color=self.ENTRY_BG, hover_color=self.ACCENT,
            text_color=self.TEXT_LABEL, corner_radius=6,
            border_width=1, border_color=self.CARD_BORDER
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            page_frame, text="1", width=32, height=32,
            fg_color=self.ACCENT, hover_color=self.ACCENT_HOVER,
            text_color=self.TEXT_WHITE, corner_radius=6
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            page_frame, text="2", width=32, height=32,
            fg_color=self.ENTRY_BG, hover_color=self.ACCENT,
            text_color=self.TEXT_LABEL, corner_radius=6,
            border_width=1, border_color=self.CARD_BORDER
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            page_frame, text="›", width=32, height=32,
            fg_color=self.ENTRY_BG, hover_color=self.ACCENT,
            text_color=self.TEXT_LABEL, corner_radius=6,
            border_width=1, border_color=self.CARD_BORDER
        ).pack(side="left", padx=2)

    def _build_tx_row(self, parent, tx, row):
        row_frame = ctk.CTkFrame(parent, fg_color="transparent")
        row_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=2)
        row_frame.grid_columnconfigure(2, weight=1)

        is_credit = tx["type"] == "Credit"

        # Icon
        icon_bg = ctk.CTkFrame(
            row_frame,
            fg_color=self.GREEN_BG if is_credit else self.RED_BG,
            corner_radius=16, width=32, height=32
        )
        icon_bg.grid(row=0, column=0, padx=(0, 12), pady=10)
        icon_bg.grid_propagate(False)
        ctk.CTkLabel(
            icon_bg,
            text="⬇" if is_credit else "⬆",
            font=ctk.CTkFont("Segoe UI", 14),
            text_color=self.GREEN if is_credit else self.RED
        ).place(relx=0.5, rely=0.5, anchor="center")

        # Date
        ctk.CTkLabel(
            row_frame,
            text=tx["date"],
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=self.TEXT_LABEL,
            width=140,
            justify="left",
            anchor="w"
        ).grid(row=0, column=1, sticky="w", padx=(0, 8))

        # Description
        desc_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        desc_frame.grid(row=0, column=2, sticky="w", padx=(0, 8))

        ctk.CTkLabel(
            desc_frame,
            text=tx["desc"],
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            text_color=self.TEXT_WHITE,
            anchor="w"
        ).pack(anchor="w")

        ctk.CTkLabel(
            desc_frame,
            text=tx["sub"],
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=self.TEXT_MUTED,
            anchor="w"
        ).pack(anchor="w")

        # Type pill
        type_pill = ctk.CTkFrame(
            row_frame,
            fg_color=self.GREEN_BG if is_credit else self.RED_BG,
            corner_radius=6,
            width=70
        )
        type_pill.grid(row=0, column=3, padx=(0, 8))
        type_pill.grid_propagate(False)
        ctk.CTkLabel(
            type_pill,
            text=tx["type"],
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            text_color=self.GREEN if is_credit else self.RED
        ).place(relx=0.5, rely=0.5, anchor="center")

        # Amount
        ctk.CTkLabel(
            row_frame,
            text=tx["amount"],
            font=ctk.CTkFont("Segoe UI", 12, "bold"),
            text_color=self.GREEN if is_credit else self.RED,
            width=130,
            anchor="e"
        ).grid(row=0, column=4, padx=(0, 8))

        # Balance
        ctk.CTkLabel(
            row_frame,
            text=tx["balance"],
            font=ctk.CTkFont("Segoe UI", 12),
            text_color=self.TEXT_WHITE,
            width=130,
            anchor="e"
        ).grid(row=0, column=5)

        # Row divider
        ctk.CTkFrame(parent, fg_color=self.ENTRY_BG, height=1).grid(
            row=row, column=0, sticky="ew", padx=20
        )
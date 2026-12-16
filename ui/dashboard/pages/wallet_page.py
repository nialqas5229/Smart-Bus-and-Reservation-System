import customtkinter as ctk
from datetime import datetime
from services.wallet_service import get_wallet_summary, add_funds 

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

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # State Variables
        self.current_page = 1
        self.items_per_page = 5
        self.total_transactions = 0
        self.current_filter = ctk.StringVar(value="All Transactions")
        
        self.summary_labels = {}
        
        self._build_ui()
        self._build_add_funds_modal() 
        self._refresh_data()

    def _refresh_data(self):
        data = get_wallet_summary(
            page=self.current_page, 
            limit=self.items_per_page, 
            filter_option=self.current_filter.get()
        )
        
        if not data: return

        # Update Summary Cards
        self.summary_labels["balance"].configure(text=f"PKR {data.get('balance', 0.00):,.2f}")
        self.summary_labels["total_added"].configure(text=f"PKR {data.get('total_added', 0.00):,.2f}")
        self.summary_labels["total_spent"].configure(text=f"PKR {data.get('total_spent', 0.00):,.2f}")
        
        last_tx = data.get('last_transaction')
        if last_tx:
            date_str = last_tx.get('createdat').strftime("%b %d, %Y\n%I:%M %p") if last_tx.get('createdat') else "N/A"
            amt_str = f"+ PKR {last_tx.get('amount', 0):,.2f}" if last_tx.get('transaction_type') == 'Credit' else f"- PKR {last_tx.get('amount', 0):,.2f}"
            self.summary_labels["last_tx_date"].configure(text=date_str)
            self.summary_labels["last_tx_amount"].configure(text=amt_str, text_color=self.GREEN if last_tx.get('transaction_type') == 'Credit' else self.RED)
        else:
            self.summary_labels["last_tx_date"].configure(text="No Transactions")
            self.summary_labels["last_tx_amount"].configure(text="")

        # Update Transaction Table
        for widget in self.tx_container.winfo_children():
            widget.destroy()

        transactions = data.get('transactions', [])
        for idx, tx in enumerate(transactions):
            self._build_tx_row(self.tx_container, tx, row=idx)

        # Pagination logic
        self.total_transactions = data.get('total_count', 0)
        total_pages = (self.total_transactions + self.items_per_page - 1) // self.items_per_page
        total_pages = total_pages if total_pages > 0 else 1
        
        start_idx = ((self.current_page - 1) * self.items_per_page) + 1 if self.total_transactions > 0 else 0
        end_idx = min(self.current_page * self.items_per_page, self.total_transactions)
        
        self.lbl_pagination_info.configure(text=f"Showing {start_idx} to {end_idx} of {self.total_transactions} transactions")
        self.lbl_current_page.configure(text=str(self.current_page))

    # ── Table Alignment Helper ──
    def _sync_table_columns(self, frame):
        """Forces exact column distribution"""
        # grid_columnconfigure arguments: index, weight, minsize (for fixed space), uniform (to group them)
        frame.grid_columnconfigure(0, weight=0, minsize=50)   # Icon
        frame.grid_columnconfigure(1, weight=0, minsize=140)  # Date
        frame.grid_columnconfigure(2, weight=1)               # Description (Stretches)
        frame.grid_columnconfigure(3, weight=0, minsize=80)   # Type (Fixed)
        frame.grid_columnconfigure(4, weight=0, minsize=140)  # Amount (Fixed)
        frame.grid_columnconfigure(5, weight=0, minsize=140)  # Balance (Fixed)

    def _build_ui(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color=self.BG, scrollbar_button_color=self.CARD_BORDER, scrollbar_button_hover_color=self.ACCENT)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)
        self._build_header(scroll)
        self._build_summary_cards(scroll)
        self._build_transaction_table(scroll)

    def _build_header(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 0))
        ctk.CTkLabel(frame, text="My Wallet", font=ctk.CTkFont("Segoe UI", 28, "bold"), text_color=self.TEXT_WHITE).pack(anchor="w")
        ctk.CTkLabel(frame, text="Manage your balance and transactions", font=ctk.CTkFont("Segoe UI", 13), text_color=self.TEXT_MUTED).pack(anchor="w", pady=(4, 0))

    def _build_summary_cards(self, parent):
        # 1. Main row frame jahan cards honge
        row_frame = ctk.CTkFrame(parent, fg_color="transparent")
        row_frame.grid(row=1, column=0, sticky="ew", padx=28, pady=(20, 0))
        
        # 2. Uniform spacing ka secret: har column ko equal weight dena 
        # aur 'uniform' tag use karna taake wo same size pakrein.
        for i in range(4):
            row_frame.grid_columnconfigure(i, weight=1, uniform="equal_cards")
        row_frame.grid_rowconfigure(0, weight=1)

        # 3. Card data list
        cards_data = [
            {"key": "balance", "label": "Current Balance", "icon": "👛", "color": self.ACCENT, "val": "PKR 0.00"},
            {"key": "total_added", "label": "Total Added", "icon": "⬇", "color": self.GREEN, "bg": self.GREEN_BG, "val": "PKR 0.00"},
            {"key": "total_spent", "label": "Total Spent", "icon": "⬆", "color": self.RED, "bg": self.RED_BG, "val": "PKR 0.00"},
            {"key": "last_tx", "label": "Last Transaction", "icon": "🕐", "color": self.PURPLE, "bg": self.PURPLE_BG, "val": "Loading..."}
        ]

        for i, data in enumerate(cards_data):
            # Card Container
            card = ctk.CTkFrame(row_frame, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
            card.grid(row=0, column=i, sticky="nsew", padx=8) # padx=8 dono cards ke beech ki gap hai

            # Inner content
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(padx=15, pady=20, fill="both", expand=True)
            
            # Icon
            bg = ctk.CTkFrame(inner, fg_color=data.get("bg", self.ENTRY_BG), corner_radius=20, width=40, height=40)
            bg.pack(anchor="w", pady=(0, 10))
            ctk.CTkLabel(bg, text=data["icon"], font=ctk.CTkFont("Segoe UI", 16), text_color=data["color"]).place(relx=0.5, rely=0.5, anchor="center")

            # Label & Value
            ctk.CTkLabel(inner, text=data["label"], font=ctk.CTkFont("Segoe UI", 11), text_color=self.TEXT_LABEL).pack(anchor="w")
            lbl = ctk.CTkLabel(inner, text=data["val"], font=ctk.CTkFont("Segoe UI", 14, "bold"), text_color=self.TEXT_WHITE)
            lbl.pack(anchor="w")

            # Add Funds button specifically for balance card
            if data["key"] == "balance":
                self.summary_labels["balance"] = lbl
                ctk.CTkButton(card, text="＋ Add Funds", height=30, fg_color=self.ACCENT, text_color=self.TEXT_WHITE, corner_radius=6, command=self._show_add_funds_modal).pack(fill="x", padx=10, pady=(0, 10))
            elif data["key"] == "last_tx":
                self.summary_labels["last_tx_date"] = lbl
                self.summary_labels["last_tx_amount"] = ctk.CTkLabel(inner, text="", font=ctk.CTkFont("Segoe UI", 11), text_color=self.TEXT_MUTED)
                self.summary_labels["last_tx_amount"].pack(anchor="w")
            else:
                self.summary_labels[data["key"]] = lbl


    def _stat_card(self, parent, col, icon, icon_color, icon_bg, label, default_val, value_color, sub, sub_color=None, key=None):
        card = ctk.CTkFrame(parent, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
        card.grid(row=0, column=col, sticky="nsew", padx=8)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=20, pady=20, fill="x", expand=True)
        inner.grid_columnconfigure(1, weight=1)

        bg = ctk.CTkFrame(inner, fg_color=icon_bg, corner_radius=24, width=48, height=48)
        bg.grid(row=0, column=0, rowspan=3, padx=(0, 14))
        bg.grid_propagate(False)
        ctk.CTkLabel(bg, text=icon, font=ctk.CTkFont("Segoe UI", 18), text_color=icon_color).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(inner, text=label, font=ctk.CTkFont("Segoe UI", 11), text_color=self.TEXT_LABEL).grid(row=0, column=1, sticky="w")
        val_lbl = ctk.CTkLabel(inner, text=default_val, font=ctk.CTkFont("Segoe UI", 15, "bold"), text_color=value_color, justify="left")
        val_lbl.grid(row=1, column=1, sticky="w")
        sub_lbl = ctk.CTkLabel(inner, text=sub, font=ctk.CTkFont("Segoe UI", 11), text_color=sub_color if sub_color else self.TEXT_MUTED)
        sub_lbl.grid(row=2, column=1, sticky="w")

        if key == "last_tx":
            self.summary_labels["last_tx_date"] = val_lbl
            self.summary_labels["last_tx_amount"] = sub_lbl
        elif key:
            self.summary_labels[key] = val_lbl

    def _on_filter_change(self, choice):
        """Triggered when dropdown filter changes"""
        self.current_page = 1
        self._refresh_data()

    def _build_transaction_table(self, parent):
        card = ctk.CTkFrame(parent, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
        card.grid(row=2, column=0, sticky="ew", padx=28, pady=(20, 28))
        card.grid_columnconfigure(0, weight=1)

        # Header Title and Filter
        header_row = ctk.CTkFrame(card, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 4))
        header_row.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(header_row, text="Transaction History", font=ctk.CTkFont("Segoe UI", 15, "bold"), text_color=self.TEXT_WHITE).grid(row=0, column=0, sticky="w")
        
        ctk.CTkOptionMenu(
            header_row, variable=self.current_filter, values=["All Transactions", "Credit Only", "Debit Only"],
            command=self._on_filter_change, # Connect filter logic
            font=ctk.CTkFont("Segoe UI", 12), height=34, fg_color=self.ENTRY_BG,
            button_color=self.ENTRY_BG, button_hover_color=self.ACCENT, text_color=self.TEXT_LABEL,
            corner_radius=8, width=160
        ).grid(row=0, column=1, sticky="e")

        ctk.CTkFrame(card, fg_color=self.CARD_BORDER, height=1).grid(row=1, column=0, sticky="ew", padx=20, pady=(4, 0))

        # Column Headers (Locked alignment)
        col_frame = ctk.CTkFrame(card, fg_color="transparent")
        col_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(8, 4))
        self._sync_table_columns(col_frame) # Applied locking here

        ctk.CTkLabel(col_frame, text="").grid(row=0, column=0)
        ctk.CTkLabel(col_frame, text="Date & Time", font=ctk.CTkFont("Segoe UI", 11), text_color=self.TEXT_MUTED, anchor="w").grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(col_frame, text="Description", font=ctk.CTkFont("Segoe UI", 11), text_color=self.TEXT_MUTED, anchor="w").grid(row=0, column=2, sticky="w")
        ctk.CTkLabel(col_frame, text="Type", font=ctk.CTkFont("Segoe UI", 11), text_color=self.TEXT_MUTED, anchor="center").grid(row=0, column=3, sticky="ew")
        ctk.CTkLabel(col_frame, text="Amount", font=ctk.CTkFont("Segoe UI", 11), text_color=self.TEXT_MUTED, anchor="e").grid(row=0, column=4, sticky="e", padx=(0, 15))
        ctk.CTkLabel(col_frame, text="Balance", font=ctk.CTkFont("Segoe UI", 11), text_color=self.TEXT_MUTED, anchor="e").grid(row=0, column=5, sticky="e", padx=(0, 10))

        ctk.CTkFrame(card, fg_color=self.CARD_BORDER, height=1).grid(row=3, column=0, sticky="ew", padx=20)

        # Dynamic Rows Container
        self.tx_container = ctk.CTkFrame(card, fg_color="transparent")
        self.tx_container.grid(row=4, column=0, sticky="ew")
        self.tx_container.grid_columnconfigure(0, weight=1)

        ctk.CTkFrame(card, fg_color=self.CARD_BORDER, height=1).grid(row=5, column=0, sticky="ew", padx=20)

        # Pagination Footer
        footer = ctk.CTkFrame(card, fg_color="transparent")
        footer.grid(row=6, column=0, sticky="ew", padx=20, pady=(12, 16))
        footer.grid_columnconfigure(0, weight=1)

        self.lbl_pagination_info = ctk.CTkLabel(footer, text="Showing 0 to 0 of 0 transactions", font=ctk.CTkFont("Segoe UI", 12), text_color=self.TEXT_MUTED)
        self.lbl_pagination_info.grid(row=0, column=0, sticky="w")

        page_frame = ctk.CTkFrame(footer, fg_color="transparent")
        page_frame.grid(row=0, column=1, sticky="e")
        ctk.CTkButton(page_frame, text="‹", width=32, height=32, fg_color=self.ENTRY_BG, hover_color=self.ACCENT, text_color=self.TEXT_LABEL, corner_radius=6, border_width=1, border_color=self.CARD_BORDER, command=self._prev_page).pack(side="left", padx=2)
        self.lbl_current_page = ctk.CTkButton(page_frame, text="1", width=32, height=32, fg_color=self.ACCENT, hover_color=self.ACCENT_HOVER, text_color=self.TEXT_WHITE, corner_radius=6, state="disabled")
        self.lbl_current_page.pack(side="left", padx=2)
        ctk.CTkButton(page_frame, text="›", width=32, height=32, fg_color=self.ENTRY_BG, hover_color=self.ACCENT, text_color=self.TEXT_LABEL, corner_radius=6, border_width=1, border_color=self.CARD_BORDER, command=self._next_page).pack(side="left", padx=2)

    def _build_tx_row(self, parent, tx, row):
        row_frame = ctk.CTkFrame(parent, fg_color="transparent")
        row_frame.grid(row=row, column=0, sticky="ew", padx=20, pady=4)
        self._sync_table_columns(row_frame)

        is_credit = tx.get("transaction_type") == "Credit"
        date_obj = tx.get("createdat")
        date_str = date_obj.strftime("%b %d, %Y\n%I:%M %p") if date_obj else "Unknown"

        # Icon
        icon_bg = ctk.CTkFrame(row_frame, fg_color=self.GREEN_BG if is_credit else self.RED_BG, corner_radius=16, width=32, height=32)
        icon_bg.grid(row=0, column=0, sticky="w", pady=8)
        icon_bg.grid_propagate(False)
        ctk.CTkLabel(icon_bg, text="⬇" if is_credit else "⬆", font=ctk.CTkFont("Segoe UI", 14), text_color=self.GREEN if is_credit else self.RED).place(relx=0.5, rely=0.5, anchor="center")

        # Date
        ctk.CTkLabel(row_frame, text=date_str, font=ctk.CTkFont("Segoe UI", 11), text_color=self.TEXT_LABEL, anchor="w").grid(row=0, column=1, sticky="w")

        # Description (Stays Left)
        desc_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        desc_frame.grid(row=0, column=2, sticky="ew", padx=(0, 10))
        ctk.CTkLabel(desc_frame, text=tx.get("description", ""), font=ctk.CTkFont("Segoe UI", 12, "bold"), text_color=self.TEXT_WHITE, anchor="w").pack(anchor="w")
        if tx.get("reference"):
            ctk.CTkLabel(desc_frame, text=tx.get("reference", ""), font=ctk.CTkFont("Segoe UI", 10), text_color=self.TEXT_MUTED, anchor="w").pack(anchor="w")

        # Type (Center Aligned in its fixed 80px slot)
        type_pill = ctk.CTkFrame(row_frame, fg_color=self.GREEN_BG if is_credit else self.RED_BG, corner_radius=6, width=70, height=24)
        type_pill.grid(row=0, column=3, sticky="w")
        ctk.CTkLabel(type_pill, text=tx.get("transaction_type", ""), font=ctk.CTkFont("Segoe UI", 11, "bold"), text_color=self.GREEN if is_credit else self.RED).place(relx=0.5, rely=0.5, anchor="center")

        # Amount (Right Aligned)
        amt_str = f"{'+' if is_credit else '-'} PKR {tx.get('amount', 0):,.2f}"
        ctk.CTkLabel(row_frame, text=amt_str, font=ctk.CTkFont("Segoe UI", 12, "bold"), 
                     text_color=self.GREEN if is_credit else self.RED, anchor="e").grid(row=0, column=4, sticky="e", padx=(0, 20))

        # Balance (Right Aligned)
        bal_str = f"PKR {tx.get('balance_after', 0):,.2f}"
        ctk.CTkLabel(row_frame, text=bal_str, font=ctk.CTkFont("Segoe UI", 12), 
                     text_color=self.TEXT_WHITE, anchor="e").grid(row=0, column=5, sticky="e")
    # ── Add Funds Modal ──
    def _build_add_funds_modal(self):
        self.modal_overlay = ctk.CTkFrame(self, fg_color=self.BG) 
        self.modal_card = ctk.CTkFrame(self.modal_overlay, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER, width=400, height=300)
        self.modal_card.place(relx=0.5, rely=0.5, anchor="center")
        self.modal_card.pack_propagate(False)

        ctk.CTkLabel(self.modal_card, text="Add Funds to Wallet", font=ctk.CTkFont("Segoe UI", 20, "bold"), text_color=self.TEXT_WHITE).pack(pady=(30, 10))
        ctk.CTkLabel(self.modal_card, text="Enter the amount you want to deposit.", font=ctk.CTkFont("Segoe UI", 12), text_color=self.TEXT_MUTED).pack(pady=(0, 20))

        self.amount_var = ctk.StringVar()
        entry = ctk.CTkEntry(
            self.modal_card, textvariable=self.amount_var, font=ctk.CTkFont("Segoe UI", 16),
            placeholder_text="Enter Amount (e.g. 1000)", fg_color=self.ENTRY_BG,
            border_width=1, border_color=self.CARD_BORDER, text_color=self.TEXT_WHITE, height=45
        )
        entry.pack(padx=40, fill="x")

        self.modal_error_lbl = ctk.CTkLabel(self.modal_card, text="", text_color=self.RED, font=ctk.CTkFont("Segoe UI", 11))
        self.modal_error_lbl.pack(pady=(5, 5))

        btn_frame = ctk.CTkFrame(self.modal_card, fg_color="transparent")
        btn_frame.pack(pady=(10, 30), padx=40, fill="x")
        btn_frame.grid_columnconfigure((0,1), weight=1)

        ctk.CTkButton(btn_frame, text="Cancel", font=ctk.CTkFont("Segoe UI", 14), height=40, fg_color=self.ENTRY_BG, hover_color=self.CARD_BORDER, text_color=self.TEXT_WHITE, command=self._hide_add_funds_modal).grid(row=0, column=0, padx=(0, 10), sticky="ew")
        ctk.CTkButton(btn_frame, text="Confirm", font=ctk.CTkFont("Segoe UI", 14, "bold"), height=40, fg_color=self.ACCENT, hover_color=self.ACCENT_HOVER, text_color=self.TEXT_WHITE, command=self._process_add_funds).grid(row=0, column=1, sticky="ew")

    def _show_add_funds_modal(self):
        self.amount_var.set("")
        self.modal_error_lbl.configure(text="")
        self.modal_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.modal_overlay.tkraise()

    def _hide_add_funds_modal(self):
        self.modal_overlay.place_forget()

    def _process_add_funds(self):
        amt_str = self.amount_var.get().strip()
        try:
            amount = float(amt_str)
            if amount <= 0: raise ValueError
        except ValueError:
            self.modal_error_lbl.configure(text="Please enter a valid positive number.")
            return

        self._hide_add_funds_modal()
        self.winfo_toplevel().show_loading("Adding Funds...")
        self.after(100, lambda: self._execute_add_funds(amount))

    def _execute_add_funds(self, amount):
        success = add_funds(amount)
        def on_complete():
            from ui.dashboard.pages.custom_dialog import CustomDialog
            if success:
                self.current_page = 1 
                self.current_filter.set("All Transactions") 
                self._refresh_data()
                CustomDialog.show_success("Deposit Successful", f"PKR {amount:,.2f} added to your wallet.", parent=self.winfo_toplevel())
            else:
                self._show_add_funds_modal()
                self.modal_error_lbl.configure(text="Database Error. Could not add funds.")
                CustomDialog.show_error("Deposit Failed", "Database Error. Could not add funds.", parent=self.winfo_toplevel())
        self.winfo_toplevel().complete_loading(on_complete)

    # ── Pagination Logic ──
    def _next_page(self):
        total_pages = (self.total_transactions + self.items_per_page - 1) // self.items_per_page
        if self.current_page < total_pages:
            self.current_page += 1
            self._refresh_data()

    def _prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self._refresh_data()

import customtkinter as ctk
import re
from services.profile_service import get_profile, update_profile

# TODO: Aapko apne profile_service mein update_password ka ek naya function 
# banana hoga jo sirf DB mein password hash karke save kare.
from services.profile_service import update_password 

class ProfilePage(ctk.CTkFrame):
    # ── Colour palette ────────────────────────────────────────────────
    BG           = "#020B2D"
    CARD_BG      = "#0A1628"
    CARD_BORDER  = "#1A3A6B"
    ACCENT       = "#1A6FDB"
    ACCENT_HOVER = "#1558B0"
    GREEN        = "#1DB954"
    GREEN_BG     = "#0A2010"
    TEXT_WHITE   = "#FFFFFF"
    TEXT_MUTED   = "#8899AA"
    TEXT_LABEL   = "#AABBCC"
    ENTRY_BG     = "#0D1F3C"
    ENTRY_BORDER = "#1A3A6B"
    ERROR_FG     = "#E05555"
    
    def __init__(self, parent, profile_updated_callback=None, **kwargs):
        super().__init__(parent, fg_color=self.BG, **kwargs)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self.profile_updated_callback = profile_updated_callback
        self._profile = get_profile()
        self.is_editing = False
        
        # UI build karne se pehle check karo ke data aaya ya nahi
        if not self._profile:
            self._build_error_message()
        else:
            # Variables for form fields
            dob_parts = self._profile.get("date_of_birth", "15 Mar 2002").split()
            if len(dob_parts) != 3:
                dob_parts = ["15", "Mar", "2002"]

            self.vars = {
                "full_name": ctk.StringVar(value=self._profile.get("full_name", "")),
                "username": ctk.StringVar(value=self._profile.get("username", "")),
                "email": ctk.StringVar(value=self._profile.get("email", "")),
                "phone": ctk.StringVar(value=self._profile.get("phone", "")),
                "address": ctk.StringVar(value=self._profile.get("address", "")),
                "password": ctk.StringVar(value="••••••••"),
                "gender": ctk.StringVar(value=self._profile.get("gender", "Male")),
                "dob_day": ctk.StringVar(value=dob_parts[0]),
                "dob_month": ctk.StringVar(value=dob_parts[1]),
                "dob_year": ctk.StringVar(value=dob_parts[2])
            }

            self.form_widgets = {}
            self._build_ui()

    def set_context(self, context=None):
        """Refresh profile data safely when page is opened."""
        self._profile = get_profile()
        if not self._profile:
            return
        if self.is_editing:
            self._cancel_edit()
        self._update_identity_card_labels()
        self._update_form_vars()

    def _update_identity_card_labels(self):
        """Update all visual header text with current profile data."""
        name = self._profile.get("full_name", "User")
        initials = name[0].upper() if name else "U"
        
        if hasattr(self, 'lbl_avatar_initials'):
            self.lbl_avatar_initials.configure(text=initials)
        if hasattr(self, 'lbl_display_name'):
            self.lbl_display_name.configure(text=name)
        if hasattr(self, 'lbl_quick_email'):
            self.lbl_quick_email.configure(text=self._profile.get("email", ""))
        if hasattr(self, 'lbl_quick_username'):
            self.lbl_quick_username.configure(text=self._profile.get("username", ""))

    def _build_error_message(self):
        # Agar data nahi load hua toh ye screen show hogi
        ctk.CTkLabel(
            self, 
            text="Unable to load profile data. Please check connection.", 
            font=ctk.CTkFont("Segoe UI", 16, "bold"),
            text_color=self.ERROR_FG
        ).pack(expand=True)

    # ──────────────────────────────────────────────────────────────────
    #  UI Construction
    # ──────────────────────────────────────────────────────────────────
    def _build_ui(self):
        scroll = ctk.CTkScrollableFrame(
            self, fg_color=self.BG,
            scrollbar_button_color=self.CARD_BORDER,
            scrollbar_button_hover_color=self.ACCENT
        )
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        self._build_header(scroll)
        self._build_identity_card(scroll)
        self._build_info_card(scroll)

    def _build_header(self, parent):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=0, sticky="ew", padx=28, pady=(28, 0))
        ctk.CTkLabel(frame, text="My Profile", font=ctk.CTkFont("Segoe UI", 28, "bold"), text_color=self.TEXT_WHITE).pack(anchor="w")
        ctk.CTkLabel(frame, text="View and manage your personal information", font=ctk.CTkFont("Segoe UI", 13), text_color=self.TEXT_MUTED).pack(anchor="w", pady=(4, 0))

    def _build_identity_card(self, parent):
        card = ctk.CTkFrame(parent, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
        card.grid(row=1, column=0, sticky="ew", padx=28, pady=(20, 0))
        card.grid_columnconfigure(1, weight=1)

        avatar_frame = ctk.CTkFrame(card, fg_color=self.ACCENT, corner_radius=50, width=90, height=90)
        avatar_frame.grid(row=0, column=0, rowspan=3, padx=24, pady=24)
        avatar_frame.grid_propagate(False)
        initials = self._profile.get("full_name", "U")[0].upper() if self._profile.get("full_name") else "U"
        self.lbl_avatar_initials = ctk.CTkLabel(avatar_frame, text=initials, font=ctk.CTkFont("Segoe UI", 34, "bold"), text_color=self.TEXT_WHITE)
        self.lbl_avatar_initials.place(relx=0.5, rely=0.5, anchor="center")

        name_frame = ctk.CTkFrame(card, fg_color="transparent")
        name_frame.grid(row=0, column=1, sticky="w", padx=(0, 20), pady=(24, 0))
        self.lbl_display_name = ctk.CTkLabel(name_frame, text=self._profile.get("full_name", "User"), font=ctk.CTkFont("Segoe UI", 22, "bold"), text_color=self.TEXT_WHITE)
        self.lbl_display_name.pack(anchor="w")
        
        status_frame = ctk.CTkFrame(name_frame, fg_color="transparent")
        status_frame.pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(status_frame, text="●", font=ctk.CTkFont("Segoe UI", 12), text_color=self.GREEN).pack(side="left")
        ctk.CTkLabel(status_frame, text=f"  {self._profile.get('status', 'Active')} User", font=ctk.CTkFont("Segoe UI", 12), text_color=self.GREEN).pack(side="left")
        ctk.CTkLabel(name_frame, text=f"📅  Member since {self._profile.get('member_since', '')}", font=ctk.CTkFont("Segoe UI", 12), text_color=self.TEXT_MUTED).pack(anchor="w", pady=(6, 0))

        quick_frame = ctk.CTkFrame(card, fg_color="transparent")
        quick_frame.grid(row=0, column=2, sticky="e", padx=28, pady=24)
        self.lbl_quick_email = self._quick_stat(quick_frame, 0, "✉", "Email", self._profile.get("email", ""))
        self.lbl_quick_username = self._quick_stat(quick_frame, 1, "👤", "Username", self._profile.get("username", ""))
        self._quick_stat(quick_frame, 2, "📅", "Member Since", self._profile.get("member_since", ""))

    def _quick_stat(self, parent, col, icon, label, value):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=col, padx=20)
        ctk.CTkLabel(frame, text=icon, font=ctk.CTkFont("Segoe UI", 20), text_color=self.ACCENT).pack()
        ctk.CTkLabel(frame, text=label, font=ctk.CTkFont("Segoe UI", 11), text_color=self.TEXT_MUTED).pack(pady=(4, 0))
        val_lbl = ctk.CTkLabel(frame, text=value, font=ctk.CTkFont("Segoe UI", 12, "bold"), text_color=self.TEXT_WHITE)
        val_lbl.pack()
        return val_lbl

    def _build_info_card(self, parent):
        card = ctk.CTkFrame(parent, fg_color=self.CARD_BG, corner_radius=12, border_width=1, border_color=self.CARD_BORDER)
        card.grid(row=2, column=0, sticky="ew", padx=28, pady=(16, 28))
        card.grid_columnconfigure(0, weight=1)

        # ── Header & Edit Button ──
        header_row = ctk.CTkFrame(card, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 4))
        header_row.grid_columnconfigure(1, weight=1)

        left = ctk.CTkFrame(header_row, fg_color="transparent")
        left.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(left, text="👤", font=ctk.CTkFont("Segoe UI", 18), text_color=self.ACCENT).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(left, text="Profile Information", font=ctk.CTkFont("Segoe UI", 15, "bold"), text_color=self.TEXT_WHITE).pack(side="left")

        self.btn_edit = ctk.CTkButton(
            header_row, text="✏  Edit Profile", font=ctk.CTkFont("Segoe UI", 12), height=34, width=130,
            fg_color="transparent", hover_color=self.ACCENT_HOVER, text_color=self.ACCENT,
            corner_radius=8, border_width=1, border_color=self.ACCENT, command=self._toggle_edit_mode
        )
        self.btn_edit.grid(row=0, column=1, sticky="e")

        ctk.CTkFrame(card, fg_color=self.CARD_BORDER, height=1).grid(row=1, column=0, sticky="ew", padx=20, pady=(4, 12))

        # ── Form Fields ──
        form = ctk.CTkFrame(card, fg_color="transparent")
        form.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        form.grid_columnconfigure((0, 1), weight=1)

        self._build_text_field(form, 0, 0, "Full Name", "full_name")
        self._build_text_field(form, 0, 1, "Username", "username")
        self._build_text_field(form, 1, 0, "Email Address", "email")
        self._build_text_field(form, 1, 1, "Phone Number", "phone")
        self._build_dob_field(form, 2, 0)
        self._build_gender_field(form, 2, 1)
        self._build_text_field(form, 3, 0, "Address", "address", icon="📍")
        self._build_text_field(form, 3, 1, "Password", "password", icon="🔒", is_password=True)

        # ── Bottom Action & Message Area ──
        self.action_row = ctk.CTkFrame(card, fg_color="transparent")
        self.action_row.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))
        self.action_row.grid_columnconfigure(0, weight=1) 
        
        self.btns_container = ctk.CTkFrame(self.action_row, fg_color="transparent")
        self.btns_container.grid(row=0, column=0, sticky="e")

        self.btn_cancel = ctk.CTkButton(
            self.btns_container, text="Cancel", font=ctk.CTkFont("Segoe UI", 13), height=40, width=110,
            fg_color=self.ENTRY_BG, hover_color=self.CARD_BORDER, text_color=self.TEXT_LABEL,
            corner_radius=8, border_width=1, border_color=self.CARD_BORDER, command=self._cancel_edit
        )
        self.btn_cancel.pack(side="left", padx=(0, 10))

        self.btn_update_pwd = ctk.CTkButton(
            self.btns_container, text="🔑 Update Password", font=ctk.CTkFont("Segoe UI", 13, "bold"), height=40, width=150,
            fg_color="transparent", hover_color=self.CARD_BORDER, text_color=self.ACCENT,
            corner_radius=8, border_width=1, border_color=self.ACCENT, command=self._validate_and_confirm_password
        )
        self.btn_update_pwd.pack(side="left", padx=(0, 10))

        self.btn_save = ctk.CTkButton(
            self.btns_container, text="💾  Save Changes", font=ctk.CTkFont("Segoe UI", 13, "bold"), height=40, width=150,
            fg_color=self.ACCENT, hover_color=self.ACCENT_HOVER, text_color=self.TEXT_WHITE,
            corner_radius=8, command=self._validate_and_confirm
        )
        self.btn_save.pack(side="left")
        
        self.btns_container.grid_remove()

    # ──────────────────────────────────────────────────────────────────
    #  Field Builders
    # ──────────────────────────────────────────────────────────────────
    def _build_text_field(self, parent, row, col, label, var_key, icon=None, is_password=False):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=col, sticky="ew", padx=(0, 12) if col == 0 else (12, 0), pady=(0, 14))
        frame.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(frame, text=label, font=ctk.CTkFont("Segoe UI", 12), text_color=self.TEXT_LABEL).grid(row=0, column=0, sticky="w", pady=(0, 4))
        
        entry = ctk.CTkEntry(
            frame, textvariable=self.vars[var_key], font=ctk.CTkFont("Segoe UI", 13),
            fg_color=self.ENTRY_BG, border_width=0, text_color=self.TEXT_MUTED, height=44, corner_radius=8,
            state="disabled", show="•" if is_password else ""
        )
        entry.grid(row=1, column=0, sticky="ew")
        self.form_widgets[var_key] = entry

    def _build_gender_field(self, parent, row, col):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=col, sticky="ew", padx=(12, 0), pady=(0, 14))
        frame.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(frame, text="Gender", font=ctk.CTkFont("Segoe UI", 12), text_color=self.TEXT_LABEL).grid(row=0, column=0, sticky="w", pady=(0, 4))
        
        self.gender_entry = ctk.CTkEntry(
            frame, textvariable=self.vars["gender"], font=ctk.CTkFont("Segoe UI", 13),
            fg_color=self.ENTRY_BG, border_width=0, text_color=self.TEXT_MUTED, height=44, corner_radius=8, state="disabled"
        )
        self.gender_entry.grid(row=1, column=0, sticky="ew")
        
        self.gender_dropdown = ctk.CTkOptionMenu(
            frame, variable=self.vars["gender"], values=["Male", "Female", "Other"],
            font=ctk.CTkFont("Segoe UI", 13), fg_color=self.ENTRY_BG, button_color=self.ENTRY_BG,
            button_hover_color=self.CARD_BORDER, height=44, corner_radius=8
        )
        self.form_widgets["gender"] = {"entry": self.gender_entry, "dropdown": self.gender_dropdown}

    def _build_dob_field(self, parent, row, col):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=col, sticky="ew", padx=(0, 12), pady=(0, 14))
        frame.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(frame, text="Date of Birth 📅", font=ctk.CTkFont("Segoe UI", 12), text_color=self.TEXT_LABEL).grid(row=0, column=0, sticky="w", pady=(0, 4))
        
        self.dob_read_entry = ctk.CTkEntry(
            frame, font=ctk.CTkFont("Segoe UI", 13), fg_color=self.ENTRY_BG, border_width=0, 
            text_color=self.TEXT_MUTED, height=44, corner_radius=8, state="disabled"
        )
        self.dob_read_entry.insert(0, self._profile.get("date_of_birth", "15 Mar 2002"))
        self.dob_read_entry.grid(row=1, column=0, sticky="ew")

        self.dob_edit_frame = ctk.CTkFrame(frame, fg_color="transparent")
        self.dob_edit_frame.grid_columnconfigure((0,1,2), weight=1)
        
        d_menu = ctk.CTkOptionMenu(self.dob_edit_frame, variable=self.vars["dob_day"], values=[str(i).zfill(2) for i in range(1, 32)], fg_color=self.ENTRY_BG, button_color=self.ENTRY_BG, height=44)
        m_menu = ctk.CTkOptionMenu(self.dob_edit_frame, variable=self.vars["dob_month"], values=["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], fg_color=self.ENTRY_BG, button_color=self.ENTRY_BG, height=44)
        y_menu = ctk.CTkOptionMenu(self.dob_edit_frame, variable=self.vars["dob_year"], values=[str(i) for i in range(2010, 1950, -1)], fg_color=self.ENTRY_BG, button_color=self.ENTRY_BG, height=44)
        
        d_menu.grid(row=0, column=0, sticky="ew", padx=(0,4))
        m_menu.grid(row=0, column=1, sticky="ew", padx=4)
        y_menu.grid(row=0, column=2, sticky="ew", padx=(4,0))

        self.form_widgets["dob"] = {"read": self.dob_read_entry, "edit": self.dob_edit_frame}

    # ──────────────────────────────────────────────────────────────────
    #  State Toggles
    # ──────────────────────────────────────────────────────────────────
    def _toggle_edit_mode(self):
        self.is_editing = True
        self.btn_edit.grid_remove()
        self.btns_container.grid()
        self.vars["password"].set("") 

        for key, widget in self.form_widgets.items():
            if key == "gender":
                widget["entry"].grid_remove()
                widget["dropdown"].grid(row=1, column=0, sticky="ew")
            elif key == "dob":
                widget["read"].grid_remove()
                widget["edit"].grid(row=1, column=0, sticky="ew")
            else:
                widget.configure(state="normal", border_width=1, text_color=self.TEXT_WHITE)

    def _cancel_edit(self):
        self.is_editing = False
        self.btns_container.grid_remove()
        self.btn_edit.grid()
        self._update_form_vars()

        for key, widget in self.form_widgets.items():
            if key == "gender":
                widget["dropdown"].grid_remove()
                widget["entry"].grid()
            elif key == "dob":
                widget["edit"].grid_remove()
                widget["read"].grid()
            else:
                widget.configure(state="disabled", border_width=0, text_color=self.TEXT_MUTED)

    def _update_form_vars(self):
        self.vars["full_name"].set(self._profile.get("full_name", ""))
        self.vars["username"].set(self._profile.get("username", ""))
        self.vars["email"].set(self._profile.get("email", ""))
        self.vars["phone"].set(self._profile.get("phone", ""))
        self.vars["address"].set(self._profile.get("address", ""))
        self.vars["password"].set("••••••••")
        self.vars["gender"].set(self._profile.get("gender", "Male"))
        dob_parts = self._profile.get("date_of_birth", "15 Mar 2002").split()
        if len(dob_parts) == 3:
            self.vars["dob_day"].set(dob_parts[0])
            self.vars["dob_month"].set(dob_parts[1])
            self.vars["dob_year"].set(dob_parts[2])
        self.dob_read_entry.configure(state="normal")
        self.dob_read_entry.delete(0, "end")
        self.dob_read_entry.insert(0, self._profile.get("date_of_birth", "15 Mar 2002"))
        self.dob_read_entry.configure(state="disabled")

    # ──────────────────────────────────────────────────────────────────
    #  Profile Info Update Flow
    # ──────────────────────────────────────────────────────────────────
    def _validate_and_confirm(self):
        from ui.dashboard.pages.custom_dialog import CustomDialog
        name = self.vars["full_name"].get().strip()
        if not name: return CustomDialog.show_error("Validation Error", "Full Name cannot be empty", parent=self.winfo_toplevel())
        if not re.match(r"^[a-zA-Z\s]{2,50}$", name): return CustomDialog.show_error("Validation Error", "Name must contain only letters and spaces (2-50 chars).", parent=self.winfo_toplevel())
        
        if not self.vars["username"].get().strip(): return CustomDialog.show_error("Validation Error", "Username cannot be empty", parent=self.winfo_toplevel())
        
        phone = self.vars["phone"].get().strip()
        if not re.match(r'^(?:\+92\s?3\d{2}|03\d{2})[-\s]?\d{7}$', phone):
            return CustomDialog.show_error("Validation Error", "Phone format: +92 3XX XXXXXXX or 03XX-XXXXXXX", parent=self.winfo_toplevel())
            
        email = self.vars["email"].get().strip()
        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email): 
            return CustomDialog.show_error("Validation Error", "Please enter a valid email address.", parent=self.winfo_toplevel())
            
        if not self.vars["address"].get().strip(): return CustomDialog.show_error("Validation Error", "Address cannot be empty", parent=self.winfo_toplevel())

        if CustomDialog.show_confirm("Save Changes?", "Your profile will be updated in the database.", parent=self.winfo_toplevel()):
            self.winfo_toplevel().show_loading("Updating Profile...", "Please wait while we save your changes.")
            self.after(100, self._execute_save)

    def _execute_save(self):
        new_dob = f"{self.vars['dob_day'].get()} {self.vars['dob_month'].get()} {self.vars['dob_year'].get()}"
        
        updated_data = {
            "full_name": self.vars["full_name"].get(),
            "username": self.vars["username"].get(),
            "email": self.vars["email"].get(),
            "phone": self.vars["phone"].get(),
            "date_of_birth": new_dob,
            "gender": self.vars["gender"].get(),
            "address": self.vars["address"].get(),
        }
        
        # ── Database Connection Hook ──
        success, message = update_profile(updated_data)
        
        def on_complete():
            from ui.dashboard.pages.custom_dialog import CustomDialog
            if success:
                self._profile.update(updated_data) # Update local cache
                self._update_identity_card_labels() # Rebuild identity card visually
                self._cancel_edit()
                if self.profile_updated_callback:
                    self.profile_updated_callback()
                CustomDialog.show_success("Success", "Profile updated successfully.", parent=self.winfo_toplevel())
            else:
                self.btns_container.grid()
                CustomDialog.show_error("Error", message, parent=self.winfo_toplevel())
                
        self.winfo_toplevel().complete_loading(on_complete)

    # ──────────────────────────────────────────────────────────────────
    #  Password Update Specific Flow
    # ──────────────────────────────────────────────────────────────────
    def _validate_and_confirm_password(self):
        from ui.dashboard.pages.custom_dialog import CustomDialog
        new_pwd = self.vars["password"].get().strip()
        
        if not new_pwd or new_pwd == "••••••••":
            return CustomDialog.show_error("Validation Error", "Please enter a new password to update.", parent=self.winfo_toplevel())
            
        if len(new_pwd) < 6:
            return CustomDialog.show_error("Validation Error", "Password must be at least 6 characters.", parent=self.winfo_toplevel())
            
        if CustomDialog.show_confirm("Change Password?", "Your account password will be updated.", parent=self.winfo_toplevel()):
            self.winfo_toplevel().show_loading("Updating Password...", "Securing your new credentials.")
            self.after(100, self._execute_password_save)

    def _execute_password_save(self):
        new_pwd = self.vars["password"].get()
        
        # ── Database Connection Hook for Password ──
        success, message = update_password(new_pwd) 
        
        def on_complete():
            from ui.dashboard.pages.custom_dialog import CustomDialog
            if success:
                self._cancel_edit()
                CustomDialog.show_success("Success", "Password updated successfully.", parent=self.winfo_toplevel())
            else:
                self.btns_container.grid()
                CustomDialog.show_error("Error", message, parent=self.winfo_toplevel())
                
        self.winfo_toplevel().complete_loading(on_complete)
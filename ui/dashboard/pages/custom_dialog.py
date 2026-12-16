import customtkinter as ctk

class CustomDialog(ctk.CTkToplevel):
    """
    Global reusable custom dialog replacing standard tkinter messageboxes.
    Ensures consistent theme, layout, centering, and keyboard support.
    """
    def __init__(self, title_text, message_text, dialog_type="info", parent=None):
        super().__init__(parent)
        self.title(title_text)
        self.geometry("400x280")
        self.resizable(False, False)
        if parent:
            self.transient(parent)
        
        self.result = False
        self.configure(fg_color="#0A1628")
        
        icons = {"success": "✅", "error": "❌", "warning": "⚠️", "info": "ℹ️", "confirm": "❓"}
        colors = {"success": "#1DB954", "error": "#E05555", "warning": "#F5A623", "info": "#1A6FDB", "confirm": "#1A6FDB"}
        
        # Top frame for icon
        icon_frame = ctk.CTkFrame(self, fg_color="transparent")
        icon_frame.pack(side="top", fill="x", pady=(20, 10))
        lbl_icon = ctk.CTkLabel(icon_frame, text=icons.get(dialog_type, "ℹ️"), font=ctk.CTkFont("Segoe UI", 36), text_color=colors.get(dialog_type, "#FFFFFF"))
        lbl_icon.pack()
        
        # Bottom frame for buttons - Locked position
        btn_frame = ctk.CTkFrame(self, fg_color="transparent", height=60)
        btn_frame.pack(side="bottom", fill="x", pady=(0, 20))
        btn_frame.pack_propagate(False)
        
        # Middle frame for text
        msg_frame = ctk.CTkFrame(self, fg_color="transparent")
        msg_frame.pack(side="top", fill="both", expand=True, padx=20)
        lbl_msg = ctk.CTkLabel(msg_frame, text=message_text, font=ctk.CTkFont("Segoe UI", 13), text_color="#FFFFFF", wraplength=340, justify="center")
        lbl_msg.pack(expand=True)
        
        if dialog_type == "confirm":
            btn_no = ctk.CTkButton(btn_frame, text="No", width=120, height=40, fg_color="#0D1F3C", hover_color="#1A3A6B", text_color="#AABBCC", command=self._on_no)
            btn_no.pack(side="left", padx=(30, 10), expand=True, anchor="e")
            btn_yes = ctk.CTkButton(btn_frame, text="Yes", width=120, height=40, fg_color="#1A6FDB", hover_color="#1558B0", text_color="#FFFFFF", command=self._on_yes)
            btn_yes.pack(side="right", padx=(10, 30), expand=True, anchor="w")
            self.bind("<Return>", lambda e: self._on_yes())
            self.bind("<Escape>", lambda e: self._on_no())
        else:
            btn_ok = ctk.CTkButton(btn_frame, text="OK", width=140, height=40, fg_color=colors.get(dialog_type, "#1A6FDB"), hover_color="#1558B0", text_color="#FFFFFF", command=self._on_yes)
            btn_ok.pack(expand=True)
            self.bind("<Return>", lambda e: self._on_yes())
            self.bind("<Escape>", lambda e: self._on_yes())
            
        self.update_idletasks()
        self._center_dialog(parent)
        self.grab_set()
        self.focus_force()
        self.wait_window(self)
        
    def _center_dialog(self, parent):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        if parent and parent.winfo_viewable():
            x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (width // 2)
            y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (height // 2)
        else:
            x = (self.winfo_screenwidth() // 2) - (width // 2)
            y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"+{int(x)}+{int(y)}")
        
    def _on_yes(self):
        self.result = True
        self.destroy()
        
    def _on_no(self):
        self.result = False
        self.destroy()
        
    @classmethod
    def show_success(cls, title, message, parent=None):
        cls(title, message, "success", parent)
        
    @classmethod
    def show_error(cls, title, message, parent=None):
        cls(title, message, "error", parent)
        
    @classmethod
    def show_warning(cls, title, message, parent=None):
        cls(title, message, "warning", parent)
        
    @classmethod
    def show_confirm(cls, title, message, parent=None):
        dlg = cls(title, message, "confirm", parent)
        return dlg.result
        
    @classmethod
    def show_info(cls, title, message, parent=None):
        cls(title, message, "info", parent)
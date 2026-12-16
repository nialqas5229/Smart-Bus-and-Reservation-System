import customtkinter as ctk

class LoadingOverlay(ctk.CTkFrame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="#020B2D", **kwargs)
        
        self.center_frame = ctk.CTkFrame(self, fg_color="#0A1628", corner_radius=12, border_width=1, border_color="#1A3A6B")
        self.center_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        self.label = ctk.CTkLabel(self.center_frame, text="Please Wait...", font=ctk.CTkFont("Segoe UI", 16, "bold"), text_color="#FFFFFF")
        self.label.pack(pady=(24, 8), padx=48)
        
        self.sub_label = ctk.CTkLabel(self.center_frame, text="Processing your request...", font=ctk.CTkFont("Segoe UI", 12), text_color="#8899AA")
        self.sub_label.pack(pady=(0, 16), padx=48)
        
        self.progress = ctk.CTkProgressBar(self.center_frame, width=200, mode="indeterminate", progress_color="#1A6FDB", fg_color="#0D1F3C")
        self.progress.pack(pady=(0, 24), padx=48)
        self.progress.start()
        
    def show(self, text="Please Wait...", subtext="Processing your request..."):
        self.label.configure(text=text)
        self.sub_label.configure(text=subtext)
        self.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.tkraise()
        
    def hide(self):
        self.place_forget()
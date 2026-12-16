import customtkinter as ctk
import time

from ui.auth.login_page   import LoginPage
from ui.auth.signup_page  import SignupPage
from ui.dashboard.pages.loading_overlay import LoadingOverlay


# ── Global appearance ──────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    """
    Single application window.
    Manages frame switching between LoginPage, SignupPage,
    and DashboardFrame.  No other windows are ever created.
    """

    BG = "#020B2D"   # deep navy — matches all pages

    def __init__(self):
        super().__init__()

        # ── Window setup ───────────────────────────────
        self.title("Smart Bus Ticket Reservation System")
        self.configure(fg_color=self.BG)

        # User resize kar sakta hai
        self.resizable(True, True)

        # Window ko pehle normal banao
        self.geometry("1200x700")

        # App load hone ke baad maximize karo
        self.after(100, self._maximize_window)

        # ── Root grid – single cell, fills entire window ───────────────
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # ── Auth frames (always built upfront) ────────────────────────
        self.login_frame  = LoginPage(
            self,
            switch_to_signup_callback=self._show_signup,
            switch_to_dashboard_callback=self._show_dashboard   # ← new
        )
        self.signup_frame = SignupPage(
            self,
            switch_to_login_callback=self._show_login
        )

        self.login_frame.grid( row=0, column=0, sticky="nsew")
        self.signup_frame.grid(row=0, column=0, sticky="nsew")

        # Dashboard is created lazily on first login (see _show_dashboard)
        self._dashboard_frame = None

        # Global Loading Overlay
        self.loading_overlay = LoadingOverlay(self)

        # Show login first
        self._show_login()
    def _maximize_window(self):
        try:
            # Windows
            self.state("zoomed")
        except Exception:
            # Fallback
            width = self.winfo_screenwidth()
            height = self.winfo_screenheight()
            self.geometry(f"{width}x{height}+0+0")
    # ──────────────────────────────────────────────────────────────────
    #  Frame switching
    # ──────────────────────────────────────────────────────────────────
    def _show_login(self):
        """Raise the login frame on top."""
        self.login_frame.tkraise()
        self.bind('<Return>', lambda e: self.login_frame._on_login())
        self.bind('<Escape>', lambda e: self.login_frame._on_exit())
        self.bind('<Control-s>', lambda e: self._show_signup())

    def _show_signup(self):
        """Raise the signup frame on top."""
        self.signup_frame.tkraise()
        self.bind('<Return>', lambda e: self.signup_frame._on_create_account())
        self.bind('<Escape>', lambda e: self._show_login())
        self.unbind('<Control-s>')

    def _show_dashboard(self):
        """
        Lazy-create DashboardFrame on the very first login, then raise it.
        Lazy creation keeps startup fast and ensures the session is already
        populated before the dashboard reads it.
        """
        self.unbind('<Return>')
        self.unbind('<Escape>')
        self.unbind('<Control-s>')
        if self._dashboard_frame is None:
            from ui.dashboard.dashboard_frame import DashboardFrame
            self._dashboard_frame = DashboardFrame(
                self,
                switch_to_login_callback=self._on_logout
            )
            self._dashboard_frame.grid(row=0, column=0, sticky="nsew")

        self._dashboard_frame.open_home()
        self._dashboard_frame.tkraise()

    def _on_logout(self):
        """
        Called by DashboardFrame when the user clicks Logout.
        Destroys the dashboard so a fresh one is built on the next login
        (avoids stale session data being rendered).
        """
        if self._dashboard_frame is not None:
            self._dashboard_frame.destroy()
            self._dashboard_frame = None

        self._show_login()

    def show_loading(self, text="Please Wait...", subtext="Processing your request..."):
        self._loading_start_time = time.time()
        self.loading_overlay.show(text, subtext)

    def hide_loading(self):
        self.loading_overlay.hide()

    def complete_loading(self, callback=None):
        """Ensures the loading overlay is visible for at least 3 seconds, then hides and executes callback."""
        if not hasattr(self, '_loading_start_time'):
            self.hide_loading()
            self.refresh_notification_badge()
            if callback: callback()
            return
            
        elapsed = time.time() - self._loading_start_time
        remaining = 3.0 - elapsed
        
        def _finish():
            self.hide_loading()
            self.refresh_notification_badge()
            if callback: callback()
            
        if remaining > 0:
            self.after(int(remaining * 1000), _finish)
        else:
            _finish()
            
    def refresh_notification_badge(self):
        """Trigger a refresh of the notification badge in the dashboard."""
        if hasattr(self, '_dashboard_frame') and self._dashboard_frame is not None:
            self._dashboard_frame.refresh_notification_badge()

# ── Entry point ────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = App()
    app.mainloop()
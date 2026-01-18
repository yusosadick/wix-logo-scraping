"""GUI interface for Wix Logo Extractor"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
from typing import List, Dict, Any, Optional, Callable
from src.config_manager import ConfigManager
from src.auth import SessionManager
from src.logo_discovery import LogoDiscovery
from src.downloader import LogoDownloader
from src.file_manager import FileOrganizer
from utils.logger import get_logger

logger = get_logger()


class LogoExtractorGUI:
    """Main GUI application for Wix Logo Extractor"""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize GUI
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.root = tk.Tk()
        self.root.title("Wix Logo Extractor")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Application state
        self.logos: List[Dict[str, Any]] = []
        self.selected_logos: List[str] = []
        self.session_manager: Optional[SessionManager] = None
        self.logo_discovery: Optional[LogoDiscovery] = None
        self.downloader: Optional[LogoDownloader] = None
        self.file_organizer: Optional[FileOrganizer] = None
        self.is_downloading = False
        
        # Setup GUI
        self._create_widgets()
        self._check_session()
    
    def _create_widgets(self):
        """Create GUI widgets"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Header frame
        header_frame = ttk.Frame(main_frame)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        header_frame.columnconfigure(1, weight=1)
        
        ttk.Label(header_frame, text="Wix Logo Extractor", 
                 font=("Arial", 16, "bold")).grid(row=0, column=0, sticky=tk.W)
        
        # Settings button
        ttk.Button(header_frame, text="Settings", 
                  command=self._open_settings).grid(row=0, column=2, padx=(10, 0))
        
        # Refresh button
        ttk.Button(header_frame, text="Refresh Logos", 
                  command=self._refresh_logos).grid(row=0, column=3, padx=(10, 0))
        
        # Status frame
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        status_frame.columnconfigure(1, weight=1)
        
        ttk.Label(status_frame, text="Status:").grid(row=0, column=0, sticky=tk.W)
        self.status_label = ttk.Label(status_frame, text="Ready", foreground="green")
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, 
                                           maximum=100, length=200)
        self.progress_bar.grid(row=0, column=2, padx=(20, 0))
        
        # Logo list frame
        list_frame = ttk.LabelFrame(main_frame, text="Your Logos", padding="10")
        list_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # Scrollable logo list
        canvas = tk.Canvas(list_frame, bg="white")
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        self.logo_list_frame = ttk.Frame(canvas)
        
        self.logo_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.logo_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        list_frame.rowconfigure(0, weight=1)
        list_frame.columnconfigure(0, weight=1)
        
        self.logo_canvas = canvas
        
        # Select all/none buttons
        select_frame = ttk.Frame(main_frame)
        select_frame.grid(row=3, column=0, sticky=tk.W, pady=(0, 10))
        
        ttk.Button(select_frame, text="Select All", 
                  command=self._select_all).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(select_frame, text="Select None", 
                  command=self._select_none).pack(side=tk.LEFT)
        
        # Download button
        self.download_button = ttk.Button(main_frame, text="Download Selected Logos", 
                                          command=self._start_download, state=tk.DISABLED)
        self.download_button.grid(row=4, column=0, pady=(0, 10))
        
        # Log output
        log_frame = ttk.LabelFrame(main_frame, text="Log Output", padding="10")
        log_frame.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.log_text.config(state=tk.DISABLED)
    
    def _log(self, message: str, level: str = "INFO"):
        """Add message to log output"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"[{level}] {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        logger.info(message)
    
    def _update_status(self, message: str, color: str = "green"):
        """Update status label"""
        self.status_label.config(text=message, foreground=color)
    
    def _check_session(self):
        """Check and validate session"""
        self._log("Checking session...")
        self._update_status("Validating session...", "orange")
        
        cookies = self.config.get_cookies()
        if not cookies.get('wixSession'):
            self._log("No session cookies found. Please configure in Settings.", "WARNING")
            self._update_status("No session configured", "red")
            return
        
        try:
            self.session_manager = SessionManager(cookies, self.config.get("base_url"))
            is_valid, error = self.session_manager.validate_session()
            
            if is_valid:
                self._log("Session validated successfully")
                self._update_status("Session valid", "green")
                self._initialize_components()
                self._refresh_logos()
            else:
                self._log(f"Session validation failed: {error}", "ERROR")
                self._update_status("Session invalid", "red")
        
        except Exception as e:
            self._log(f"Error checking session: {e}", "ERROR")
            self._update_status("Error", "red")
    
    def _initialize_components(self):
        """Initialize discovery and downloader components"""
        api_base_url = self.config.get("api_base_url")
        output_dir = self.config.get("output_dir", "downloads")
        request_settings = self.config.get_request_settings()
        
        self.logo_discovery = LogoDiscovery(self.session_manager, api_base_url)
        self.file_organizer = FileOrganizer(output_dir)
        self.downloader = LogoDownloader(
            self.session_manager,
            self.file_organizer,
            delay=request_settings.get("delay_between_requests", 0.5),
            max_retries=request_settings.get("max_retries", 3),
            timeout=request_settings.get("timeout", 30)
        )
        
        # Set progress callback
        self.downloader.set_progress_callback(self._update_download_progress)
    
    def _refresh_logos(self):
        """Refresh logo list"""
        if not self.logo_discovery:
            self._log("Please configure session first", "ERROR")
            return
        
        self._log("Fetching logos...")
        self._update_status("Fetching logos...", "orange")
        self.download_button.config(state=tk.DISABLED)
        
        def fetch_thread():
            try:
                logos = self.logo_discovery.discover_logos()
                self.root.after(0, lambda: self._display_logos(logos))
            except Exception as e:
                self.root.after(0, lambda: self._log(f"Error fetching logos: {e}", "ERROR"))
                self.root.after(0, lambda: self._update_status("Error fetching logos", "red"))
        
        threading.Thread(target=fetch_thread, daemon=True).start()
    
    def _display_logos(self, logos: List[Dict[str, Any]]):
        """Display logos in the list"""
        self.logos = logos
        
        # Clear existing widgets
        for widget in self.logo_list_frame.winfo_children():
            widget.destroy()
        
        if not logos:
            ttk.Label(self.logo_list_frame, text="No logos found").pack(pady=10)
            self._log("No logos found", "WARNING")
            self._update_status("No logos found", "orange")
            return
        
        self._log(f"Found {len(logos)} logos")
        self._update_status(f"Found {len(logos)} logos", "green")
        
        # Create checkbox for each logo
        self.logo_vars = {}
        for logo in logos:
            var = tk.BooleanVar()
            self.logo_vars[logo['id']] = var
            
            frame = ttk.Frame(self.logo_list_frame)
            frame.pack(fill=tk.X, pady=2)
            
            checkbox = ttk.Checkbutton(frame, text=logo['name'], variable=var,
                                       command=self._update_download_button)
            checkbox.pack(side=tk.LEFT)
            
            # Status label
            status_text = f"({logo.get('status', 'unknown')})"
            if logo.get('purchased'):
                status_text += " [Purchased]"
            ttk.Label(frame, text=status_text, foreground="gray").pack(side=tk.LEFT, padx=(10, 0))
        
        self._update_download_button()
    
    def _select_all(self):
        """Select all logos"""
        for var in self.logo_vars.values():
            var.set(True)
        self._update_download_button()
    
    def _select_none(self):
        """Deselect all logos"""
        for var in self.logo_vars.values():
            var.set(False)
        self._update_download_button()
    
    def _update_download_button(self):
        """Update download button state"""
        selected_count = sum(1 for var in self.logo_vars.values() if var.get())
        if selected_count > 0 and not self.is_downloading:
            self.download_button.config(state=tk.NORMAL, 
                                       text=f"Download Selected ({selected_count})")
        else:
            self.download_button.config(state=tk.DISABLED)
    
    def _start_download(self):
        """Start downloading selected logos"""
        selected_ids = [logo_id for logo_id, var in self.logo_vars.items() if var.get()]
        
        if not selected_ids:
            messagebox.showwarning("No Selection", "Please select at least one logo")
            return
        
        self.is_downloading = True
        self.download_button.config(state=tk.DISABLED, text="Downloading...")
        self._update_status("Downloading...", "orange")
        self.progress_var.set(0)
        
        def download_thread():
            try:
                selected_logos = [logo for logo in self.logos if logo['id'] in selected_ids]
                total = len(selected_logos)
                
                for idx, logo in enumerate(selected_logos, 1):
                    self.root.after(0, lambda l=logo: self._log(f"Downloading: {l['name']}"))
                    
                    # Get logo details
                    logo_details = self.logo_discovery.get_logo_details(logo['id'])
                    
                    if logo_details:
                        # Download logo
                        download_preferences = self.config.get_download_preferences()
                        result = self.downloader.download_logo(
                            logo['name'], logo_details, download_preferences
                        )
                        
                        if result['success']:
                            self.root.after(0, lambda r=result: self._log(
                                f"✓ {r['logo_name']}: {r['downloaded']} files downloaded"
                            ))
                        else:
                            self.root.after(0, lambda r=result: self._log(
                                f"✗ {r['logo_name']}: {r['failed']} files failed", "ERROR"
                            ))
                    else:
                        self.root.after(0, lambda l=logo: self._log(
                            f"✗ Could not fetch details for {l['name']}", "ERROR"
                        ))
                    
                    # Update progress
                    progress = (idx / total) * 100
                    self.root.after(0, lambda p=progress: self.progress_var.set(p))
                
                self.root.after(0, lambda: self._download_complete())
            
            except Exception as e:
                self.root.after(0, lambda: self._log(f"Download error: {e}", "ERROR"))
                self.root.after(0, lambda: self._download_complete())
        
        threading.Thread(target=download_thread, daemon=True).start()
    
    def _update_download_progress(self, logo_name: str, current: int, total: int):
        """Update progress for individual logo download"""
        # This is called from downloader callback
        pass
    
    def _download_complete(self):
        """Handle download completion"""
        self.is_downloading = False
        self.progress_var.set(100)
        self._update_status("Download complete", "green")
        self._update_download_button()
        messagebox.showinfo("Complete", "Logo download completed!")
    
    def _open_settings(self):
        """Open settings dialog"""
        dialog = SettingsDialog(self.root, self.config)
        self.root.wait_window(dialog.dialog)
        
        # Reload config and reinitialize if cookies changed
        if dialog.config_updated:
            self.config.load()
            self._check_session()
    
    def run(self):
        """Start GUI main loop"""
        self.root.mainloop()


class SettingsDialog:
    """Settings configuration dialog"""
    
    def __init__(self, parent, config_manager: ConfigManager):
        """
        Initialize settings dialog
        
        Args:
            parent: Parent window
            config_manager: Configuration manager
        """
        self.config = config_manager
        self.config_updated = False
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Settings")
        self.dialog.geometry("600x500")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Main frame
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Cookies section
        cookies_frame = ttk.LabelFrame(main_frame, text="Session Cookies", padding="10")
        cookies_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        ttk.Label(cookies_frame, text="wixSession:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.wix_session_var = tk.StringVar(value=config_manager.get("cookies.wixSession", ""))
        ttk.Entry(cookies_frame, textvariable=self.wix_session_var, width=60).grid(
            row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5
        )
        
        ttk.Label(cookies_frame, text="XSRF-TOKEN:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.xsrf_token_var = tk.StringVar(value=config_manager.get("cookies.XSRF-TOKEN", ""))
        ttk.Entry(cookies_frame, textvariable=self.xsrf_token_var, width=60).grid(
            row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5
        )
        
        ttk.Label(cookies_frame, text="wixClientId:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.client_id_var = tk.StringVar(value=config_manager.get("cookies.wixClientId", ""))
        ttk.Entry(cookies_frame, textvariable=self.client_id_var, width=60).grid(
            row=2, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5
        )
        
        cookies_frame.columnconfigure(1, weight=1)
        
        # Help text
        help_text = scrolledtext.ScrolledText(main_frame, height=8, wrap=tk.WORD)
        help_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        help_text.insert("1.0", 
            "How to get cookies:\n"
            "1. Open your browser and log into Wix\n"
            "2. Press F12 to open Developer Tools\n"
            "3. Go to Application/Storage → Cookies → https://www.wix.com\n"
            "4. Copy the values for wixSession, XSRF-TOKEN, and wixClientId\n"
            "5. Paste them in the fields above"
        )
        help_text.config(state=tk.DISABLED)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Save", command=self._save).pack(side=tk.RIGHT, padx=(10, 0))
        ttk.Button(button_frame, text="Cancel", command=self.dialog.destroy).pack(side=tk.RIGHT)
    
    def _save(self):
        """Save settings"""
        cookies = {
            'wixSession': self.wix_session_var.get().strip(),
            'XSRF-TOKEN': self.xsrf_token_var.get().strip(),
            'wixClientId': self.client_id_var.get().strip()
        }
        
        if self.config.set_cookies(cookies):
            if self.config.save():
                self.config_updated = True
                messagebox.showinfo("Success", "Settings saved successfully!")
                self.dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to save settings")
        else:
            messagebox.showwarning("Warning", "Missing required cookies. Settings not saved.")

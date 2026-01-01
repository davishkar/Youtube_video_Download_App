import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import sys
import subprocess
import json
import re
import signal
import time
from pathlib import Path
from datetime import datetime

class FastHDVideoDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("Fast HD Video Downloader Pro")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # Set modern theme and colors
        self.setup_theme()
        
        # Variables
        self.url_var = tk.StringVar()
        self.save_path_var = tk.StringVar(value=str(Path.home() / "Downloads"))
        self.quality_var = tk.StringVar(value="1080p (Full HD)")
        self.progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Ready for download")
        self.speed_var = tk.StringVar(value="")
        self.eta_var = tk.StringVar(value="")
        self.file_size_var = tk.StringVar(value="")
        
        # Download control variables
        self.download_in_progress = False
        self.download_paused = False
        self.download_process = None
        self.download_thread = None
        self.download_completed = False
        
        # Video info storage
        self.video_info = {}
        
        # Check if yt-dlp is available
        self.check_dependencies()
        
        # Create modern GUI
        self.create_widgets()
        
    def setup_theme(self):
        """Setup modern dark theme"""
        self.colors = {
            'bg': '#1e1e1e',
            'fg': '#ffffff',
            'accent': '#0078d4',
            'success': '#107c10',
            'warning': '#ffb900',
            'error': '#d13438',
            'card': '#2d2d2d',
            'border': '#404040'
        }
        
        style = ttk.Style()
        self.root.configure(bg=self.colors['bg'])
        
        # Configure modern styles
        style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Modern.TFrame', background=self.colors['bg'])
        style.configure('Card.TFrame', background=self.colors['card'], relief='flat', borderwidth=1)
        style.configure('Modern.TLabel', background=self.colors['bg'], foreground=self.colors['fg'])
        style.configure('Title.TLabel', background=self.colors['bg'], foreground=self.colors['accent'], font=('Segoe UI', 16, 'bold'))
        style.configure('Subtitle.TLabel', background=self.colors['bg'], foreground=self.colors['fg'], font=('Segoe UI', 10))
        style.configure('Success.TLabel', background=self.colors['bg'], foreground=self.colors['success'])
        style.configure('Warning.TLabel', background=self.colors['bg'], foreground=self.colors['warning'])
        style.configure('Error.TLabel', background=self.colors['bg'], foreground=self.colors['error'])
        
        # Button styles
        style.configure('Accent.TButton', background=self.colors['accent'], foreground='white', font=('Segoe UI', 10, 'bold'))
        style.configure('Success.TButton', background=self.colors['success'], foreground='white')
        style.configure('Warning.TButton', background=self.colors['warning'], foreground='black')
        style.configure('Danger.TButton', background=self.colors['error'], foreground='white')
        
        # Entry and Combobox styles
        style.configure('Modern.TEntry', fieldbackground=self.colors['card'], foreground=self.colors['fg'], borderwidth=1)
        style.configure('Modern.TCombobox', fieldbackground=self.colors['card'], foreground=self.colors['fg'], borderwidth=1)
        
        # Progress bar
        style.configure('Modern.Horizontal.TProgressbar', background=self.colors['accent'], troughcolor=self.colors['card'])
        
    def check_dependencies(self):
        """Check if yt-dlp is installed"""
        try:
            result = subprocess.run(['yt-dlp', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode != 0:
                raise FileNotFoundError
        except (FileNotFoundError, subprocess.TimeoutExpired):
            messagebox.showerror(
                "Dependency Missing",
                "yt-dlp is not installed or not accessible.\n\n"
                "Please install it using:\n"
                "pip install yt-dlp\n\n"
                "For fastest downloads, also install:\n"
                "pip install aria2p"
            )
    
    def create_widgets(self):
        # Main container with padding
        main_container = ttk.Frame(self.root, style='Modern.TFrame', padding="20")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(6, weight=1)
        
        # Header section
        self.create_header(main_container)
        
        # URL input section
        self.create_url_section(main_container)
        
        # Video info section
        self.create_info_section(main_container)
        
        # Settings section
        self.create_settings_section(main_container)
        
        # Progress section
        self.create_progress_section(main_container)
        
        # Control buttons section
        self.create_controls_section(main_container)
        
        # Download log section
        self.create_log_section(main_container)
        
        # Status bar
        self.create_status_bar(main_container)
        
        # Bind events
        self.bind_events()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_header(self, parent):
        """Create modern header"""
        header_frame = ttk.Frame(parent, style='Modern.TFrame')
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        header_frame.columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(header_frame, text="⚡ Fast HD Video Downloader Pro", 
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, pady=(0, 5))
        
        # Subtitle
        subtitle_label = ttk.Label(header_frame, 
                                  text="Download videos in HD quality with maximum speed optimization",
                                  style='Subtitle.TLabel')
        subtitle_label.grid(row=1, column=0)
    
    def create_url_section(self, parent):
        """Create URL input section"""
        url_frame = ttk.LabelFrame(parent, text="  🔗 Video URL  ", padding="15", style='Card.TFrame')
        url_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        url_frame.columnconfigure(0, weight=1)
        
        # URL entry with button
        url_container = ttk.Frame(url_frame, style='Modern.TFrame')
        url_container.grid(row=0, column=0, sticky=(tk.W, tk.E))
        url_container.columnconfigure(0, weight=1)
        
        self.url_entry = ttk.Entry(url_container, textvariable=self.url_var, 
                                  font=('Segoe UI', 11), style='Modern.TEntry')
        self.url_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        self.info_btn = ttk.Button(url_container, text="🔍 Get Info", 
                                  command=self.get_video_info, width=15,
                                  style='Accent.TButton')
        self.info_btn.grid(row=0, column=1)
        
        # Placeholder text
        self.url_entry.insert(0, "Paste your video URL here...")
        self.url_entry.bind('<FocusIn>', self.clear_placeholder)
        self.url_entry.bind('<FocusOut>', self.add_placeholder)
    
    def create_info_section(self, parent):
        """Create video info section"""
        info_frame = ttk.LabelFrame(parent, text="  📺 Video Information  ", padding="15", style='Card.TFrame')
        info_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        info_frame.columnconfigure(0, weight=1)
        
        # Info display with modern text widget
        self.info_text = tk.Text(info_frame, height=4, state='disabled', 
                                font=('Segoe UI', 10), wrap=tk.WORD,
                                bg=self.colors['card'], fg=self.colors['fg'],
                                selectbackground=self.colors['accent'],
                                borderwidth=1, relief='flat')
        self.info_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Scrollbar
        info_scrollbar = ttk.Scrollbar(info_frame, orient="vertical", 
                                      command=self.info_text.yview)
        info_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.info_text.configure(yscrollcommand=info_scrollbar.set)
    
    def create_settings_section(self, parent):
        """Create settings section"""
        settings_frame = ttk.LabelFrame(parent, text="  ⚙️ Download Settings  ", padding="15", style='Card.TFrame')
        settings_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        settings_frame.columnconfigure(1, weight=1)
        
        # Quality selection
        ttk.Label(settings_frame, text="Quality:", 
                 font=('Segoe UI', 10), style='Modern.TLabel').grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.quality_combo = ttk.Combobox(settings_frame, textvariable=self.quality_var,
                                         values=["1080p (Full HD)", "720p (HD)", "480p (SD)", "Best Available"],
                                         state="readonly", width=20, font=('Segoe UI', 10),
                                         style='Modern.TCombobox')
        self.quality_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        # Save location
        ttk.Label(settings_frame, text="Save to:", 
                 font=('Segoe UI', 10), style='Modern.TLabel').grid(row=1, column=0, sticky=tk.W, pady=5)
        
        path_frame = ttk.Frame(settings_frame, style='Modern.TFrame')
        path_frame.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        path_frame.columnconfigure(0, weight=1)
        
        self.path_entry = ttk.Entry(path_frame, textvariable=self.save_path_var, 
                                   font=('Segoe UI', 10), style='Modern.TEntry')
        self.path_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        ttk.Button(path_frame, text="📁 Browse", 
                  command=self.browse_folder, width=12).grid(row=0, column=1)
    
    def create_progress_section(self, parent):
        """Create progress section"""
        progress_frame = ttk.LabelFrame(parent, text="  📊 Download Progress  ", padding="15", style='Card.TFrame')
        progress_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        progress_frame.columnconfigure(0, weight=1)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var,
                                          maximum=100, length=600, mode='determinate',
                                          style='Modern.Horizontal.TProgressbar')
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Progress info grid
        info_grid = ttk.Frame(progress_frame, style='Modern.TFrame')
        info_grid.grid(row=1, column=0, sticky=(tk.W, tk.E))
        info_grid.columnconfigure(0, weight=1)
        info_grid.columnconfigure(1, weight=1)
        
        # Status
        self.status_label = ttk.Label(info_grid, textvariable=self.status_var,
                                     font=('Segoe UI', 10), style='Modern.TLabel')
        self.status_label.grid(row=0, column=0, sticky=tk.W, pady=2)
        
        # Speed
        self.speed_label = ttk.Label(info_grid, textvariable=self.speed_var,
                                    font=('Segoe UI', 10, 'bold'), style='Success.TLabel')
        self.speed_label.grid(row=0, column=1, sticky=tk.E, pady=2)
        
        # ETA
        self.eta_label = ttk.Label(info_grid, textvariable=self.eta_var,
                                  font=('Segoe UI', 10), style='Warning.TLabel')
        self.eta_label.grid(row=1, column=0, sticky=tk.W, pady=2)
        
        # File size
        self.file_size_label = ttk.Label(info_grid, textvariable=self.file_size_var,
                                        font=('Segoe UI', 10), style='Modern.TLabel')
        self.file_size_label.grid(row=1, column=1, sticky=tk.E, pady=2)
    
    def create_controls_section(self, parent):
        """Create control buttons section"""
        controls_frame = ttk.Frame(parent, style='Modern.TFrame')
        controls_frame.grid(row=5, column=0, pady=(0, 15))
        
        # Main download button
        self.download_btn = ttk.Button(controls_frame, text="🚀 Start Download",
                                     command=self.start_download, width=20,
                                     style='Accent.TButton')
        self.download_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Pause/Resume button
        self.pause_btn = ttk.Button(controls_frame, text="⏸️ Pause",
                                   command=self.pause_download, width=12,
                                   style='Warning.TButton', state='disabled')
        self.pause_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Cancel button
        self.cancel_btn = ttk.Button(controls_frame, text="❌ Cancel",
                                    command=self.cancel_download, width=12,
                                    style='Danger.TButton', state='disabled')
        self.cancel_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Clear button
        self.clear_btn = ttk.Button(controls_frame, text="🗑️ Clear",
                                   command=self.clear_all, width=12)
        self.clear_btn.pack(side=tk.LEFT)
    
    def create_log_section(self, parent):
        """Create log section"""
        log_frame = ttk.LabelFrame(parent, text="  📝 Download Log  ", padding="15", style='Card.TFrame')
        log_frame.grid(row=6, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 15))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # Log text widget
        self.log_text = tk.Text(log_frame, height=8, state='disabled',
                               font=('Consolas', 9), wrap=tk.WORD,
                               bg=self.colors['card'], fg=self.colors['fg'],
                               selectbackground=self.colors['accent'],
                               borderwidth=1, relief='flat')
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar
        log_scrollbar = ttk.Scrollbar(log_frame, orient="vertical", 
                                     command=self.log_text.yview)
        log_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        # Log control buttons
        log_controls = ttk.Frame(log_frame, style='Modern.TFrame')
        log_controls.grid(row=1, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(log_controls, text="🗑️ Clear Log",
                  command=self.clear_log, width=15).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(log_controls, text="💾 Save Log",
                  command=self.save_log, width=15).pack(side=tk.LEFT)
    
    def create_status_bar(self, parent):
        """Create status bar"""
        status_frame = ttk.Frame(parent, style='Modern.TFrame')
        status_frame.grid(row=7, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        status_frame.columnconfigure(0, weight=1)
        
        # Status separator
        separator = ttk.Separator(status_frame, orient='horizontal')
        separator.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Status info
        status_info = ttk.Label(status_frame, 
                               text="Ready • Fast HD Video Downloader Pro v2.0",
                               font=('Segoe UI', 9), style='Modern.TLabel')
        status_info.grid(row=1, column=0, sticky=tk.W)
    
    def bind_events(self):
        """Bind keyboard events"""
        self.url_entry.bind('<Return>', lambda e: self.get_video_info())
        self.root.bind('<Control-q>', lambda e: self.on_closing())
        self.root.bind('<F5>', lambda e: self.get_video_info())
    
    def clear_placeholder(self, event):
        """Clear placeholder text"""
        if self.url_entry.get() == "Paste your video URL here...":
            self.url_entry.delete(0, tk.END)
    
    def add_placeholder(self, event):
        """Add placeholder text if empty"""
        if not self.url_entry.get():
            self.url_entry.insert(0, "Paste your video URL here...")
    
    def browse_folder(self):
        """Open folder selection dialog"""
        folder = filedialog.askdirectory(
            title="Select Download Folder",
            initialdir=self.save_path_var.get()
        )
        if folder:
            self.save_path_var.set(folder)
    
    def log_message(self, message, level="INFO"):
        """Add message to log with timestamp and level"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Format message with level
        if level == "ERROR":
            formatted_message = f"[{timestamp}] ❌ {message}"
        elif level == "SUCCESS":
            formatted_message = f"[{timestamp}] ✅ {message}"
        elif level == "WARNING":
            formatted_message = f"[{timestamp}] ⚠️ {message}"
        else:
            formatted_message = f"[{timestamp}] ℹ️ {message}"
        
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, formatted_message + '\n')
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
    
    def clear_log(self):
        """Clear the log"""
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')
        self.log_message("Log cleared")
    
    def save_log(self):
        """Save log to file"""
        filename = filedialog.asksaveasfilename(
            title="Save Log File",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.log_text.get(1.0, tk.END))
                self.log_message(f"Log saved to: {filename}", "SUCCESS")
                messagebox.showinfo("Success", "Log saved successfully!")
            except Exception as e:
                self.log_message(f"Failed to save log: {str(e)}", "ERROR")
                messagebox.showerror("Error", f"Failed to save log: {str(e)}")
    
    def clear_all(self):
        """Clear all fields and reset state"""
        if self.download_in_progress:
            messagebox.showwarning("Warning", "Cannot clear while download is in progress")
            return
        
        # Reset all variables
        self.url_var.set("")
        self.progress_var.set(0)
        self.status_var.set("Ready for download")
        self.speed_var.set("")
        self.eta_var.set("")
        self.file_size_var.set("")
        self.video_info = {}
        self.download_completed = False
        
        # Clear info display
        self.info_text.config(state='normal')
        self.info_text.delete(1.0, tk.END)
        self.info_text.config(state='disabled')
        
        # Add placeholder back
        self.url_entry.insert(0, "Paste your video URL here...")
        
        self.log_message("All fields cleared", "INFO")
    
    def get_video_info(self):
        """Get video information"""
        url = self.url_var.get().strip()
        if not url or url == "Paste your video URL here...":
            messagebox.showerror("Error", "Please enter a valid video URL")
            return
        
        # Reset download completed flag when getting new video info
        self.download_completed = False
        
        self.status_var.set("🔍 Fetching video information...")
        self.log_message(f"Getting info for: {url}")
        
        # Disable button during info retrieval
        self.info_btn.config(state='disabled')
        
        # Run in separate thread
        threading.Thread(target=self._get_info_thread, args=(url,), daemon=True).start()
    
    def _get_info_thread(self, url):
        """Thread function to get video info"""
        try:
            # Fast info retrieval with timeout
            cmd = ['yt-dlp', '--dump-json', '--no-download', '--socket-timeout', '15', url]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                info = json.loads(result.stdout)
                self.video_info = info
                
                # Extract info
                title = info.get('title', 'Unknown')
                duration = info.get('duration', 0)
                uploader = info.get('uploader', 'Unknown')
                view_count = info.get('view_count', 0)
                upload_date = info.get('upload_date', '')
                
                # Format duration
                duration_str = self._format_duration(duration)
                
                # Format view count
                view_str = self._format_view_count(view_count)
                
                # Format upload date
                upload_str = self._format_upload_date(upload_date)
                
                # Build info text
                info_text = f"🎬 {title}\n"
                info_text += f"👤 {uploader}\n"
                info_text += f"⏱️ {duration_str} • 👁️ {view_str}\n"
                info_text += f"📅 {upload_str}"
                
                self.root.after(0, self._update_info_display, info_text)
                self.root.after(0, self.status_var.set, "✅ Video info retrieved - Ready to download")
                self.root.after(0, self.log_message, "Video info retrieved successfully", "SUCCESS")
            else:
                error_msg = result.stderr or "Failed to get video info"
                self.root.after(0, self._update_info_display, f"❌ Error: {error_msg}")
                self.root.after(0, self.status_var.set, "❌ Error retrieving video info")
                self.root.after(0, self.log_message, f"Error: {error_msg}", "ERROR")
                
        except subprocess.TimeoutExpired:
            self.root.after(0, self._update_info_display, "❌ Error: Request timed out")
            self.root.after(0, self.status_var.set, "⏱️ Request timed out")
            self.root.after(0, self.log_message, "Error: Request timed out", "ERROR")
        except Exception as e:
            self.root.after(0, self._update_info_display, f"❌ Error: {str(e)}")
            self.root.after(0, self.status_var.set, "❌ Error")
            self.root.after(0, self.log_message, f"Error: {str(e)}", "ERROR")
        finally:
            self.root.after(0, self.info_btn.config, {'state': 'normal'})
    
    def _format_duration(self, duration):
        """Format video duration"""
        if not duration:
            return "Unknown"
        
        hours = int(duration // 3600)
        minutes = int((duration % 3600) // 60)
        seconds = int(duration % 60)
        
        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes}:{seconds:02d}"
    
    def _format_view_count(self, view_count):
        """Format view count"""
        if not view_count:
            return "Unknown views"
        
        if view_count >= 1000000:
            return f"{view_count/1000000:.1f}M views"
        elif view_count >= 1000:
            return f"{view_count/1000:.1f}K views"
        else:
            return f"{view_count} views"
    
    def _format_upload_date(self, upload_date):
        """Format upload date"""
        if not upload_date:
            return "Unknown date"
        
        try:
            # Parse YYYYMMDD format
            year = upload_date[:4]
            month = upload_date[4:6]
            day = upload_date[6:8]
            return f"{day}/{month}/{year}"
        except:
            return upload_date
    
    def _update_info_display(self, text):
        """Update the info display"""
        self.info_text.config(state='normal')
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, text)
        self.info_text.config(state='disabled')
    
    def start_download(self):
        """Start the download process"""
        # Check if download was already completed
        if self.download_completed:
            if messagebox.askyesno("Download Complete", 
                                  "This video has already been downloaded. Do you want to download it again?"):
                self.download_completed = False
            else:
                return
        
        if self.download_in_progress:
            messagebox.showwarning("Warning", "Download already in progress")
            return
            
        url = self.url_var.get().strip()
        save_path = self.save_path_var.get().strip()
        
        if not url or url == "Paste your video URL here...":
            messagebox.showerror("Error", "Please enter a valid video URL")
            return
        
        if not save_path:
            messagebox.showerror("Error", "Please select a save location")
            return
        
        if not os.path.exists(save_path):
            try:
                os.makedirs(save_path)
            except Exception as e:
                messagebox.showerror("Error", f"Cannot create save directory: {str(e)}")
                return
        
        # Set download state
        self.download_in_progress = True
        self.download_paused = False
        self.download_btn.config(state='disabled', text="🚀 Downloading...")
        self.pause_btn.config(state='normal')
        self.cancel_btn.config(state='normal')
        self.progress_var.set(0)
        self.status_var.set("🚀 Starting download...")
        self.speed_var.set("")
        self.eta_var.set("")
        self.file_size_var.set("")
        
        quality = self.quality_var.get()
        self.log_message(f"Starting {quality} download: {url}")
        
        # Start download in separate thread
        self.download_thread = threading.Thread(target=self._download_thread, 
                                              args=(url, save_path, quality), daemon=True)
        self.download_thread.start()
    
    def pause_download(self):
        """Pause/Resume download"""
        if not self.download_in_progress:
            return
            
        if self.download_paused:
            # Resume download
            self.download_paused = False
            self.pause_btn.config(text="⏸️ Pause")
            self.status_var.set
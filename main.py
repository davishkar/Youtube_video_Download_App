import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import sys
import subprocess
import json
import re
from pathlib import Path

class HDVideoDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("HD Video Downloader")
        self.root.geometry("700x600")
        self.root.resizable(True, True)
        
        # Set modern theme
        self.setup_theme()
        
        # Variables
        self.url_var = tk.StringVar()
        self.save_path_var = tk.StringVar(value=str(Path.home() / "Downloads"))
        self.quality_var = tk.StringVar(value="1080p")
        self.progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Ready to download")
        self.download_in_progress = False
        
        # Check if yt-dlp is available
        self.check_dependencies()
        
        # Create GUI
        self.create_widgets()
        
    def setup_theme(self):
        """Setup modern theme"""
        style = ttk.Style()
        # Configure colors for better appearance
        self.root.configure(bg='#f0f0f0')
        
    def check_dependencies(self):
        """Check if yt-dlp is installed"""
        try:
            result = subprocess.run(['yt-dlp', '--version'], 
                                  capture_output=True, text=True)
            if result.returncode != 0:
                raise FileNotFoundError
        except FileNotFoundError:
            messagebox.showerror(
                "Dependency Missing",
                "yt-dlp is not installed. Please install it using:\n"
                "pip install yt-dlp\n\n"
                "The application will continue but downloads will fail."
            )
    
    def create_widgets(self):
        # Main frame with padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="HD Video Downloader", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # URL input section
        url_frame = ttk.LabelFrame(main_frame, text="Video URL", padding="10")
        url_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        url_frame.columnconfigure(0, weight=1)
        
        self.url_entry = ttk.Entry(url_frame, textvariable=self.url_var, 
                                  font=('Arial', 10), width=60)
        self.url_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        self.info_btn = ttk.Button(url_frame, text="Get Info", 
                                  command=self.get_video_info, width=12)
        self.info_btn.grid(row=0, column=1)
        
        # Video info display
        info_frame = ttk.LabelFrame(main_frame, text="Video Information", padding="10")
        info_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        info_frame.columnconfigure(0, weight=1)
        
        self.info_text = tk.Text(info_frame, height=4, state='disabled', 
                                font=('Arial', 9), wrap=tk.WORD)
        self.info_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        info_scrollbar = ttk.Scrollbar(info_frame, orient="vertical", 
                                      command=self.info_text.yview)
        info_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.info_text.configure(yscrollcommand=info_scrollbar.set)
        
        # Settings frame
        settings_frame = ttk.LabelFrame(main_frame, text="Download Settings", padding="10")
        settings_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        settings_frame.columnconfigure(1, weight=1)
        
        # Quality selection (HD only)
        ttk.Label(settings_frame, text="HD Quality:", 
                 font=('Arial', 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        quality_combo = ttk.Combobox(settings_frame, textvariable=self.quality_var,
                                   values=["1080p (Full HD)", "720p (HD)", "Best HD Available"],
                                   state="readonly", width=25, font=('Arial', 10))
        quality_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        # Save location
        ttk.Label(settings_frame, text="Save to:", 
                 font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        
        path_frame = ttk.Frame(settings_frame)
        path_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        path_frame.columnconfigure(0, weight=1)
        
        self.path_entry = ttk.Entry(path_frame, textvariable=self.save_path_var, 
                                   font=('Arial', 10))
        self.path_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        ttk.Button(path_frame, text="Browse", 
                  command=self.browse_folder, width=10).grid(row=0, column=1)
        
        # Progress section
        progress_frame = ttk.LabelFrame(main_frame, text="Download Progress", padding="10")
        progress_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        progress_frame.columnconfigure(0, weight=1)
        
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var,
                                          maximum=100, length=400, mode='determinate')
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.status_label = ttk.Label(progress_frame, textvariable=self.status_var,
                                     font=('Arial', 10))
        self.status_label.grid(row=1, column=0, pady=(0, 10))
        
        # Download button
        self.download_btn = ttk.Button(progress_frame, text="Start HD Download",
                                     command=self.start_download,
                                     style='Accent.TButton')
        self.download_btn.grid(row=2, column=0, pady=10)
        
        # Download log
        log_frame = ttk.LabelFrame(main_frame, text="Download Log", padding="10")
        log_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 15))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
        self.log_text = tk.Text(log_frame, height=8, state='disabled',
                               font=('Consolas', 9), wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        log_scrollbar = ttk.Scrollbar(log_frame, orient="vertical", 
                                     command=self.log_text.yview)
        log_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        # Log buttons
        log_btn_frame = ttk.Frame(log_frame)
        log_btn_frame.grid(row=1, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(log_btn_frame, text="Clear Log",
                  command=self.clear_log, width=12).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(log_btn_frame, text="Save Log",
                  command=self.save_log, width=12).pack(side=tk.LEFT)
        
        # Bind Enter key to URL entry
        self.url_entry.bind('<Return>', lambda e: self.get_video_info())
    
    def browse_folder(self):
        """Open folder selection dialog"""
        folder = filedialog.askdirectory(initialdir=self.save_path_var.get())
        if folder:
            self.save_path_var.set(folder)
    
    def log_message(self, message):
        """Add message to log with timestamp"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}"
        
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, formatted_message + '\n')
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
    
    def clear_log(self):
        """Clear the log"""
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')
    
    def save_log(self):
        """Save log to file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write(self.log_text.get(1.0, tk.END))
                messagebox.showinfo("Success", "Log saved successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save log: {str(e)}")
    
    def get_video_info(self):
        """Get video information"""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showerror("Error", "Please enter a video URL")
            return
        
        self.status_var.set("Fetching video information...")
        self.log_message(f"Getting info for: {url}")
        
        # Disable buttons during info retrieval
        self.info_btn.config(state='disabled')
        
        # Run in separate thread
        threading.Thread(target=self._get_info_thread, args=(url,), daemon=True).start()
    
    def _get_info_thread(self, url):
        """Thread function to get video info"""
        try:
            cmd = ['yt-dlp', '--dump-json', '--no-download', url]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                info = json.loads(result.stdout)
                title = info.get('title', 'Unknown')
                duration = info.get('duration', 0)
                uploader = info.get('uploader', 'Unknown')
                view_count = info.get('view_count', 0)
                
                # Format duration
                if duration:
                    hours = int(duration // 3600)
                    minutes = int((duration % 3600) // 60)
                    seconds = int(duration % 60)
                    if hours > 0:
                        duration_str = f"{hours}:{minutes:02d}:{seconds:02d}"
                    else:
                        duration_str = f"{minutes}:{seconds:02d}"
                else:
                    duration_str = "Unknown"
                
                # Format view count
                if view_count:
                    if view_count >= 1000000:
                        view_str = f"{view_count/1000000:.1f}M views"
                    elif view_count >= 1000:
                        view_str = f"{view_count/1000:.1f}K views"
                    else:
                        view_str = f"{view_count} views"
                else:
                    view_str = "Unknown views"
                
                info_text = f"Title: {title}\n"
                info_text += f"Channel: {uploader}\n"
                info_text += f"Duration: {duration_str}\n"
                info_text += f"Views: {view_str}"
                
                self.root.after(0, self._update_info_display, info_text)
                self.root.after(0, self.status_var.set, "Video info retrieved - Ready to download")
                self.root.after(0, self.log_message, "Video info retrieved successfully")
            else:
                error_msg = result.stderr or "Failed to get video info"
                self.root.after(0, self._update_info_display, f"Error: {error_msg}")
                self.root.after(0, self.status_var.set, "Error retrieving video info")
                self.root.after(0, self.log_message, f"Error: {error_msg}")
                
        except subprocess.TimeoutExpired:
            self.root.after(0, self._update_info_display, "Error: Request timed out")
            self.root.after(0, self.status_var.set, "Request timed out")
            self.root.after(0, self.log_message, "Error: Request timed out")
        except Exception as e:
            self.root.after(0, self._update_info_display, f"Error: {str(e)}")
            self.root.after(0, self.status_var.set, "Error")
            self.root.after(0, self.log_message, f"Error: {str(e)}")
        finally:
            self.root.after(0, self.info_btn.config, {'state': 'normal'})
    
    def _update_info_display(self, text):
        """Update the info display"""
        self.info_text.config(state='normal')
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, text)
        self.info_text.config(state='disabled')
    
    def start_download(self):
        """Start the HD download process"""
        if self.download_in_progress:
            messagebox.showwarning("Warning", "Download already in progress")
            return
            
        url = self.url_var.get().strip()
        save_path = self.save_path_var.get().strip()
        
        if not url:
            messagebox.showerror("Error", "Please enter a video URL")
            return
        
        if not save_path:
            messagebox.showerror("Error", "Please select a save location")
            return
        
        if not os.path.exists(save_path):
            messagebox.showerror("Error", "Save location does not exist")
            return
        
        # Set download state
        self.download_in_progress = True
        self.download_btn.config(state='disabled', text="Downloading...")
        self.progress_var.set(0)
        self.status_var.set("Starting HD download...")
        
        quality = self.quality_var.get()
        self.log_message(f"Starting {quality} download: {url}")
        
        # Start download in separate thread
        threading.Thread(target=self._download_thread, args=(url, save_path, quality), daemon=True).start()
    
    def _download_thread(self, url, save_path, quality):
        """Thread function to download HD video"""
        try:
            # Build yt-dlp command for HD quality
            cmd = ['yt-dlp']
            
            # Configure HD quality format
            if quality.startswith("1080p"):
                # Prioritize 1080p mp4 format
                cmd.extend(['-f', 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best[height<=1080]'])
            elif quality.startswith("720p"):
                # Prioritize 720p mp4 format
                cmd.extend(['-f', 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best[height<=720]'])
            else:  # Best HD Available
                # Get best available HD quality
                cmd.extend(['-f', 'bestvideo[height>=720][ext=mp4]+bestaudio[ext=m4a]/best[height>=720][ext=mp4]/best[height>=720]'])
            
            # Output template with better filename handling
            cmd.extend(['-o', os.path.join(save_path, '%(title)s.%(ext)s')])
            
            # Add progress hook
            cmd.extend(['--newline'])
            
            cmd.append(url)
            
            self.root.after(0, self.log_message, f"Command: {' '.join(cmd)}")
            
            # Run download process
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, 
                                     stderr=subprocess.STDOUT, text=True,
                                     universal_newlines=True)
            
            # Monitor progress
            for line in process.stdout:
                if line.strip():
                    self.root.after(0, self.log_message, line.strip())
                    
                    # Extract progress percentage
                    if '[download]' in line and '%' in line:
                        match = re.search(r'(\d+(?:\.\d+)?)%', line)
                        if match:
                            try:
                                progress = float(match.group(1))
                                self.root.after(0, self.progress_var.set, progress)
                                self.root.after(0, self.status_var.set, 
                                              f"Downloading... {progress:.1f}%")
                            except ValueError:
                                pass
            
            # Wait for process completion
            return_code = process.wait()
            
            if return_code == 0:
                self.root.after(0, self.progress_var.set, 100)
                self.root.after(0, self.status_var.set, "HD Download completed successfully!")
                self.root.after(0, self.log_message, "HD Download completed successfully!")
                self.root.after(0, messagebox.showinfo, "Success", 
                              "HD Video downloaded successfully!")
            else:
                self.root.after(0, self.status_var.set, "Download failed")
                self.root.after(0, self.log_message, "Download failed!")
                self.root.after(0, messagebox.showerror, "Error", "Download failed!")
                
        except Exception as e:
            self.root.after(0, self.status_var.set, "Download error")
            self.root.after(0, self.log_message, f"Download error: {str(e)}")
            self.root.after(0, messagebox.showerror, "Error", f"Download error: {str(e)}")
        
        finally:
            # Reset download state
            self.download_in_progress = False
            self.root.after(0, self.download_btn.config, 
                          {'state': 'normal', 'text': 'Start HD Download'})

def main():
    root = tk.Tk()
    app = HDVideoDownloader(root)
    root.mainloop()

if __name__ == "__main__":
    main()
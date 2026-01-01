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

class FastHDVideoDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("Fast HD Video Downloader")
        self.root.geometry("750x650")
        self.root.resizable(True, True)
        
        # Set modern theme
        self.setup_theme()
        
        # Variables
        self.url_var = tk.StringVar()
        self.save_path_var = tk.StringVar(value=str(Path.home() / "Downloads"))
        self.quality_var = tk.StringVar(value="1080p")
        self.progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Ready for fast download")
        self.speed_var = tk.StringVar(value="")
        self.eta_var = tk.StringVar(value="")
        
        # Download control variables
        self.download_in_progress = False
        self.download_paused = False
        self.download_process = None
        self.download_thread = None
        
        # Check if yt-dlp is available
        self.check_dependencies()
        
        # Create GUI
        self.create_widgets()
        
    def setup_theme(self):
        """Setup modern theme"""
        style = ttk.Style()
        self.root.configure(bg='#f0f0f0')
        
        # Configure custom styles
        style.configure('Success.TButton', foreground='green')
        style.configure('Danger.TButton', foreground='red')
        style.configure('Warning.TButton', foreground='orange')
        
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
                "For fastest downloads, also install:\n"
                "pip install aria2p\n"
                "The application will continue but downloads may be slower."
            )
    
    def create_widgets(self):
        # Main frame with padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title with speed indicator
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        ttk.Label(title_frame, text="⚡ Fast HD Video Downloader", 
                 font=('Arial', 16, 'bold')).pack()
        ttk.Label(title_frame, text="Optimized for Maximum Speed", 
                 font=('Arial', 10, 'italic')).pack()
        
        # URL input section
        url_frame = ttk.LabelFrame(main_frame, text="Video URL", padding="10")
        url_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        url_frame.columnconfigure(0, weight=1)
        
        self.url_entry = ttk.Entry(url_frame, textvariable=self.url_var, 
                                  font=('Arial', 10), width=60)
        self.url_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        self.info_btn = ttk.Button(url_frame, text="🔍 Get Info", 
                                  command=self.get_video_info, width=15)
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
        settings_frame = ttk.LabelFrame(main_frame, text="Fast Download Settings", padding="10")
        settings_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        settings_frame.columnconfigure(1, weight=1)
        
        # Quality selection
        ttk.Label(settings_frame, text="HD Quality:", 
                 font=('Arial', 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        quality_combo = ttk.Combobox(settings_frame, textvariable=self.quality_var,
                                   values=["1080p (Full HD)", "720p (HD)", "Best HD Available"],
                                   state="readonly", width=25, font=('Arial', 10))
        quality_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        # Speed optimization info
        speed_info_label = ttk.Label(settings_frame, 
                                   text="⚡ Optimized for parallel downloads & maximum speed",
                                   font=('Arial', 9, 'italic'))
        speed_info_label.grid(row=0, column=2, sticky=tk.W, pady=5, padx=(20, 0))
        
        # Save location
        ttk.Label(settings_frame, text="Save to:", 
                 font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        
        path_frame = ttk.Frame(settings_frame)
        path_frame.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        path_frame.columnconfigure(0, weight=1)
        
        self.path_entry = ttk.Entry(path_frame, textvariable=self.save_path_var, 
                                   font=('Arial', 10))
        self.path_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        ttk.Button(path_frame, text="📁 Browse", 
                  command=self.browse_folder, width=12).grid(row=0, column=1)
        
        # Progress section with speed info
        progress_frame = ttk.LabelFrame(main_frame, text="Download Progress & Speed", padding="10")
        progress_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        progress_frame.columnconfigure(0, weight=1)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var,
                                          maximum=100, length=500, mode='determinate')
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Status and speed info
        status_frame = ttk.Frame(progress_frame)
        status_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        status_frame.columnconfigure(0, weight=1)
        
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var,
                                     font=('Arial', 10))
        self.status_label.grid(row=0, column=0, sticky=tk.W)
        
        self.speed_label = ttk.Label(status_frame, textvariable=self.speed_var,
                                    font=('Arial', 10, 'bold'), foreground='blue')
        self.speed_label.grid(row=0, column=1, sticky=tk.E)
        
        self.eta_label = ttk.Label(status_frame, textvariable=self.eta_var,
                                  font=('Arial', 10), foreground='green')
        self.eta_label.grid(row=1, column=0, columnspan=2, sticky=tk.W)
        
        # Control buttons
        button_frame = ttk.Frame(progress_frame)
        button_frame.grid(row=2, column=0, pady=15)
        
        self.download_btn = ttk.Button(button_frame, text="🚀 Start Fast Download",
                                     command=self.start_download, width=20)
        self.download_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.pause_btn = ttk.Button(button_frame, text="⏸️ Pause",
                                   command=self.pause_download, width=12,
                                   style='Warning.TButton', state='disabled')
        self.pause_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.cancel_btn = ttk.Button(button_frame, text="❌ Cancel",
                                    command=self.cancel_download, width=12,
                                    style='Danger.TButton', state='disabled')
        self.cancel_btn.pack(side=tk.LEFT)
        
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
        
        ttk.Button(log_btn_frame, text="🗑️ Clear Log",
                  command=self.clear_log, width=15).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(log_btn_frame, text="💾 Save Log",
                  command=self.save_log, width=15).pack(side=tk.LEFT)
        
        # Bind Enter key to URL entry
        self.url_entry.bind('<Return>', lambda e: self.get_video_info())
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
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
        
        self.status_var.set("⚡ Fetching video information...")
        self.log_message(f"Getting info for: {url}")
        
        # Disable buttons during info retrieval
        self.info_btn.config(state='disabled')
        
        # Run in separate thread
        threading.Thread(target=self._get_info_thread, args=(url,), daemon=True).start()
    
    def _get_info_thread(self, url):
        """Thread function to get video info"""
        try:
            # Fast info retrieval with timeout
            cmd = ['yt-dlp', '--dump-json', '--no-download', '--socket-timeout', '10', url]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
            
            if result.returncode == 0:
                info = json.loads(result.stdout)
                title = info.get('title', 'Unknown')
                duration = info.get('duration', 0)
                uploader = info.get('uploader', 'Unknown')
                view_count = info.get('view_count', 0)
                filesize = info.get('filesize', 0) or info.get('filesize_approx', 0)
                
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
                
                # Format file size
                if filesize:
                    if filesize >= 1024*1024*1024:
                        size_str = f"{filesize/(1024*1024*1024):.1f} GB"
                    elif filesize >= 1024*1024:
                        size_str = f"{filesize/(1024*1024):.1f} MB"
                    else:
                        size_str = f"{filesize/1024:.1f} KB"
                else:
                    size_str = "Unknown"
                
                info_text = f"Title: {title}\n"
                info_text += f"Channel: {uploader}\n"
                info_text += f"Duration: {duration_str} | Views: {view_str}\n"
                info_text += f"Estimated Size: {size_str}"
                
                self.root.after(0, self._update_info_display, info_text)
                self.root.after(0, self.status_var.set, "✅ Video info retrieved - Ready for fast download")
                self.root.after(0, self.log_message, "Video info retrieved successfully")
            else:
                error_msg = result.stderr or "Failed to get video info"
                self.root.after(0, self._update_info_display, f"❌ Error: {error_msg}")
                self.root.after(0, self.status_var.set, "❌ Error retrieving video info")
                self.root.after(0, self.log_message, f"Error: {error_msg}")
                
        except subprocess.TimeoutExpired:
            self.root.after(0, self._update_info_display, "❌ Error: Request timed out")
            self.root.after(0, self.status_var.set, "⏱️ Request timed out")
            self.root.after(0, self.log_message, "Error: Request timed out")
        except Exception as e:
            self.root.after(0, self._update_info_display, f"❌ Error: {str(e)}")
            self.root.after(0, self.status_var.set, "❌ Error")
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
        """Start the fast HD download process"""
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
        self.download_paused = False
        self.download_btn.config(state='disabled', text="🚀 Downloading...")
        self.pause_btn.config(state='normal')
        self.cancel_btn.config(state='normal')
        self.progress_var.set(0)
        self.status_var.set("🚀 Starting fast HD download...")
        self.speed_var.set("")
        self.eta_var.set("")
        
        quality = self.quality_var.get()
        self.log_message(f"Starting fast {quality} download: {url}")
        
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
            self.status_var.set("🚀 Resuming download...")
            self.log_message("Download resumed")
            if self.download_process:
                try:
                    os.kill(self.download_process.pid, signal.SIGCONT)
                except:
                    pass
        else:
            # Pause download
            self.download_paused = True
            self.pause_btn.config(text="▶️ Resume")
            self.status_var.set("⏸️ Download paused")
            self.log_message("Download paused")
            if self.download_process:
                try:
                    os.kill(self.download_process.pid, signal.SIGSTOP)
                except:
                    pass
    
    def cancel_download(self):
        """Cancel the download"""
        if not self.download_in_progress:
            return
            
        if messagebox.askyesno("Cancel Download", "Are you sure you want to cancel the download?"):
            self.log_message("Download cancelled by user")
            self._stop_download()
    
    def _stop_download(self):
        """Stop the download process"""
        if self.download_process:
            try:
                if os.name == 'nt':  # Windows
                    self.download_process.terminate()
                else:  # Unix-like
                    os.killpg(os.getpgid(self.download_process.pid), signal.SIGTERM)
                self.download_process = None
            except:
                pass
        
        self.download_in_progress = False
        self.download_paused = False
        self.download_btn.config(state='normal', text="🚀 Start Fast Download")
        self.pause_btn.config(state='disabled', text="⏸️ Pause")
        self.cancel_btn.config(state='disabled')
        self.status_var.set("❌ Download cancelled")
        self.speed_var.set("")
        self.eta_var.set("")
    
    def _download_thread(self, url, save_path, quality):
        """Thread function to download HD video with maximum speed"""
        try:
            # Build optimized yt-dlp command for maximum speed
            cmd = ['yt-dlp']
            
            # Speed optimization flags
            cmd.extend([
                '--concurrent-fragments', '8',  # Parallel fragment downloads
                '--fragment-retries', '3',      # Retry failed fragments
                '--socket-timeout', '10',       # Socket timeout
                '--retries', '3',               # General retries
                '--no-mtime',                   # Skip modification time
                '--no-part',                    # Don't use .part files
                '--buffer-size', '16384',       # Buffer size
            ])
            
            # Try to use aria2c for even faster downloads if available
            try:
                subprocess.run(['aria2c', '--version'], capture_output=True, check=True)
                cmd.extend(['--external-downloader', 'aria2c',
                           '--external-downloader-args', 'aria2c:-x 16 -s 16 -k 1M'])
                self.root.after(0, self.log_message, "Using aria2c for maximum speed")
            except:
                self.root.after(0, self.log_message, "Using built-in downloader")
            
            # Configure HD quality format with speed priority
            if quality.startswith("1080p"):
                cmd.extend(['-f', 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best[height<=1080]'])
            elif quality.startswith("720p"):
                cmd.extend(['-f', 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best[height<=720]'])
            else:  # Best HD Available
                cmd.extend(['-f', 'bestvideo[height>=720][ext=mp4]+bestaudio[ext=m4a]/best[height>=720][ext=mp4]/best[height>=720]'])
            
            # Output template
            cmd.extend(['-o', os.path.join(save_path, '%(title)s.%(ext)s')])
            
            # Progress and newline for parsing
            cmd.extend(['--newline', '--progress'])
            
            cmd.append(url)
            
            self.root.after(0, self.log_message, f"Fast download command: {' '.join(cmd[:5])}...")
            
            # Start process with process group for better control
            if os.name == 'nt':  # Windows
                self.download_process = subprocess.Popen(cmd, stdout=subprocess.PIPE, 
                                                       stderr=subprocess.STDOUT, text=True,
                                                       universal_newlines=True)
            else:  # Unix-like
                self.download_process = subprocess.Popen(cmd, stdout=subprocess.PIPE, 
                                                       stderr=subprocess.STDOUT, text=True,
                                                       universal_newlines=True,
                                                       preexec_fn=os.setsid)
            
            # Monitor progress with speed tracking
            for line in self.download_process.stdout:
                if not self.download_in_progress:
                    break
                    
                if line.strip():
                    self.root.after(0, self.log_message, line.strip())
                    
                    # Extract progress, speed, and ETA
                    if '[download]' in line:
                        # Progress percentage
                        progress_match = re.search(r'(\d+(?:\.\d+)?)%', line)
                        if progress_match:
                            try:
                                progress = float(progress_match.group(1))
                                self.root.after(0, self.progress_var.set, progress)
                                self.root.after(0, self.status_var.set, 
                                              f"⚡ Fast downloading... {progress:.1f}%")
                            except ValueError:
                                pass
                        
                        # Download speed
                        speed_match = re.search(r'(\d+(?:\.\d+)?(?:K|M|G)?iB/s)', line)
                        if speed_match:
                            speed = speed_match.group(1)
                            self.root.after(0, self.speed_var.set, f"🚀 Speed: {speed}")
                        
                        # ETA
                        eta_match = re.search(r'ETA\s+(\d+:\d+(?::\d+)?)', line)
                        if eta_match:
                            eta = eta_match.group(1)
                            self.root.after(0, self.eta_var.set, f"⏱️ ETA: {eta}")
            
            # Wait for process completion
            return_code = self.download_process.wait()
            
            if return_code == 0 and self.download_in_progress:
                self.root.after(0, self.progress_var.set, 100)
                self.root.after(0, self.status_var.set, "✅ Fast HD download completed!")
                self.root.after(0, self.speed_var.set, "🎉 Complete!")
                self.root.after(0, self.eta_var.set, "")
                self.root.after(0, self.log_message, "Fast HD download completed successfully!")
                self.root.after(0, messagebox.showinfo, "Success", 
                              "HD Video downloaded successfully at maximum speed!")
            elif self.download_in_progress:
                self.root.after(0, self.status_var.set, "❌ Download failed")
                self.root.after(0, self.log_message, "Download failed!")
                self.root.after(0, messagebox.showerror, "Error", "Download failed!")
                
        except Exception as e:
            if self.download_in_progress:
                self.root.after(0, self.status_var.set, "❌ Download error")
                self.root.after(0, self.log_message, f"Download error: {str(e)}")
                self.root.after(0, messagebox.showerror, "Error", f"Download error: {str(e)}")
        
        finally:
            # Reset download state
            self.download_in_progress = False
            self.download_paused = False
            self.download_process = None
            self.root.after(0, self.download_btn.config, 
                          {'state': 'normal', 'text': '🚀 Start Fast Download'})
            self.root.after(0, self.pause_btn.config, 
                          {'state': 'disabled', 'text': '⏸️ Pause'})
            self.root.after(0, self.cancel_btn.config, {'state': 'disabled'})
    
    def on_closing(self):
        """Handle window closing"""
        if self.download_in_progress:
            if messagebox.askyesno("Quit", "Download in progress. Are you sure you want to quit?"):
                self._stop_download()
                self.root.destroy()
        else:
            self.root.destroy()

def main():
    root = tk.Tk()
    app = FastHDVideoDownloader(root)
    root.mainloop()

if __name__ == "__main__":
    main()
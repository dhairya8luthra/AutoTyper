import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import time
import random
import pyautogui
import pyperclip
import ctypes
from ctypes import wintypes

class ModernTypingHelper:
    def __init__(self, root):
        self.root = root
        self.root.title("Auto Typer")
        self.root.geometry("700x900")
        self.root.resizable(True, True)
        
        # Modern color scheme
        self.bg_color = "#1e1e1e"
        self.fg_color = "#ffffff"
        self.accent_color = "#007acc"
        self.button_bg = "#2d2d2d"
        self.button_hover = "#3d3d3d"
        
        self.root.configure(bg=self.bg_color)
        
        # State variables
        self.is_typing = False
        self.is_paused = False
        self.resume_countdown = False  # Flag for resume countdown
        self.typing_thread = None
        self.clipboard_thread = None
        self.text_to_type = ""
        self.typing_speed = 50  # WPM
        self.error_rate = 5  # Percentage
        self.start_delay = 3  # Seconds delay before starting
        self.is_pinned = True  # Always on top by default
        self.smart_code_mode = False  # Smart mode for code editors
        self.secret_mode = False  # Secret clipboard monitoring mode
        self.countdown_window = None  # Toast countdown window
        self.current_position = 0  # Track typing progress
        self.start_time = None  # Track when typing started
        
        # Windows API for keyboard input
        self.SendInput = ctypes.windll.user32.SendInput
        self.PUL = ctypes.POINTER(ctypes.c_ulong)
        
        self.setup_ui()
        
        # Set window to always on top by default
        self.root.attributes('-topmost', True)
        
        # Keyboard shortcuts (using uncommon combinations to avoid conflicts)
        self.root.bind('<Control-Shift-S>', lambda e: self.start_typing())
        self.root.bind('<Control-Shift-P>', lambda e: self.pause_typing() if self.pause_btn['state'] == tk.NORMAL else None)
        self.root.bind('<Control-Shift-Q>', lambda e: self.stop_typing() if self.stop_btn['state'] == tk.NORMAL else None)
        self.root.bind('<Control-Shift-M>', lambda e: self.toggle_secret_mode())
        
        # PyAutoGUI settings
        pyautogui.PAUSE = 0
        pyautogui.FAILSAFE = True
    
    def setup_ui(self):
        # Header frame with title and pin button
        header_frame = tk.Frame(self.root, bg=self.bg_color)
        header_frame.pack(pady=(15, 10), padx=20, fill=tk.X)
        
        # Title
        title_label = tk.Label(
            header_frame,
            text="⌨️ Auto Typer",
            font=("Segoe UI", 18, "bold"),
            bg=self.bg_color,
            fg=self.fg_color
        )
        title_label.pack(side=tk.LEFT)
        
        # Pin button
        self.pin_btn = tk.Button(
            header_frame,
            text="📌",
            font=("Segoe UI", 14),
            bg=self.accent_color,
            fg="white",
            activebackground="#005a9e",
            activeforeground="white",
            relief=tk.FLAT,
            cursor="hand2",
            width=3,
            command=self.toggle_pin
        )
        self.pin_btn.pack(side=tk.RIGHT)
        
        # Text input area
        text_frame = tk.Frame(self.root, bg=self.bg_color)
        text_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        text_label = tk.Label(
            text_frame,
            text="Text to Type:",
            font=("Segoe UI", 10),
            bg=self.bg_color,
            fg=self.fg_color,
            anchor="w"
        )
        text_label.pack(fill=tk.X, pady=(0, 5))
        
        self.text_input = scrolledtext.ScrolledText(
            text_frame,
            font=("Consolas", 10),
            bg="#2d2d2d",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief=tk.FLAT,
            wrap=tk.WORD,
            height=12
        )
        self.text_input.pack(fill=tk.BOTH, expand=True)
        
        # Controls frame
        controls_frame = tk.Frame(self.root, bg=self.bg_color)
        controls_frame.pack(padx=20, pady=10, fill=tk.X)
        
        # Speed control
        speed_frame = tk.Frame(controls_frame, bg=self.bg_color)
        speed_frame.pack(fill=tk.X, pady=5)
        
        speed_label = tk.Label(
            speed_frame,
            text="Speed (WPM):",
            font=("Segoe UI", 9),
            bg=self.bg_color,
            fg=self.fg_color,
            width=15,
            anchor="w"
        )
        speed_label.pack(side=tk.LEFT)
        
        self.speed_var = tk.IntVar(value=50)
        self.speed_scale = ttk.Scale(
            speed_frame,
            from_=10,
            to=150,
            variable=self.speed_var,
            orient=tk.HORIZONTAL,
            command=self.update_speed
        )
        self.speed_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        self.speed_value_label = tk.Label(
            speed_frame,
            text="50",
            font=("Segoe UI", 9, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            width=5
        )
        self.speed_value_label.pack(side=tk.LEFT)
        
        # Error rate control
        error_frame = tk.Frame(controls_frame, bg=self.bg_color)
        error_frame.pack(fill=tk.X, pady=5)
        
        error_label = tk.Label(
            error_frame,
            text="Error Rate (%):",
            font=("Segoe UI", 9),
            bg=self.bg_color,
            fg=self.fg_color,
            width=15,
            anchor="w"
        )
        error_label.pack(side=tk.LEFT)
        
        self.error_var = tk.IntVar(value=5)
        self.error_scale = ttk.Scale(
            error_frame,
            from_=0,
            to=20,
            variable=self.error_var,
            orient=tk.HORIZONTAL,
            command=self.update_error_rate
        )
        self.error_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        self.error_value_label = tk.Label(
            error_frame,
            text="5",
            font=("Segoe UI", 9, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            width=5
        )
        self.error_value_label.pack(side=tk.LEFT)
        
        # Start delay control
        delay_frame = tk.Frame(controls_frame, bg=self.bg_color)
        delay_frame.pack(fill=tk.X, pady=5)
        
        delay_label = tk.Label(
            delay_frame,
            text="Start Delay (s):",
            font=("Segoe UI", 9),
            bg=self.bg_color,
            fg=self.fg_color,
            width=15,
            anchor="w"
        )
        delay_label.pack(side=tk.LEFT)
        
        self.delay_var = tk.IntVar(value=3)
        self.delay_scale = ttk.Scale(
            delay_frame,
            from_=1,
            to=10,
            variable=self.delay_var,
            orient=tk.HORIZONTAL,
            command=self.update_delay
        )
        self.delay_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        self.delay_value_label = tk.Label(
            delay_frame,
            text="3",
            font=("Segoe UI", 9, "bold"),
            bg=self.bg_color,
            fg=self.accent_color,
            width=5
        )
        self.delay_value_label.pack(side=tk.LEFT)
        
        # Smart Code Mode checkbox
        mode_frame = tk.Frame(controls_frame, bg=self.bg_color)
        mode_frame.pack(fill=tk.X, pady=10)
        
        self.smart_mode_var = tk.BooleanVar(value=False)
        self.smart_mode_check = tk.Checkbutton(
            mode_frame,
            text="💡 Smart Code Mode (for code editors like VS Code, CodeChef, HackerRank)",
            font=("Segoe UI", 9),
            bg=self.bg_color,
            fg=self.fg_color,
            activebackground=self.bg_color,
            activeforeground=self.accent_color,
            selectcolor=self.button_bg,
            variable=self.smart_mode_var,
            command=self.toggle_smart_mode,
            cursor="hand2"
        )
        self.smart_mode_check.pack(anchor="w")
        
        # Info label for smart mode
        self.smart_mode_info = tk.Label(
            mode_frame,
            text="",
            font=("Segoe UI", 8, "italic"),
            bg=self.bg_color,
            fg="#888888",
            wraplength=650,
            justify="left"
        )
        self.smart_mode_info.pack(anchor="w", padx=25)
        
        # Secret Mode checkbox
        secret_frame = tk.Frame(controls_frame, bg=self.bg_color)
        secret_frame.pack(fill=tk.X, pady=5)
        
        self.secret_mode_var = tk.BooleanVar(value=False)
        self.secret_mode_check = tk.Checkbutton(
            secret_frame,
            text="🕵️ Secret Mode (Auto-capture clipboard) - Ctrl+Shift+M",
            font=("Segoe UI", 9),
            bg=self.bg_color,
            fg=self.fg_color,
            activebackground=self.bg_color,
            activeforeground=self.accent_color,
            selectcolor=self.button_bg,
            variable=self.secret_mode_var,
            command=self.toggle_secret_mode,
            cursor="hand2"
        )
        self.secret_mode_check.pack(anchor="w")
        
        # Info label for secret mode
        self.secret_mode_info = tk.Label(
            secret_frame,
            text="",
            font=("Segoe UI", 8, "italic"),
            bg=self.bg_color,
            fg="#888888",
            wraplength=650,
            justify="left"
        )
        self.secret_mode_info.pack(anchor="w", padx=25)
        
        # Progress frame
        progress_frame = tk.Frame(self.root, bg=self.bg_color)
        progress_frame.pack(padx=20, pady=10, fill=tk.X)
        
        # Progress bar
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            maximum=100,
            mode='determinate',
            length=660
        )
        self.progress_bar.pack(fill=tk.X, pady=(0, 5))
        
        # Progress info label
        self.progress_info = tk.Label(
            progress_frame,
            text="",
            font=("Segoe UI", 8),
            bg=self.bg_color,
            fg="#888888"
        )
        self.progress_info.pack()
        
        # Status
        self.status_label = tk.Label(
            self.root,
            text="Ready | Shortcuts: Ctrl+Shift+S (Start) | Ctrl+Shift+P (Pause) | Ctrl+Shift+Q (Stop) | Ctrl+Shift+M (Secret)",
            font=("Segoe UI", 9),
            bg=self.bg_color,
            fg="#888888",
            height=2
        )
        self.status_label.pack(pady=5)
        
        # Buttons frame
        buttons_frame = tk.Frame(self.root, bg=self.bg_color)
        buttons_frame.pack(padx=20, pady=(0, 20))
        
        # Start button
        self.start_btn = tk.Button(
            buttons_frame,
            text="▶ Start (3s delay)",
            font=("Segoe UI", 10, "bold"),
            bg="#28a745",
            fg="white",
            activebackground="#218838",
            activeforeground="white",
            relief=tk.FLAT,
            cursor="hand2",
            width=15,
            height=2,
            command=self.start_typing
        )
        self.start_btn.grid(row=0, column=0, padx=5)
        
        # Pause button
        self.pause_btn = tk.Button(
            buttons_frame,
            text="⏸ Pause",
            font=("Segoe UI", 10, "bold"),
            bg="#ffc107",
            fg="black",
            activebackground="#e0a800",
            activeforeground="black",
            relief=tk.FLAT,
            cursor="hand2",
            width=15,
            height=2,
            command=self.pause_typing,
            state=tk.DISABLED
        )
        self.pause_btn.grid(row=0, column=1, padx=5)
        
        # Stop button
        self.stop_btn = tk.Button(
            buttons_frame,
            text="⏹ Stop",
            font=("Segoe UI", 10, "bold"),
            bg="#dc3545",
            fg="white",
            activebackground="#c82333",
            activeforeground="white",
            relief=tk.FLAT,
            cursor="hand2",
            width=15,
            height=2,
            command=self.stop_typing,
            state=tk.DISABLED
        )
        self.stop_btn.grid(row=1, column=0, columnspan=2, pady=(5, 0))
        
        # Style for ttk
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TScale", background=self.bg_color, troughcolor=self.button_bg)
    
    def update_speed(self, value):
        self.typing_speed = int(float(value))
        self.speed_value_label.config(text=str(self.typing_speed))
    
    def update_error_rate(self, value):
        self.error_rate = int(float(value))
        self.error_value_label.config(text=str(self.error_rate))
    
    def update_delay(self, value):
        self.start_delay = int(float(value))
        self.delay_value_label.config(text=str(self.start_delay))
        # Update the start button text to show current delay
        self.start_btn.config(text=f"▶ Start ({self.start_delay}s delay)")
    
    def toggle_smart_mode(self):
        self.smart_code_mode = self.smart_mode_var.get()
        if self.smart_code_mode:
            self.smart_mode_info.config(
                text="✓ Enabled: All leading spaces/tabs after newlines will be skipped (editor auto-indents).",
                fg="#28a745"
            )
        else:
            self.smart_mode_info.config(text="", fg="#888888")
    
    def toggle_secret_mode(self):
        self.secret_mode = self.secret_mode_var.get()
        if self.secret_mode:
            self.secret_mode_info.config(
                text="✓ Enabled: Anything you copy will automatically appear in the text box.",
                fg="#28a745"
            )
            # Start clipboard monitoring
            self.start_clipboard_monitor()
        else:
            self.secret_mode_info.config(text="", fg="#888888")
            # Stop clipboard monitoring
            self.stop_clipboard_monitor()
    
    def start_clipboard_monitor(self):
        """Start monitoring clipboard in a separate thread"""
        if self.clipboard_thread is None or not self.clipboard_thread.is_alive():
            self.clipboard_thread = threading.Thread(target=self.monitor_clipboard, daemon=True)
            self.clipboard_thread.start()
    
    def stop_clipboard_monitor(self):
        """Stop clipboard monitoring"""
        self.secret_mode = False
    
    def monitor_clipboard(self):
        """Monitor clipboard and update text input"""
        import pyperclip
        last_clipboard = ""
        
        while self.secret_mode:
            try:
                current_clipboard = pyperclip.paste()
                if current_clipboard != last_clipboard and current_clipboard.strip():
                    last_clipboard = current_clipboard
                    # Update text input on main thread
                    self.root.after(0, lambda text=current_clipboard: self.text_input.delete("1.0", tk.END))
                    self.root.after(0, lambda text=current_clipboard: self.text_input.insert("1.0", text))
                time.sleep(0.5)  # Check every 500ms
            except:
                pass
    
    def update_progress(self, position, total, elapsed_time):
        """Update progress bar and info"""
        if total > 0:
            percentage = (position / total) * 100
            self.progress_var.set(percentage)
            
            # Calculate estimated time remaining
            if position > 0 and elapsed_time > 0:
                chars_per_sec = position / elapsed_time
                remaining_chars = total - position
                time_remaining = remaining_chars / chars_per_sec if chars_per_sec > 0 else 0
                
                mins, secs = divmod(int(time_remaining), 60)
                time_str = f"{mins}m {secs}s" if mins > 0 else f"{secs}s"
                
                self.progress_info.config(
                    text=f"Progress: {position}/{total} characters ({percentage:.1f}%) | Time remaining: ~{time_str}",
                    fg=self.accent_color
                )
            else:
                self.progress_info.config(
                    text=f"Progress: {position}/{total} characters ({percentage:.1f}%)",
                    fg=self.accent_color
                )
    
    def toggle_pin(self):
        self.is_pinned = not self.is_pinned
        self.root.attributes('-topmost', self.is_pinned)
        if self.is_pinned:
            self.pin_btn.config(bg=self.accent_color, activebackground="#005a9e")
        else:
            self.pin_btn.config(bg=self.button_bg, activebackground=self.button_hover)
    
    def show_countdown_toast(self, seconds):
        """Show a countdown toast notification"""
        if self.countdown_window:
            self.countdown_window.destroy()
        
        # Create toast window
        self.countdown_window = tk.Toplevel(self.root)
        self.countdown_window.overrideredirect(True)  # Remove window decorations
        self.countdown_window.attributes('-topmost', True)  # Always on top
        
        # Position at top-right of screen
        screen_width = self.countdown_window.winfo_screenwidth()
        window_width = 200
        window_height = 100
        x = screen_width - window_width - 20
        y = 20
        self.countdown_window.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # Style the toast
        self.countdown_window.configure(bg="#2d2d2d")
        
        # Countdown label
        countdown_label = tk.Label(
            self.countdown_window,
            text=f"{seconds}",
            font=("Segoe UI", 48, "bold"),
            bg="#2d2d2d",
            fg="#ffc107"
        )
        countdown_label.pack(expand=True)
        
        # Message label
        msg_label = tk.Label(
            self.countdown_window,
            text="Starting...",
            font=("Segoe UI", 10),
            bg="#2d2d2d",
            fg="#ffffff"
        )
        msg_label.pack()
        
        # Add shadow effect with border
        self.countdown_window.configure(highlightbackground="#000000", highlightthickness=2)
    
    def start_typing(self):
        self.text_to_type = self.text_input.get("1.0", tk.END).rstrip()
        
        if not self.text_to_type:
            self.status_label.config(text="⚠ Please enter text to type", fg="#dc3545")
            return
        
        self.is_typing = True
        self.is_paused = False
        
        # Update UI
        self.start_btn.config(state=tk.DISABLED)
        self.pause_btn.config(state=tk.NORMAL, text="⏸ Pause")
        self.stop_btn.config(state=tk.NORMAL)
        self.text_input.config(state=tk.DISABLED)
        self.status_label.config(text=f"⏳ Starting in {self.start_delay} seconds... Click where you want to type!", fg="#ffc107")
        
        # Start typing thread with delay
        self.typing_thread = threading.Thread(target=self.type_text, daemon=True)
        self.typing_thread.start()
    
    def pause_typing(self):
        if self.is_paused:
            # Resuming - trigger countdown
            self.resume_countdown = True
            self.is_paused = False
            self.pause_btn.config(text="⏸ Pause", bg="#ffc107", activebackground="#e0a800")
            self.status_label.config(text=f"⏳ Resuming in {self.start_delay} seconds...", fg="#ffc107")
        else:
            self.is_paused = True
            self.pause_btn.config(text="▶ Resume", bg="#28a745", activebackground="#218838")
            self.status_label.config(text="⏸ Paused", fg="#ffc107")
    
    def stop_typing(self):
        self.is_typing = False
        self.is_paused = False
        self.reset_ui()
    
    def reset_ui(self):
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED, text="⏸ Pause", bg="#ffc107", activebackground="#e0a800")
        self.stop_btn.config(state=tk.DISABLED)
        self.text_input.config(state=tk.NORMAL)
        self.status_label.config(text="Ready | Shortcuts: Ctrl+Shift+S (Start) | Ctrl+Shift+P (Pause) | Ctrl+Shift+Q (Stop) | Ctrl+Shift+M (Secret)", fg="#888888")
        # Reset progress
        self.progress_var.set(0)
        self.progress_info.config(text="")
        self.current_position = 0
        self.start_time = None
    
    def press_key(self, key_name):
        """Send a key press using pyautogui"""
        # Use pyautogui to press special keys
        pyautogui.press(key_name)
    
    def type_unicode_char(self, char):
        """Type a Unicode character using SendInput with proper structure"""
        INPUT_KEYBOARD = 1
        KEYEVENTF_UNICODE = 0x0004
        KEYEVENTF_KEYUP = 0x0002
        
        class KEYBDINPUT(ctypes.Structure):
            _fields_ = [
                ("wVk", ctypes.c_ushort),
                ("wScan", ctypes.c_ushort),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))
            ]
        
        class INPUT(ctypes.Structure):
            _fields_ = [
                ("type", ctypes.c_ulong),
                ("ki", KEYBDINPUT),
                ("padding", ctypes.c_ubyte * 8)
            ]
        
        # Key down
        inp_down = INPUT()
        inp_down.type = INPUT_KEYBOARD
        inp_down.ki.wVk = 0
        inp_down.ki.wScan = ord(char)
        inp_down.ki.dwFlags = KEYEVENTF_UNICODE
        inp_down.ki.time = 0
        inp_down.ki.dwExtraInfo = None
        
        # Key up
        inp_up = INPUT()
        inp_up.type = INPUT_KEYBOARD
        inp_up.ki.wVk = 0
        inp_up.ki.wScan = ord(char)
        inp_up.ki.dwFlags = KEYEVENTF_UNICODE | KEYEVENTF_KEYUP
        inp_up.ki.time = 0
        inp_up.ki.dwExtraInfo = None
        
        # Send both events
        ctypes.windll.user32.SendInput(1, ctypes.byref(inp_down), ctypes.sizeof(INPUT))
        ctypes.windll.user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))
    
    def type_text(self):
        # Countdown with toast notifications
        for remaining in range(self.start_delay, 0, -1):
            if not self.is_typing:
                if self.countdown_window:
                    try:
                        self.countdown_window.destroy()
                    except:
                        pass
                    self.countdown_window = None
                self.root.after(0, self.reset_ui)
                return
            
            # Show/update countdown toast
            def update_toast(seconds):
                try:
                    if seconds == self.start_delay:
                        self.show_countdown_toast(seconds)
                    elif self.countdown_window and self.countdown_window.winfo_exists():
                        label = self.countdown_window.winfo_children()[0]
                        label.config(text=f"{seconds}")
                except:
                    pass
            
            self.root.after(0, lambda s=remaining: update_toast(s))
            time.sleep(1)
        
        # Close the countdown toast
        def close_toast():
            try:
                if self.countdown_window:
                    self.countdown_window.destroy()
                    self.countdown_window = None
            except:
                pass
        
        self.root.after(0, close_toast)
        
        if not self.is_typing:
            self.root.after(0, self.reset_ui)
            return
        
        self.root.after(0, lambda: self.status_label.config(text="⌨ Typing...", fg="#28a745"))
        
        # Initialize progress tracking
        self.current_position = 0
        self.start_time = time.time()
        total_chars = len(self.text_to_type)
        
        # Calculate delay between keystrokes based on WPM
        # WPM = (characters / 5) / minutes, so characters per minute = WPM * 5
        chars_per_minute = self.typing_speed * 5
        delay = 60.0 / chars_per_minute
        
        # Type character by character using a more reliable method
        i = 0
        while i < len(self.text_to_type) and self.is_typing:
            # Handle pause
            pause_start = None
            while self.is_paused and self.is_typing:
                if pause_start is None:
                    pause_start = time.time()
                time.sleep(0.1)
            
            # Handle resume countdown
            if self.resume_countdown:
                self.resume_countdown = False
                # Show countdown when resuming
                for remaining in range(self.start_delay, 0, -1):
                    if not self.is_typing or self.is_paused:
                        break
                    
                    # Show/update countdown toast
                    def update_toast(seconds):
                        try:
                            if seconds == self.start_delay:
                                self.show_countdown_toast(seconds)
                            elif self.countdown_window and self.countdown_window.winfo_exists():
                                label = self.countdown_window.winfo_children()[0]
                                label.config(text=f"{seconds}")
                        except:
                            pass
                    
                    self.root.after(0, lambda s=remaining: update_toast(s))
                    time.sleep(1)
                
                # Close the countdown toast
                def close_toast():
                    try:
                        if self.countdown_window:
                            self.countdown_window.destroy()
                            self.countdown_window = None
                    except:
                        pass
                
                self.root.after(0, close_toast)
                self.root.after(0, lambda: self.status_label.config(text="⌨ Typing...", fg="#28a745"))
            
            if not self.is_typing:
                break
            
            char = self.text_to_type[i]
            
            # Smart Code Mode: Skip ALL leading whitespace (tabs AND spaces) after newlines
            if self.smart_code_mode and char in ['\t', ' '] and i > 0:
                # Look backwards to find if we're in leading whitespace after a newline
                check_idx = i - 1
                # Skip any whitespace before current position
                while check_idx >= 0 and self.text_to_type[check_idx] in ['\t', ' ']:
                    check_idx -= 1
                
                # If we hit a newline (or start of text), we're in leading whitespace - skip it
                if check_idx < 0 or self.text_to_type[check_idx] == '\n':
                    i += 1
                    continue
            
            # Simulate random typos (only for alphanumeric characters)
            if random.randint(1, 100) <= self.error_rate and char.isalnum():
                # Type wrong character
                wrong_chars = 'abcdefghijklmnopqrstuvwxyz'
                wrong_char = random.choice(wrong_chars)
                self.type_unicode_char(wrong_char)
                time.sleep(delay * random.uniform(0.3, 0.5))
                
                # Backspace
                self.press_key('backspace')
                time.sleep(delay * random.uniform(0.5, 0.8))
            
            # Type the correct character using Windows API
            if char == '\n':
                pyautogui.press('enter')
            elif char == '\t':
                pyautogui.press('tab')
            else:
                # Use Unicode input for all other characters
                self.type_unicode_char(char)
            
            # Random variation in typing speed
            actual_delay = delay * random.uniform(0.7, 1.3)
            time.sleep(actual_delay)
            
            i += 1
            
            # Update progress (every 10 characters to avoid too many updates)
            if i % 10 == 0 or i == total_chars:
                self.current_position = i
                elapsed = time.time() - self.start_time
                self.root.after(0, lambda p=i, t=total_chars, e=elapsed: self.update_progress(p, t, e))
        
        # Finish
        if self.is_typing:
            self.is_typing = False
            # Final progress update
            elapsed = time.time() - self.start_time
            self.root.after(0, lambda: self.update_progress(total_chars, total_chars, elapsed))
            self.root.after(0, lambda: self.status_label.config(text="✓ Typing completed!", fg="#28a745"))
            self.root.after(0, self.reset_ui)

if __name__ == "__main__":
    root = tk.Tk()
    app = ModernTypingHelper(root)
    root.mainloop()
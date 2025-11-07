#!/usr/bin/env python3
"""
Consented Keystroke Logger (Educational Demo)
- Only logs keys while this window is focused and when user checks the consent box.
- Includes buttons to Start/Stop, Clear display and View the saved log file.
- Logs are appended with ISO timestamps to LOG_FILENAME in the current working directory.
"""

import tkinter as tk
from tkinter import messagebox, scrolledtext
from datetime import datetime
import os
import subprocess
import shutil
import sys

LOG_FILENAME = "keystrokes_log.txt"

class ConsentKeyLogger:
    def __init__(self, root):
        self.root = root
        self.root.title("Consented Keystroke Logger (Educational Demo)")
        self.root.geometry("700x420")

        # Consent checkbox
        self.consent_var = tk.BooleanVar(value=False)
        consent_frame = tk.Frame(self.root)
        consent_frame.pack(fill="x", padx=8, pady=(8, 0))
        tk.Checkbutton(
            consent_frame,
            text="I understand and CONSENT to logging my keystrokes in this window (educational/demo only).",
            variable=self.consent_var,
            wraplength=600,
            anchor="w",
            justify="left"
        ).pack(side="left", anchor="w")

        # Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(fill="x", padx=8, pady=6)
        self.start_btn = tk.Button(btn_frame, text="Start logging", command=self.start_logging, width=12)
        self.start_btn.pack(side="left")
        self.stop_btn = tk.Button(btn_frame, text="Stop logging", command=self.stop_logging, state="disabled", width=12)
        self.stop_btn.pack(side="left", padx=(6, 0))
        tk.Button(btn_frame, text="Clear display", command=self.clear_display, width=12).pack(side="left", padx=(6, 0))
        tk.Button(btn_frame, text="View log file", command=self.view_log_file, width=12).pack(side="left", padx=(6,0))

        # Info label
        self.info_label = tk.Label(self.root, text="Logging is OFF. The app must have focus for keys to be recorded.")
        self.info_label.pack(fill="x", padx=8, pady=(0, 8))

        # Scrolled text to show logged keys
        self.text_area = scrolledtext.ScrolledText(self.root, wrap="word", height=18, state="disabled")
        self.text_area.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Ensure the window gets keyboard focus when clicked
        self.root.bind("<Button-1>", lambda e: self.root.focus_set())

        # Internal state
        self.logging = False

    def start_logging(self):
        if not self.consent_var.get():
            messagebox.showwarning("Consent required", "You must check the consent box before starting logging.")
            return
        if self.logging:
            return

        # Bind key events only to this root window (captures when focused)
        self.root.bind("<Key>", self.on_key)
        self.logging = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.info_label.config(text="Logging is ON. App must be focused to capture keys. Consent recorded.")

        # Ensure log file exists and add header
        try:
            if not os.path.exists(LOG_FILENAME):
                with open(LOG_FILENAME, "w", encoding="utf-8") as f:
                    f.write(f"Keystroke log started: {datetime.now().isoformat()}\n")
        except Exception as e:
            messagebox.showerror("File error", f"Unable to create log file: {e}")
            self.stop_logging()

    def stop_logging(self):
        if not self.logging:
            return
        try:
            self.root.unbind("<Key>")
        except Exception:
            pass
        self.logging = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.info_label.config(text="Logging is OFF.")

    def clear_display(self):
        self.text_area.config(state="normal")
        self.text_area.delete("1.0", tk.END)
        self.text_area.config(state="disabled")

    def on_key(self, event):
        """
        event.char is the printed character (may be empty for special keys),
        event.keysym is the symbolic name (e.g., 'Return', 'BackSpace', 'a').
        """
        char = event.char
        keysym = event.keysym

        if char and char.isprintable():
            key_repr = char
        else:
            key_repr = f"<{keysym}>"

        timestamp = datetime.now().isoformat(timespec="seconds")
        line = f"{timestamp}\t{key_repr}\n"

        # Append to file
        try:
            with open(LOG_FILENAME, "a", encoding="utf-8") as f:
                f.write(line)
        except Exception as e:
            # If file write fails, inform user and stop logging for safety
            messagebox.showerror("Write error", f"Failed to write to log file: {e}")
            self.stop_logging()
            return

        # Show in GUI
        self.text_area.config(state="normal")
        self.text_area.insert(tk.END, line)
        self.text_area.see(tk.END)
        self.text_area.config(state="disabled")

    def view_log_file(self):
        """Open the log file with the system default application (if available)."""
        if not os.path.exists(LOG_FILENAME):
            messagebox.showinfo("No log", "Log file does not exist yet.")
            return

        try:
            if sys.platform.startswith("win"):
                os.startfile(os.path.abspath(LOG_FILENAME))
            elif sys.platform.startswith("darwin"):
                subprocess.run(["open", os.path.abspath(LOG_FILENAME)], check=False)
            else:
                # Linux and other Unices - prefer xdg-open if present
                if shutil.which("xdg-open"):
                    subprocess.run(["xdg-open", os.path.abspath(LOG_FILENAME)], check=False)
                else:
                    # Fallback: attempt to open with less (terminal) or show a message
                    messagebox.showinfo("Open log", f"Log saved at: {os.path.abspath(LOG_FILENAME)}")
        except Exception as e:
            messagebox.showerror("Open error", f"Could not open log file: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ConsentKeyLogger(root)
    root.mainloop()
 

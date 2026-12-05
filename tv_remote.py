"""
TV Color Buttons - Panasonic Google TV (TH-32PS670N) remote over Wi-Fi ADB.

Sends the Red / Green / Yellow / Blue keys (and basic navigation) to the TV,
so you can use "Add Favorite" etc. in the Channel List even though the
physical remote has no color buttons.

Requirements:
  - TV: Developer options > USB debugging = ON
  - PC and TV on the same Wi-Fi
  - platform-tools\\adb.exe next to this file (or adb on PATH)

Run:  python tv_remote.py
"""

import json
import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import simpledialog

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(HERE, "tv_remote_config.json")
NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0  # hide console popups

# Android keycodes
KEYS = {
    "RED": 183,      # Channel Management
    "GREEN": 184,    # Channel Operation
    "YELLOW": 185,   # Select Type
    "BLUE": 186,     # Add Favorite
    "UP": 19,
    "DOWN": 20,
    "LEFT": 21,
    "RIGHT": 22,
    "OK": 23,
    "BACK": 4,
    "HOME": 3,
    "CH_UP": 166,
    "CH_DOWN": 167,
    "TV": 170,
}


def find_adb():
    local = os.path.join(HERE, "platform-tools", "adb.exe" if sys.platform == "win32" else "adb")
    if os.path.exists(local):
        return local
    return shutil.which("adb")


def load_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except OSError:
        pass


def normalize_target(text):
    text = text.strip()
    if text and ":" not in text:
        text += ":5555"
    return text


class RemoteApp:
    def __init__(self, root):
        self.root = root
        self.adb = find_adb()
        self.cfg = load_config()
        self.target = None

        root.title("TV Color Buttons")
        root.configure(bg="#1e1e24")
        root.resizable(False, False)

        pad = {"padx": 6, "pady": 6}

        # --- Connection row ---
        top = tk.Frame(root, bg="#1e1e24")
        top.pack(fill="x", **pad)
        tk.Label(top, text="TV IP:", fg="white", bg="#1e1e24").pack(side="left")
        self.ip_var = tk.StringVar(value=self.cfg.get("ip", ""))
        ip_entry = tk.Entry(top, textvariable=self.ip_var, width=20)
        ip_entry.pack(side="left", padx=4)
        ip_entry.bind("<Return>", lambda e: self.connect())
        tk.Button(top, text="Connect", command=self.connect).pack(side="left", padx=2)
        tk.Button(top, text="Pair…", command=self.pair).pack(side="left", padx=2)

        self.status_var = tk.StringVar(value="Not connected")
        self.status = tk.Label(root, textvariable=self.status_var, fg="#ffcc66",
                               bg="#1e1e24", wraplength=360, justify="left")
        self.status.pack(fill="x", padx=8)

        # --- Color buttons ---
        colors = tk.Frame(root, bg="#1e1e24")
        colors.pack(**pad)
        spec = [
            ("RED", "Channel\nManagement", "#d9363e", "1"),
            ("GREEN", "Channel\nOperation", "#2e9d4f", "2"),
            ("YELLOW", "Select\nType", "#e8c22a", "3"),
            ("BLUE", "Add\nFavorite", "#2f7de1", "4"),
        ]
        for i, (key, label, color, shortcut) in enumerate(spec):
            fg = "black" if key == "YELLOW" else "white"
            b = tk.Button(colors, text=f"{label}\n[{shortcut}]", bg=color, fg=fg,
                          activebackground=color, width=11, height=4,
                          font=("Segoe UI", 10, "bold"),
                          command=lambda k=key: self.send(k))
            b.grid(row=0, column=i, padx=4)
            root.bind(shortcut, lambda e, k=key: None if isinstance(e.widget, tk.Entry) else self.send(k))

        # --- Navigation ---
        nav = tk.Frame(root, bg="#1e1e24")
        nav.pack(**pad)
        btn = dict(width=6, height=2, font=("Segoe UI", 10, "bold"))
        tk.Button(nav, text="▲", command=lambda: self.send("UP"), **btn).grid(row=0, column=1)
        tk.Button(nav, text="◀", command=lambda: self.send("LEFT"), **btn).grid(row=1, column=0)
        tk.Button(nav, text="OK", command=lambda: self.send("OK"), **btn).grid(row=1, column=1)
        tk.Button(nav, text="▶", command=lambda: self.send("RIGHT"), **btn).grid(row=1, column=2)
        tk.Button(nav, text="▼", command=lambda: self.send("DOWN"), **btn).grid(row=2, column=1)
        tk.Button(nav, text="Back", command=lambda: self.send("BACK"), **btn).grid(row=0, column=4, padx=(20, 0))
        tk.Button(nav, text="Home", command=lambda: self.send("HOME"), **btn).grid(row=1, column=4, padx=(20, 0))
        tk.Button(nav, text="TV", command=lambda: self.send("TV"), **btn).grid(row=2, column=4, padx=(20, 0))
        tk.Button(nav, text="CH +", command=lambda: self.send("CH_UP"), **btn).grid(row=0, column=5, padx=4)
        tk.Button(nav, text="CH −", command=lambda: self.send("CH_DOWN"), **btn).grid(row=2, column=5, padx=4)

        for seq, key in [("<Up>", "UP"), ("<Down>", "DOWN"), ("<Left>", "LEFT"),
                         ("<Right>", "RIGHT"), ("<Return>", "OK"), ("<BackSpace>", "BACK"),
                         ("<Escape>", "BACK")]:
            root.bind(seq, lambda e, k=key: None if isinstance(e.widget, tk.Entry) else self.send(k))

        # --- Custom keycode (for testing) ---
        custom = tk.Frame(root, bg="#1e1e24")
        custom.pack(fill="x", **pad)
        tk.Label(custom, text="Keycode:", fg="#aaaaaa", bg="#1e1e24").pack(side="left")
        self.code_var = tk.StringVar()
        code_entry = tk.Entry(custom, textvariable=self.code_var, width=8)
        code_entry.pack(side="left", padx=4)
        code_entry.bind("<Return>", lambda e: self.send_custom())
        tk.Button(custom, text="Send", command=self.send_custom).pack(side="left")

        if not self.adb:
            self.set_status("adb not found. Put platform-tools folder next to this file.", "#ff6666")
        elif self.ip_var.get():
            self.connect()

    # --- helpers ---
    def set_status(self, text, color="#ffcc66"):
        self.root.after(0, lambda: (self.status_var.set(text), self.status.config(fg=color)))

    def run_adb(self, *args, timeout=10):
        try:
            p = subprocess.run([self.adb, *args], capture_output=True, text=True,
                               timeout=timeout, creationflags=NO_WINDOW)
            return p.returncode, (p.stdout + p.stderr).strip()
        except subprocess.TimeoutExpired:
            return 1, "timeout"
        except OSError as ex:
            return 1, str(ex)

    def in_thread(self, fn):
        threading.Thread(target=fn, daemon=True).start()

    # --- actions ---
    def connect(self):
        if not self.adb:
            return
        target = normalize_target(self.ip_var.get())
        if not target:
            self.set_status("Enter the TV IP address (Settings > Network & Internet).", "#ff6666")
            return
        self.set_status(f"Connecting to {target}… (accept 'Allow USB debugging?' on the TV)")

        def work():
            self.run_adb("disconnect", target, timeout=5)
            code, out = self.run_adb("connect", target, timeout=15)
            if "connected" in out and "cannot" not in out and "failed" not in out:
                # check authorization
                c2, out2 = self.run_adb("-s", target, "shell", "echo", "ok", timeout=20)
                if c2 == 0 and "ok" in out2:
                    self.target = target
                    self.cfg["ip"] = self.ip_var.get().strip()
                    save_config(self.cfg)
                    self.set_status(f"Connected to {target} ✔", "#66dd88")
                    return
                if "unauthorized" in out2:
                    self.set_status("TV not authorized. On the TV choose 'Always allow' → OK, then Connect again.", "#ff6666")
                    return
                self.set_status(f"Connected but shell failed: {out2}", "#ff6666")
                return
            self.set_status(
                f"Could not connect: {out}\n"
                "Check: same Wi-Fi, correct IP, USB debugging ON. "
                "If the TV has 'Wireless debugging', use Pair… instead.", "#ff6666")

        self.in_thread(work)

    def pair(self):
        if not self.adb:
            return
        hp = simpledialog.askstring("Wireless debugging pair",
                                    "IP:Port shown under 'Pair device with pairing code'\n(e.g. 192.168.1.5:37123)",
                                    parent=self.root)
        if not hp:
            return
        code = simpledialog.askstring("Wireless debugging pair", "6-digit pairing code:", parent=self.root)
        if not code:
            return
        self.set_status("Pairing…")

        def work():
            c, out = self.run_adb("pair", hp.strip(), code.strip(), timeout=30)
            if "Successfully" in out:
                self.set_status("Paired ✔ Now enter IP:Port from the Wireless debugging screen and press Connect.", "#66dd88")
            else:
                self.set_status(f"Pairing failed: {out}", "#ff6666")

        self.in_thread(work)

    def send_code(self, code, name):
        if not self.target:
            self.set_status("Not connected. Press Connect first.", "#ff6666")
            return

        def work():
            c, out = self.run_adb("-s", self.target, "shell", "input", "keyevent", str(code))
            if c == 0:
                self.set_status(f"Sent {name} ({code})", "#66dd88")
            else:
                self.target = None
                self.set_status(f"Send failed ({out}). Press Connect again.", "#ff6666")

        self.in_thread(work)

    def send(self, key):
        self.send_code(KEYS[key], key)

    def send_custom(self):
        text = self.code_var.get().strip()
        if text:
            self.send_code(text, "keycode")


def main():
    root = tk.Tk()
    RemoteApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

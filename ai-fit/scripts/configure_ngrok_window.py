"""Local masked token entry with normal clipboard paste; no token in argv/logs."""
from pathlib import Path
import csv
import json
import os
import subprocess
import tkinter as tk
from tkinter import ttk

ROOT = Path(__file__).resolve().parents[1]
window = tk.Tk()
window.title('AI-FIT - Secure ngrok setup')
window.geometry('640x290')
window.resizable(False, False)
window.attributes('-topmost', True)
frame = ttk.Frame(window, padding=24)
frame.pack(fill='both', expand=True)
ttk.Label(frame, text='AI-FIT: connect your free ngrok account', font=('Segoe UI', 14, 'bold')).pack(anchor='w')
ttk.Label(frame, text='Copy only Your Authtoken from the ngrok dashboard.\nClick the field and press Ctrl+V, or use the Paste button.', padding=(0, 12)).pack(anchor='w')
row = ttk.Frame(frame)
row.pack(fill='x')
entry = ttk.Entry(row, show='*', font=('Segoe UI', 12))
entry.pack(side='left', fill='x', expand=True)
status = tk.StringVar(value='Token stays on this laptop. Do not send it in chat.')


def paste():
    try:
        value = window.clipboard_get().strip()
    except tk.TclError:
        status.set('Clipboard has no text. Copy Your Authtoken first.')
        return 'break'
    entry.delete(0, 'end')
    entry.insert(0, value)
    status.set('Pasted ' + str(len(value)) + ' characters. Click Save token.')
    entry.focus_set()
    return 'break'


def save():
    token = entry.get().strip()
    if len(token) < 20 or any(c.isspace() or ord(c) < 32 for c in token):
        status.set('Invalid token. Copy only Your Authtoken, not the whole command.')
        return
    config = ROOT / 'instance/ngrok.yml'
    try:
        config.parent.mkdir(exist_ok=True)
        config.touch(exist_ok=True)
        if os.name == 'nt':
            raw = subprocess.check_output(['whoami', '/user', '/fo', 'csv', '/nh'], text=True, creationflags=subprocess.CREATE_NO_WINDOW)
            sid = next(csv.reader([raw.strip()]))[1]
            result = subprocess.run(['icacls', str(config), '/inheritance:r', '/grant:r', '*' + sid + ':(F)'], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
            if result.returncode:
                status.set('Could not protect the token file. Nothing saved.')
                return
        config.write_text('version: "2"\nauthtoken: ' + json.dumps(token) + '\n', encoding='utf8')
    except OSError:
        status.set('Could not save the local config file. Return to Codex for help.')
        return
    entry.delete(0, 'end')
    entry.configure(state='disabled')
    save_button.configure(state='disabled')
    paste_button.configure(state='disabled')
    status.set('Configured successfully. Return to Codex and write done.')


paste_button = ttk.Button(row, text='Paste', command=paste)
paste_button.pack(side='right', padx=(10, 0))
entry.bind('<Control-v>', lambda event: paste())
entry.bind('<Control-V>', lambda event: paste())
save_button = ttk.Button(frame, text='Save token', command=save)
save_button.pack(anchor='w', pady=(16, 10))
ttk.Label(frame, textvariable=status, wraplength=590).pack(anchor='w')
window.bind('<Return>', lambda event: save())
entry.focus_set()
window.mainloop()

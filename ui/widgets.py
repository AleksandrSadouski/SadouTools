import tkinter as tk

from ui.styles import ACCENT, ACCENT_HOVER, BG_INPUT, BORDER, TEXT


def make_label(parent, text, bg):
    lbl = tk.Label(
        parent, text=text, font=('Segoe UI', 10, 'bold'),
        bg=bg, fg=TEXT
    )
    lbl.pack(anchor='w')
    return lbl


def make_entry(parent, var, bg):
    e = tk.Entry(
        parent, textvariable=var, font=('Consolas', 10),
        bg=BG_INPUT, fg=TEXT, insertbackground=TEXT,
        relief='flat', highlightthickness=1,
        highlightbackground=BORDER, highlightcolor=ACCENT
    )
    e.pack(side='left', fill='x', expand=True, ipady=6, padx=(0, 8))
    return e


def make_button(parent, text, command, bg):
    b = tk.Button(
        parent, text=text, command=command,
        font=('Segoe UI', 9, 'bold'),
        bg='#4b3f73', fg=TEXT,
        activebackground=ACCENT, activeforeground='white',
        relief='flat', cursor='hand2', padx=10, pady=6
    )
    b.pack(side='left', padx=(0, 6))
    b.bind('<Enter>', lambda e: b.config(bg=ACCENT))
    b.bind('<Leave>', lambda e: b.config(bg='#4b3f73'))
    return b
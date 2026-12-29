import os
import tkinter as tk
import webbrowser
from tkinter import ttk

from PIL import Image, ImageTk

from ui.json_tab import JsonTab
from ui.listing_tab import ListingTab
from ui.search_tab import SearchTab
from ui.styles import (
    ACCENT, ACCENT_DARK, ACCENT_HOVER, BG_HEADER, BG_MAIN,
    RES_DIR, configure_styles
)


class SadouToolsApp:
    def __init__(self, root):
        self.root = root
        self.root.title('SadouTools')
        self.root.geometry('780x720')
        self.root.configure(bg=BG_MAIN)
        self.root.minsize(700, 640)

        self.logo_img = None
        self.json_tab = None
        self.listing_tab = None
        self.search_tab = None

        configure_styles()
        self._build_ui()

    def _load_logo(self, size=64):
        candidates = [
            os.path.join(RES_DIR, 'resources', 'logo.png'),
            os.path.join(RES_DIR, 'resources', 'logo.jpg'),
        ]
        for path in candidates:
            if not os.path.isfile(path):
                continue
            try:
                pil = Image.open(path).convert('RGBA')
                pil.thumbnail((size, size), Image.LANCZOS)
                return ImageTk.PhotoImage(pil)
            except Exception:
                continue
        return None

    def _build_ui(self):
        header = tk.Frame(self.root, bg=BG_HEADER)
        header.pack(fill='x')

        header_inner = tk.Frame(header, bg=BG_HEADER)
        header_inner.pack(fill='x', padx=24, pady=(18, 16))

        logo = self._load_logo()
        if logo:
            self.logo_img = logo
            logo_box = tk.Frame(
                header_inner, bg=BG_HEADER,
                highlightthickness=1, highlightbackground=ACCENT_DARK
            )
            logo_box.pack(side='right', anchor='ne')
            tk.Label(
                logo_box, image=self.logo_img, bg=BG_HEADER, bd=0
            ).pack(padx=2, pady=2)

        text_col = tk.Frame(header_inner, bg=BG_HEADER)
        text_col.pack(side='left', fill='x', expand=True)

        tk.Label(
            text_col, text='SadouTools',
            font=('Segoe UI', 22, 'bold'),
            bg=BG_HEADER, fg=ACCENT
        ).pack(anchor='w')

        sep_line = tk.Frame(self.root, bg=ACCENT_DARK, height=1)
        sep_line.pack(fill='x')

        footer = tk.Frame(self.root, bg=BG_MAIN)
        footer.pack(side='bottom', fill='x', padx=28, pady=(4, 10))

        gh_link = tk.Label(
            footer, text='⌥ Github',
            font=('Segoe UI', 9, 'underline'),
            bg=BG_MAIN, fg=ACCENT, cursor='hand2'
        )
        gh_link.pack(side='right')
        gh_link.bind('<Button-1>', lambda e: webbrowser.open(
            'https://github.com/AleksandrSadouski/SadouTools'))
        gh_link.bind('<Enter>', lambda e: gh_link.config(fg=ACCENT_HOVER))
        gh_link.bind('<Leave>', lambda e: gh_link.config(fg=ACCENT))

        notebook = ttk.Notebook(self.root, style='Purple.TNotebook')
        notebook.pack(fill='both', expand=True, padx=24, pady=(12, 8))

        tab_json = tk.Frame(notebook, bg=BG_MAIN)
        tab_listing = tk.Frame(notebook, bg=BG_MAIN)
        tab_search = tk.Frame(notebook, bg=BG_MAIN)
        notebook.add(tab_json, text='  JSON Parser  ')
        notebook.add(tab_listing, text='  Code Listing  ')
        notebook.add(tab_search, text='  String Finder  ')

        self.json_tab = JsonTab(tab_json)
        self.listing_tab = ListingTab(tab_listing)
        self.search_tab = SearchTab(tab_search)
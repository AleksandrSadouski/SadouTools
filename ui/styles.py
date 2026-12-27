import os
import sys
from tkinter import ttk


BG_MAIN = '#16131f'
BG_HEADER = '#12101a'
BG_PANEL = '#241f38'
BG_INPUT = '#312a4d'
BORDER = '#3a3157'
ACCENT = '#9b6dff'
ACCENT_HOVER = '#b18cff'
ACCENT_DARK = '#6d48c4'
TEXT = '#ece8ff'
TEXT_MUTED = '#a79dcc'
SUCCESS = '#8be9a8'

if getattr(sys, 'frozen', False):
    PROJECT_ROOT = os.path.dirname(sys.executable)
    RES_DIR = sys._MEIPASS
else:
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    RES_DIR = PROJECT_ROOT


def configure_styles():
    style = ttk.Style()
    try:
        style.theme_use('default')
    except Exception:
        pass
    style.configure('Purple.TNotebook', background=BG_MAIN, borderwidth=0)
    style.configure(
        'Purple.TNotebook.Tab',
        background=BG_PANEL, foreground=TEXT_MUTED,
        padding=[16, 8], font=('Segoe UI', 10, 'bold'), borderwidth=0
    )
    style.map(
        'Purple.TNotebook.Tab',
        background=[('selected', ACCENT)],
        foreground=[('selected', 'white')]
    )
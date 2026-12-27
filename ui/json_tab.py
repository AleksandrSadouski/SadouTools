import json
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from modules.json_module import parse_json_file, save_texts
from ui.styles import (
    ACCENT, ACCENT_DARK, ACCENT_HOVER, BG_INPUT, BG_MAIN, BG_PANEL,
    BORDER, PROJECT_ROOT, TEXT, TEXT_MUTED
)
from ui.widgets import make_button, make_entry, make_label


class JsonTab:
    def __init__(self, parent):
        self.parent = parent
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.separator_var = tk.StringVar(value='_____')
        self._build()

    def _build(self):
        panel = tk.Frame(self.parent, bg=BG_PANEL,
                         highlightthickness=1, highlightbackground=BORDER)
        panel.pack(fill='both', expand=True, pady=(8, 0))

        inner = tk.Frame(panel, bg=BG_PANEL)
        inner.pack(fill='both', expand=True, padx=20, pady=18)

        make_label(inner, 'Входной JSON-файл:', BG_PANEL)
        row_in = tk.Frame(inner, bg=BG_PANEL)
        row_in.pack(fill='x', pady=(4, 14))
        make_entry(row_in, self.input_path, BG_PANEL)
        make_button(row_in, 'Обзор…', self._choose_input, BG_PANEL)

        make_label(inner, 'Выходной TXT-файл:', BG_PANEL)
        row_out = tk.Frame(inner, bg=BG_PANEL)
        row_out.pack(fill='x', pady=(4, 14))
        make_entry(row_out, self.output_path, BG_PANEL)
        make_button(row_out, 'Обзор…', self._choose_output, BG_PANEL)

        make_label(inner, 'Разделитель между блоками:', BG_PANEL)
        row_sep = tk.Frame(inner, bg=BG_PANEL)
        row_sep.pack(fill='x', pady=(4, 18))
        tk.Entry(
            row_sep, textvariable=self.separator_var,
            font=('Consolas', 11), bg=BG_INPUT, fg=TEXT,
            insertbackground=TEXT, relief='flat',
            highlightthickness=1, highlightbackground=BORDER,
            highlightcolor=ACCENT
        ).pack(side='left', fill='x', expand=True, ipady=6)

        run_btn = tk.Button(
            inner, text='▶  Запустить парсинг',
            font=('Segoe UI', 12, 'bold'),
            bg=ACCENT, fg='white',
            activebackground=ACCENT_DARK, activeforeground='white',
            relief='flat', cursor='hand2', padx=20, pady=10
        )
        run_btn.pack(fill='x')
        run_btn.bind('<Enter>', lambda e: run_btn.config(bg=ACCENT_HOVER))
        run_btn.bind('<Leave>', lambda e: run_btn.config(bg=ACCENT))
        run_btn.bind('<ButtonPress-1>', lambda e: run_btn.config(bg=ACCENT_DARK))
        run_btn.bind('<ButtonRelease-1>', lambda e: self._run(run_btn))

        make_label(inner, 'Журнал:', BG_PANEL)
        log_frame = tk.Frame(inner, bg=BG_PANEL)
        log_frame.pack(fill='both', expand=True, pady=(4, 0))

        self.log = tk.Text(
            log_frame, height=7, bg=BG_INPUT, fg=TEXT,
            font=('Consolas', 10), relief='flat', wrap='word',
            insertbackground=TEXT,
            highlightthickness=1, highlightbackground=BORDER
        )
        self.log.pack(side='left', fill='both', expand=True)

        scroll = ttk.Scrollbar(log_frame, command=self.log.yview)
        scroll.pack(side='right', fill='y')
        self.log.config(yscrollcommand=scroll.set, state='disabled')

    def _choose_input(self):
        start_dir = os.path.join(PROJECT_ROOT, 'input')
        os.makedirs(start_dir, exist_ok=True)

        path = filedialog.askopenfilename(
            title='Выберите JSON-файл',
            initialdir=start_dir,
            filetypes=[('JSON файлы', '*.json'), ('Все файлы', '*.*')]
        )
        if path:
            self.input_path.set(path)
            if not self.output_path.get():
                base = os.path.splitext(os.path.basename(path))[0]
                out_dir = os.path.join(PROJECT_ROOT, 'output')
                os.makedirs(out_dir, exist_ok=True)
                self.output_path.set(os.path.join(out_dir, base + '.txt'))

    def _choose_output(self):
        start_dir = os.path.join(PROJECT_ROOT, 'output')
        os.makedirs(start_dir, exist_ok=True)

        path = filedialog.asksaveasfilename(
            title='Сохранить как…',
            initialdir=start_dir,
            defaultextension='.txt',
            filetypes=[('Текстовые файлы', '*.txt'), ('Все файлы', '*.*')]
        )
        if path:
            self.output_path.set(path)

    def _log(self, msg):
        self.log.config(state='normal')
        self.log.insert('end', msg + '\n')
        self.log.see('end')
        self.log.config(state='disabled')

    def _run(self, button):
        button.config(bg=ACCENT_DARK)
        self.parent.after(100, lambda: button.config(bg=ACCENT))

        in_path = self.input_path.get().strip()
        out_path = self.output_path.get().strip()
        sep = self.separator_var.get()

        if not in_path or not os.path.isfile(in_path):
            messagebox.showerror('Ошибка', 'Выберите существующий JSON-файл.')
            return
        if not out_path:
            messagebox.showerror('Ошибка', 'Укажите путь для сохранения TXT.')
            return

        try:
            out_dir = os.path.dirname(os.path.abspath(out_path))
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            texts = parse_json_file(in_path)
            save_texts(texts, out_path, sep)
            self._log(f'✓ Найдено блоков с текстом: {len(texts)}')
            self._log(f'✓ Сохранено в: {out_path}')
            messagebox.showinfo(
                'Готово',
                f'Успешно обработано!\n\nБлоков с текстом: {len(texts)}\nФайл: {out_path}'
            )
        except json.JSONDecodeError as e:
            self._log(f'✗ Ошибка JSON: {e}')
            messagebox.showerror('Ошибка JSON', f'Не удалось прочитать JSON:\n{e}')
        except Exception as e:
            self._log(f'✗ Ошибка: {e}')
            messagebox.showerror('Ошибка', f'Что-то пошло не так:\n{e}')
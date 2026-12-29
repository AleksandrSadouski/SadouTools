import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from modules.search_module import build_search_report
from ui.styles import (
    ACCENT, ACCENT_DARK, ACCENT_HOVER, BG_INPUT, BG_PANEL,
    BORDER, PROJECT_ROOT, TEXT
)
from ui.widgets import make_button, make_entry, make_label
from utils.files import normalize_path, read_text_file


class SearchTab:
    def __init__(self, parent):
        self.parent = parent
        self.root_dir = tk.StringVar()
        self.keyword = tk.StringVar()
        self.search_output = tk.StringVar()
        self.search_files = []
        self._search_norm_paths = set()
        self._build()

    def _build(self):
        panel = tk.Frame(self.parent, bg=BG_PANEL,
                         highlightthickness=1, highlightbackground=BORDER)
        panel.pack(fill='both', expand=True, pady=(8, 0))

        inner = tk.Frame(panel, bg=BG_PANEL)
        inner.pack(fill='both', expand=True, padx=20, pady=18)

        make_label(inner, 'Корень проекта (необязательно):', BG_PANEL)
        row_root = tk.Frame(inner, bg=BG_PANEL)
        row_root.pack(fill='x', pady=(4, 12))
        make_entry(row_root, self.root_dir, BG_PANEL)
        make_button(row_root, 'Обзор…', self._choose_root, BG_PANEL)

        make_label(inner, 'Ключевое слово (с учётом регистра):', BG_PANEL)
        row_word = tk.Frame(inner, bg=BG_PANEL)
        row_word.pack(fill='x', pady=(4, 12))
        tk.Entry(
            row_word, textvariable=self.keyword,
            font=('Consolas', 11), bg=BG_INPUT, fg=TEXT,
            insertbackground=TEXT, relief='flat',
            highlightthickness=1, highlightbackground=BORDER,
            highlightcolor=ACCENT
        ).pack(side='left', fill='x', expand=True, ipady=6)

        make_label(inner, 'Файлы и папки для поиска:', BG_PANEL)
        files_frame = tk.Frame(inner, bg=BG_PANEL)
        files_frame.pack(fill='both', expand=True, pady=(4, 12))

        listbox = tk.Listbox(
            files_frame, height=6, bg=BG_INPUT, fg=TEXT,
            font=('Consolas', 10), relief='flat', selectbackground=ACCENT,
            selectforeground='white', highlightthickness=1,
            highlightbackground=BORDER, activestyle='none',
            selectmode='extended', exportselection=False
        )
        listbox.pack(side='left', fill='both', expand=True)
        listbox.bind('<Button-1>', self._on_listbox_click)
        self.files_listbox = listbox

        scroll2 = ttk.Scrollbar(files_frame, command=listbox.yview)
        scroll2.pack(side='right', fill='y')
        listbox.config(yscrollcommand=scroll2.set)

        btn_row = tk.Frame(inner, bg=BG_PANEL)
        btn_row.pack(fill='x', pady=(0, 12))
        make_button(btn_row, 'Добавить файлы…', self._add_files, BG_PANEL)
        make_button(btn_row, 'Добавить папку…', self._add_folder, BG_PANEL)
        make_button(btn_row, 'Удалить выбранное', self._remove_files, BG_PANEL)
        make_button(btn_row, 'Очистить', self._clear_files, BG_PANEL)

        make_label(inner, 'Выходной TXT-файл:', BG_PANEL)
        row_out = tk.Frame(inner, bg=BG_PANEL)
        row_out.pack(fill='x', pady=(4, 14))
        make_entry(row_out, self.search_output, BG_PANEL)
        make_button(row_out, 'Обзор…', self._choose_output, BG_PANEL)

        run_btn = tk.Button(
            inner, text='▶  Запустить поиск',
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
            log_frame, height=4, bg=BG_INPUT, fg=TEXT,
            font=('Consolas', 10), relief='flat', wrap='word',
            insertbackground=TEXT,
            highlightthickness=1, highlightbackground=BORDER
        )
        self.log.pack(side='left', fill='both', expand=True)

        scroll3 = ttk.Scrollbar(log_frame, command=self.log.yview)
        scroll3.pack(side='right', fill='y')
        self.log.config(yscrollcommand=scroll3.set, state='disabled')

    def _on_listbox_click(self, event):
        index = self.files_listbox.nearest(event.y)
        if index < 0:
            return
        bbox = self.files_listbox.bbox(index)
        if not bbox:
            return
        if event.y < bbox[1] or event.y > bbox[1] + bbox[3]:
            return

        state = event.state
        ctrl = bool(state & 0x0004)
        shift = bool(state & 0x0001)

        if not ctrl and not shift:
            if index in self.files_listbox.curselection():
                self.files_listbox.selection_clear(index)
                return 'break'

    def _choose_root(self):
        path = filedialog.askdirectory(
            title='Выберите корень проекта', initialdir=PROJECT_ROOT
        )
        if path:
            self.root_dir.set(path)
            self._refresh_files_listbox()

    def _rebuild_norm_paths(self):
        self._search_norm_paths = {normalize_path(p) for p in self.search_files}

    def _try_add_file(self, path):
        norm = normalize_path(path)
        if norm in self._search_norm_paths:
            self._log(f'✗ Дубликат: {path}')
            return 'duplicate'
        if read_text_file(path) is None:
            self._log(f'✗ Нечитаемый/бинарный: {path}')
            return 'unreadable'
        self.search_files.append(path)
        self._search_norm_paths.add(norm)
        return 'added'

    def _add_files(self):
        start_dir = self.root_dir.get().strip() or PROJECT_ROOT
        paths = filedialog.askopenfilenames(
            title='Выберите файлы для поиска',
            initialdir=start_dir,
            filetypes=[('Все файлы', '*.*')]
        )
        if not paths:
            return

        added = 0
        skipped_dup = 0
        skipped_unreadable = 0
        for p in paths:
            result = self._try_add_file(p)
            if result == 'added':
                added += 1
            elif result == 'duplicate':
                skipped_dup += 1
            elif result == 'unreadable':
                skipped_unreadable += 1

        self._refresh_files_listbox()
        total_skipped = skipped_dup + skipped_unreadable
        if total_skipped:
            lines = [f'Добавлено: {added}', f'Пропущено: {total_skipped}']
            if skipped_dup:
                lines.append(f'{skipped_dup} (дубликаты)')
            if skipped_unreadable:
                lines.append(f'{skipped_unreadable} (нечитаемые)')
            messagebox.showwarning('Пропущено', '\n'.join(lines))

    def _add_folder(self):
        start_dir = self.root_dir.get().strip() or PROJECT_ROOT
        folder = filedialog.askdirectory(
            title='Выберите папку для поиска', initialdir=start_dir
        )
        if not folder:
            return

        added = 0
        skipped_dup = 0
        skipped_unreadable = 0
        for dirpath, dirnames, filenames in os.walk(folder):
            dirnames.sort()
            for fn in sorted(filenames):
                full = os.path.join(dirpath, fn)
                result = self._try_add_file(full)
                if result == 'added':
                    added += 1
                elif result == 'duplicate':
                    skipped_dup += 1
                elif result == 'unreadable':
                    skipped_unreadable += 1

        self._refresh_files_listbox()
        total_skipped = skipped_dup + skipped_unreadable
        lines = [f'Добавлено: {added}']
        if total_skipped:
            lines.append(f'Пропущено: {total_skipped}')
            if skipped_dup:
                lines.append(f'{skipped_dup} (дубликаты)')
            if skipped_unreadable:
                lines.append(f'{skipped_unreadable} (нечитаемые)')
        messagebox.showinfo('Папка обработана', '\n'.join(lines))

    def _remove_files(self):
        sel = list(self.files_listbox.curselection())
        for idx in reversed(sel):
            del self.search_files[idx]
        self._rebuild_norm_paths()
        self._refresh_files_listbox()

    def _clear_files(self):
        self.search_files = []
        self._search_norm_paths.clear()
        self._refresh_files_listbox()

    def _refresh_files_listbox(self):
        self.files_listbox.delete(0, 'end')
        root = self.root_dir.get().strip()
        for p in self.search_files:
            if root:
                try:
                    rel = os.path.relpath(p, root)
                except ValueError:
                    rel = p
                self.files_listbox.insert('end', '\\' + rel.replace('/', '\\').lstrip('\\'))
            else:
                self.files_listbox.insert('end', p)

    def _choose_output(self):
        start_dir = os.path.join(PROJECT_ROOT, 'output')
        os.makedirs(start_dir, exist_ok=True)

        path = filedialog.asksaveasfilename(
            title='Сохранить результат как…',
            initialdir=start_dir,
            defaultextension='.txt',
            filetypes=[('Текстовые файлы', '*.txt'), ('Все файлы', '*.*')]
        )
        if path:
            self.search_output.set(path)

    def _log(self, msg):
        self.log.config(state='normal')
        self.log.insert('end', msg + '\n')
        self.log.see('end')
        self.log.config(state='disabled')

    def _run(self, button):
        button.config(bg=ACCENT_DARK)
        self.parent.after(100, lambda: button.config(bg=ACCENT))

        root = self.root_dir.get().strip()
        word = self.keyword.get()
        out_path = self.search_output.get().strip()

        if not word:
            messagebox.showerror('Ошибка', 'Введите ключевое слово для поиска.')
            return
        if not self.search_files:
            messagebox.showerror('Ошибка', 'Добавьте хотя бы один файл или папку.')
            return
        if not out_path:
            base = f'search_{word}.txt'
            out_dir = os.path.join(PROJECT_ROOT, 'output')
            os.makedirs(out_dir, exist_ok=True)
            out_path = os.path.join(out_dir, base)
            self.search_output.set(out_path)

        try:
            out_dir = os.path.dirname(os.path.abspath(out_path))
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            report, total_matches = build_search_report(root, word, self.search_files)
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(report)

            self._log(f'✓ Проверено файлов: {len(self.search_files)}')
            self._log(f'✓ Найдено совпадений: {total_matches}')
            self._log(f'✓ Сохранено в: {out_path}')
            messagebox.showinfo(
                'Готово',
                f'Поиск завершён!\n\nФайлов проверено: {len(self.search_files)}\nСовпадений: {total_matches}\nФайл: {out_path}'
            )
        except Exception as e:
            self._log(f'✗ Ошибка: {e}')
            messagebox.showerror('Ошибка', f'Что-то пошло не так:\n{e}')
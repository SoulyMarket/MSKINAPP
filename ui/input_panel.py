"""Top input strip — horizontal two-column form with history."""
import tkinter as tk
from typing import Callable, List

import customtkinter as ctk

from ui.theme import Theme


class _PillToggle(ctk.CTkFrame):

    _OPTIONS = [('Maximiser', 'max'), ('Minimiser', 'min')]

    def __init__(self, master, variable: tk.StringVar, **kw):
        super().__init__(master, fg_color=Theme.BG_INPUT, corner_radius=12, **kw)
        self._var = variable
        self._btns: dict = {}
        for col, (label, value) in enumerate(self._OPTIONS):
            btn = ctk.CTkButton(
                self, text=label,
                command=lambda v=value: self._select(v),
                font=Theme.FONT_SMALL,
                corner_radius=10,
                height=22,
                width=94,
                border_width=0,
                fg_color='transparent',
                hover_color=Theme.BG_HOVER,
                text_color=Theme.TEXT_2,
            )
            btn.grid(row=0, column=col, padx=3, pady=3)
            self._btns[value] = btn
        self._refresh()

    def _select(self, value: str) -> None:
        self._var.set(value)
        self._refresh()

    def _refresh(self) -> None:
        current = self._var.get()
        for value, btn in self._btns.items():
            if value == current:
                btn.configure(fg_color=Theme.VIOLET, hover_color=Theme.VIOLET_LT,
                              text_color='#ffffff')
            else:
                btn.configure(fg_color='transparent', hover_color=Theme.BG_HOVER,
                              text_color=Theme.TEXT_2)


class InputPanel(ctk.CTkFrame):

    def __init__(self, master, on_solve: Callable, **kw):
        super().__init__(
            master,
            fg_color=Theme.BG_PANEL,
            corner_radius=Theme.R_LG,
            **kw,
        )
        self._on_solve_cb = on_solve
        self._history_chips: List[ctk.CTkFrame] = []
        self._build()

    # ── Build ────────────────────────────────────────────────────────────

    def _build(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(2, weight=1)
        px = 12

        # ── Left column: Objectif + Type + Calculer ───────────────────────
        left = ctk.CTkFrame(self, fg_color='transparent')
        left.grid(row=0, column=0, sticky='nsew', padx=(px, 0), pady=px)
        left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(left, text='OBJECTIF', font=Theme.FONT_LABEL,
                     text_color=Theme.TEXT_3, anchor='w').grid(
            row=0, column=0, sticky='w', pady=(0, 3))

        self._obj_entry = ctk.CTkEntry(
            left,
            placeholder_text='ex: 3x1 + 5x2',
            font=Theme.FONT_MONO,
            fg_color=Theme.BG_INPUT,
            border_color=Theme.BORDER, border_width=1,
            text_color=Theme.TEXT_1,
            placeholder_text_color=Theme.TEXT_3,
            height=28, corner_radius=Theme.R_SM,
        )
        self._obj_entry.grid(row=1, column=0, sticky='ew', pady=(0, 6))
        self._obj_entry.insert(0, '3x1 + 5x2')

        self._obj_type = tk.StringVar(value='max')
        _PillToggle(left, self._obj_type).grid(row=2, column=0, sticky='ew', pady=(0, 6))

        self._solve_btn = ctk.CTkButton(
            left,
            text='CALCULER',
            font=ctk.CTkFont(family='Segoe UI', size=11, weight='bold'),
            fg_color=Theme.VIOLET,
            hover_color=Theme.VIOLET_LT,
            text_color='#ffffff',
            height=32, corner_radius=Theme.R_SM,
            command=self.trigger_solve,
        )
        self._solve_btn.grid(row=3, column=0, sticky='ew')

        # ── Vertical separator ────────────────────────────────────────────
        ctk.CTkFrame(self, width=1, fg_color=Theme.BORDER).grid(
            row=0, column=1, sticky='ns', padx=px, pady=px)

        # ── Right column: Contraintes + actions ───────────────────────────
        right = ctk.CTkFrame(self, fg_color='transparent')
        right.grid(row=0, column=2, sticky='nsew', padx=(0, px), pady=px)
        right.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(right, text='CONTRAINTES', font=Theme.FONT_LABEL,
                     text_color=Theme.TEXT_3, anchor='w').grid(
            row=0, column=0, sticky='w', pady=(0, 3))

        self._cons_box = ctk.CTkTextbox(
            right, height=68,
            font=Theme.FONT_MONO,
            fg_color=Theme.BG_INPUT,
            border_color=Theme.BORDER, border_width=1,
            text_color=Theme.TEXT_1,
            corner_radius=Theme.R_SM,
        )
        self._cons_box.grid(row=1, column=0, sticky='ew', pady=(0, 6))
        self._cons_box.insert('1.0', 'x1 + x2 <= 4\n2x1 + x2 <= 6')

        sec = ctk.CTkFrame(right, fg_color='transparent')
        sec.grid(row=2, column=0, sticky='ew')
        sec.grid_columnconfigure((0, 1), weight=1)

        for col, (lbl, cmd) in enumerate([('Réinitialiser', self._clear),
                                           ('Exemple', self._load_example)]):
            ctk.CTkButton(
                sec, text=lbl,
                font=Theme.FONT_SMALL,
                fg_color=Theme.BG_RAISED, hover_color=Theme.BG_HOVER,
                text_color=Theme.TEXT_2,
                border_color=Theme.BORDER, border_width=1,
                height=24, corner_radius=Theme.R_SM,
                command=cmd,
            ).grid(row=0, column=col, sticky='ew',
                   padx=(0, 3) if col == 0 else (3, 0))

        # ── History strip (full width) ─────────────────────────────────────
        ctk.CTkFrame(self, height=1, fg_color=Theme.BORDER).grid(
            row=1, column=0, columnspan=3, sticky='ew', padx=px)

        hist_row = ctk.CTkFrame(self, fg_color='transparent')
        hist_row.grid(row=2, column=0, columnspan=3, sticky='ew',
                      padx=px, pady=(5, 7))
        hist_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(hist_row, text='HISTORIQUE', font=Theme.FONT_LABEL,
                     text_color=Theme.TEXT_3).grid(row=0, column=0, padx=(0, 8))

        self._hist_scroll = ctk.CTkScrollableFrame(
            hist_row, height=26,
            fg_color='transparent',
            corner_radius=0,
            orientation='horizontal',
        )
        self._hist_scroll.grid(row=0, column=1, sticky='ew')

        self._hist_empty = ctk.CTkLabel(
            self._hist_scroll,
            text='Aucun calcul effectué.',
            font=Theme.FONT_LABEL, text_color=Theme.TEXT_3,
        )
        self._hist_empty.pack(side='left', padx=4)

    # ── Public API ───────────────────────────────────────────────────────

    def get_raw_inputs(self) -> dict:
        return {
            'obj_expr': self._obj_entry.get().strip(),
            'constraints_text': self._cons_box.get('1.0', 'end').strip(),
            'obj_type': self._obj_type.get(),
        }

    def trigger_solve(self) -> None:
        self._solve_btn.configure(
            text='Calcul…', state='disabled', fg_color=Theme.INDIGO,
        )
        self.update_idletasks()
        self.after(25, self._execute_solve)

    def _execute_solve(self) -> None:
        self._on_solve_cb(self.get_raw_inputs())
        if str(self._solve_btn.cget('state')) == 'disabled':
            self._reset_solve_btn()

    def add_history(self, entry: dict) -> None:
        success = entry['status'] == 'optimal'
        self._solve_btn.configure(
            text='Terminé' if success else 'Erreur',
            fg_color=Theme.GREEN if success else Theme.RED,
            state='normal',
        )
        self.after(2000, self._reset_solve_btn)

        self._hist_empty.pack_forget()

        label = f"{'✓' if success else '✗'}  {entry['summary']}"
        if entry.get('detail'):
            label += f"  ·  {entry['detail']}"

        chip = ctk.CTkFrame(
            self._hist_scroll,
            fg_color=Theme.BG_RAISED,
            border_color=Theme.GREEN if success else Theme.RED,
            border_width=1,
            corner_radius=Theme.R_SM,
        )
        chip.pack(side='left', padx=(0, 4), pady=1)

        ctk.CTkLabel(
            chip, text=label,
            font=Theme.FONT_LABEL,
            text_color=Theme.GREEN_LT if success else Theme.RED,
        ).pack(padx=8, pady=3)

        self._history_chips.append(chip)

    # ── Private ──────────────────────────────────────────────────────────

    def _reset_solve_btn(self) -> None:
        self._solve_btn.configure(
            text='CALCULER',
            fg_color=Theme.VIOLET,
            hover_color=Theme.VIOLET_LT,
            state='normal',
        )

    def _clear(self) -> None:
        self._obj_entry.delete(0, 'end')
        self._cons_box.delete('1.0', 'end')

    def _load_example(self) -> None:
        self._clear()
        self._obj_entry.insert(0, '3x1 + 5x2')
        self._cons_box.insert('1.0', 'x1 + x2 <= 4\n2x1 + x2 <= 6')
        self._obj_type.set('max')

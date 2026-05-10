"""Left sidebar: objective, constraints, history."""
import tkinter as tk
from typing import Callable, List, Optional

import customtkinter as ctk

from ui.theme import Theme


_EXAMPLE_OBJ  = '3x1 + 5x2'
_EXAMPLE_CONS = ('x1 + x2 <= 4\n'
                 '2x1 + x2 <= 6')


class InputPanel(ctk.CTkFrame):
    """Left panel containing the LP input form and history list."""

    def __init__(self, master, on_solve: Callable, **kwargs):
        super().__init__(
            master,
            fg_color=Theme.BG_MEDIUM,
            corner_radius=Theme.RADIUS_LG,
            width=320,
            **kwargs,
        )
        self.grid_propagate(False)
        self._on_solve = on_solve
        self._history: List[dict] = []

        self._build()

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def _build(self):
        self.grid_rowconfigure(7, weight=1)   # history expands
        self.grid_columnconfigure(0, weight=1)

        pad = {'padx': 14, 'pady': (0, 0)}

        # Title
        ctk.CTkLabel(
            self, text='⚙  Saisie du Problème',
            font=Theme.FONT_HEADING, text_color=Theme.ACCENT_BLUE,
        ).grid(row=0, column=0, sticky='w', padx=14, pady=(14, 6))

        # Separator
        ctk.CTkFrame(self, height=1, fg_color=Theme.BORDER).grid(
            row=1, column=0, sticky='ew', padx=12, pady=(0, 10))

        # Optimisation type
        self._obj_type = tk.StringVar(value='max')
        type_frame = ctk.CTkFrame(self, fg_color='transparent')
        type_frame.grid(row=2, column=0, sticky='w', padx=14, pady=(0, 6))

        Theme.section_label(type_frame, 'Type :').pack(side='left', padx=(0, 10))
        for label, val in [('Maximisation', 'max'), ('Minimisation', 'min')]:
            ctk.CTkRadioButton(
                type_frame, text=label, variable=self._obj_type, value=val,
                font=Theme.FONT_BODY, text_color=Theme.TEXT_PRIMARY,
                fg_color=Theme.ACCENT_BLUE, border_color=Theme.BORDER,
            ).pack(side='left', padx=4)

        # Objective function
        Theme.section_label(self, 'Fonction objectif :').grid(
            row=3, column=0, sticky='w', padx=14, pady=(6, 2))

        self._obj_entry = ctk.CTkEntry(
            self, placeholder_text='ex : 3x1 + 5x2',
            font=Theme.FONT_MONO,
            fg_color=Theme.BG_LIGHT, border_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY,
            height=36, corner_radius=Theme.RADIUS_SM,
        )
        self._obj_entry.grid(row=4, column=0, sticky='ew', padx=14, pady=(0, 8))
        self._obj_entry.insert(0, _EXAMPLE_OBJ)

        # Constraints
        Theme.section_label(self, 'Contraintes (une par ligne) :').grid(
            row=5, column=0, sticky='w', padx=14, pady=(0, 2))

        self._cons_box = ctk.CTkTextbox(
            self, height=160,
            font=Theme.FONT_MONO,
            fg_color=Theme.BG_LIGHT, border_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY,
            corner_radius=Theme.RADIUS_SM,
        )
        self._cons_box.grid(row=6, column=0, sticky='ew', padx=14, pady=(0, 6))
        self._cons_box.insert('1.0', _EXAMPLE_CONS)

        # Hint
        ctk.CTkLabel(
            self,
            text='ℹ  Conditions xi ≥ 0 implicites. Seules\n   les contraintes  ≤  sont supportées.',
            font=Theme.FONT_SMALL, text_color=Theme.TEXT_MUTED,
            justify='left',
        ).grid(row=7, column=0, sticky='nw', padx=14, pady=(0, 8))

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color='transparent')
        btn_frame.grid(row=8, column=0, sticky='ew', padx=14, pady=(0, 8))
        btn_frame.grid_columnconfigure((0, 1), weight=1)

        self._solve_btn = ctk.CTkButton(
            btn_frame, text='▶  Résoudre',
            font=Theme.FONT_HEADING,
            fg_color=Theme.ACCENT_BLUE, hover_color='#1f6feb',
            text_color='#ffffff', corner_radius=Theme.RADIUS_SM,
            height=40, command=self.trigger_solve,
        )
        self._solve_btn.grid(row=0, column=0, columnspan=2, sticky='ew', pady=(0, 4))

        ctk.CTkButton(
            btn_frame, text='🗑  Effacer',
            font=Theme.FONT_BODY,
            fg_color=Theme.BG_LIGHT, hover_color=Theme.BG_CARD,
            text_color=Theme.TEXT_SECONDARY, border_color=Theme.BORDER,
            border_width=1, corner_radius=Theme.RADIUS_SM,
            height=32, command=self._clear,
        ).grid(row=1, column=0, sticky='ew', padx=(0, 3))

        ctk.CTkButton(
            btn_frame, text='📋  Exemple',
            font=Theme.FONT_BODY,
            fg_color=Theme.BG_LIGHT, hover_color=Theme.BG_CARD,
            text_color=Theme.TEXT_SECONDARY, border_color=Theme.BORDER,
            border_width=1, corner_radius=Theme.RADIUS_SM,
            height=32, command=self._load_example,
        ).grid(row=1, column=1, sticky='ew', padx=(3, 0))

        # History
        ctk.CTkFrame(self, height=1, fg_color=Theme.BORDER).grid(
            row=9, column=0, sticky='ew', padx=12, pady=(4, 6))

        Theme.section_label(self, 'Historique :').grid(
            row=10, column=0, sticky='w', padx=14, pady=(0, 4))

        self._history_frame = ctk.CTkScrollableFrame(
            self, height=130,
            fg_color=Theme.BG_CARD, corner_radius=Theme.RADIUS_SM,
        )
        self._history_frame.grid(row=11, column=0, sticky='ew', padx=14, pady=(0, 14))
        self._history_frame.grid_columnconfigure(0, weight=1)

        self._history_label = ctk.CTkLabel(
            self._history_frame,
            text='Aucune résolution effectuée.',
            font=Theme.FONT_SMALL, text_color=Theme.TEXT_MUTED,
        )
        self._history_label.grid(row=0, column=0, pady=8)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_raw_inputs(self) -> dict:
        return {
            'obj_expr': self._obj_entry.get().strip(),
            'constraints_text': self._cons_box.get('1.0', 'end').strip(),
            'obj_type': self._obj_type.get(),
        }

    def trigger_solve(self):
        raw = self.get_raw_inputs()
        self._on_solve(raw)

    def add_history(self, entry: dict):
        """Add a resolved problem to history."""
        self._history.insert(0, entry)

        # Remove placeholder
        self._history_label.grid_remove()

        idx = len(self._history) - 1
        row_idx = len(self._history) - 1

        frame = ctk.CTkFrame(
            self._history_frame,
            fg_color=Theme.BG_LIGHT,
            corner_radius=Theme.RADIUS_SM,
            border_color=Theme.BORDER, border_width=1,
        )
        frame.grid(row=row_idx, column=0, sticky='ew', pady=3, padx=2)
        frame.grid_columnconfigure(0, weight=1)

        status_color = Theme.ACCENT_GREEN if entry['status'] == 'optimal' else Theme.ACCENT_RED
        status_icon  = '✓' if entry['status'] == 'optimal' else '✗'

        ctk.CTkLabel(
            frame,
            text=f"{status_icon} {entry['summary']}",
            font=Theme.FONT_SMALL, text_color=status_color,
            anchor='w',
        ).grid(row=0, column=0, sticky='ew', padx=8, pady=(4, 0))

        ctk.CTkLabel(
            frame, text=entry.get('detail', ''),
            font=Theme.FONT_SMALL, text_color=Theme.TEXT_MUTED,
            anchor='w',
        ).grid(row=1, column=0, sticky='ew', padx=8, pady=(0, 4))

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    def _clear(self):
        self._obj_entry.delete(0, 'end')
        self._cons_box.delete('1.0', 'end')

    def _load_example(self):
        self._clear()
        self._obj_entry.insert(0, '3x1 + 5x2')
        self._cons_box.insert('1.0',
            'x1 + x2 <= 4\n'
            '2x1 + x2 <= 6'
        )
        self._obj_type.set('max')

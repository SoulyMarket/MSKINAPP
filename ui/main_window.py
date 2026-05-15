"""Main application window."""
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk

from graph.plotter import GraphPlotter
from parser.lp_parser import LPParser
from simplex.solver import SimplexSolver
from ui.input_panel import InputPanel
from ui.results_panel import ResultsPanel
from ui.theme import Theme
from utils.exporter import Exporter
from utils.validator import Validator


class MainWindow(ctk.CTk):

    def __init__(self):
        super().__init__()
        Theme.setup()

        self.title('SMIA')
        self.geometry('1080x700')
        self.minsize(820, 520)
        self.configure(fg_color=Theme.BG_BASE)

        self._parser    = LPParser()
        self._validator = Validator()
        self._plotter   = GraphPlotter()
        self._exporter  = Exporter()
        self._last_figure  = None
        self._last_problem = None
        self._last_result  = None

        self._build()
        self.bind('<Control-Return>', lambda _e: self._input_panel.trigger_solve())

    # ── Layout ───────────────────────────────────────────────────────────

    def _build(self) -> None:
        self.grid_rowconfigure(1, weight=0)   # input strip — fixed
        self.grid_rowconfigure(2, weight=1)   # results — fills remaining space
        self.grid_rowconfigure(3, weight=0)   # status bar
        self.grid_columnconfigure(0, weight=1)

        self._build_header()

        self._input_panel = InputPanel(self, on_solve=self._on_solve)
        self._input_panel.grid(row=1, column=0, sticky='ew', padx=8, pady=(4, 2))

        self._results_panel = ResultsPanel(self)
        self._results_panel.grid(row=2, column=0, sticky='nsew', padx=8, pady=(2, 4))

        self._build_statusbar()

    # ── Header ───────────────────────────────────────────────────────────

    def _build_header(self) -> None:
        outer = ctk.CTkFrame(self, fg_color=Theme.BG_PANEL, corner_radius=0, height=44)
        outer.grid(row=0, column=0, sticky='ew')
        outer.grid_propagate(False)
        outer.grid_columnconfigure(2, weight=1)

        icon = ctk.CTkFrame(outer, fg_color=Theme.VIOLET, width=28, height=28,
                            corner_radius=7)
        icon.grid(row=0, column=0, padx=(12, 7), pady=8)
        icon.grid_propagate(False)
        ctk.CTkLabel(
            icon, text='SM',
            font=ctk.CTkFont(family='Segoe UI', size=10, weight='bold'),
            text_color='#ffffff',
        ).place(relx=0.5, rely=0.5, anchor='center')

        ctk.CTkLabel(
            outer, text='SMIA',
            font=ctk.CTkFont(family='Segoe UI', size=14, weight='bold'),
            text_color=Theme.TEXT_1,
        ).grid(row=0, column=1, sticky='w', pady=8)

        ctk.CTkLabel(
            outer,
            text='Solveur d\'Optimisation Linéaire',
            font=Theme.FONT_SMALL, text_color=Theme.TEXT_3,
        ).grid(row=0, column=2, sticky='w', padx=10, pady=8)

        ctk.CTkButton(
            outer, text='Exporter PDF',
            font=Theme.FONT_SMALL,
            fg_color=Theme.BG_RAISED, hover_color=Theme.BG_HOVER,
            text_color=Theme.TEXT_2,
            border_color=Theme.BORDER, border_width=1,
            height=26, width=110, corner_radius=Theme.R_SM,
            command=self._export_pdf,
        ).grid(row=0, column=3, padx=(0, 10), pady=8, sticky='e')

        self._accent_canvas = tk.Canvas(
            outer, height=3, bd=0, highlightthickness=0, bg=Theme.BG_PANEL,
        )
        self._accent_canvas.grid(row=1, column=0, columnspan=4, sticky='ew')
        self._accent_canvas.bind(
            '<Configure>', lambda e: self._draw_gradient(self._accent_canvas))
        self.after(80, lambda: self._draw_gradient(self._accent_canvas))

    def _draw_gradient(self, canvas: tk.Canvas) -> None:
        w = canvas.winfo_width()
        if w < 2:
            return
        canvas.delete('all')
        stops = [(124, 58, 237), (99, 102, 241), (59, 130, 246)]
        n = len(stops) - 1
        for x in range(w):
            t  = x / w * n
            i  = min(int(t), n - 1)
            lt = t - i
            r  = int(stops[i][0] + (stops[i+1][0] - stops[i][0]) * lt)
            g  = int(stops[i][1] + (stops[i+1][1] - stops[i][1]) * lt)
            b  = int(stops[i][2] + (stops[i+1][2] - stops[i][2]) * lt)
            canvas.create_line(x, 0, x, 3, fill=f'#{r:02x}{g:02x}{b:02x}')

    # ── Status bar ───────────────────────────────────────────────────────

    def _build_statusbar(self) -> None:
        bar = ctk.CTkFrame(self, fg_color=Theme.BG_PANEL, height=20, corner_radius=0)
        bar.grid(row=3, column=0, sticky='ew')
        bar.grid_propagate(False)
        bar.grid_columnconfigure(1, weight=1)

        self._status_dot = ctk.CTkLabel(
            bar, text='●', font=Theme.FONT_LABEL, text_color=Theme.TEXT_3, width=14,
        )
        self._status_dot.grid(row=0, column=0, padx=(10, 2))

        self._status_lbl = ctk.CTkLabel(
            bar, text='Prêt',
            font=Theme.FONT_LABEL, text_color=Theme.TEXT_3, anchor='w',
        )
        self._status_lbl.grid(row=0, column=1, sticky='w')

        ctk.CTkLabel(
            bar,
            text='Ctrl+Enter pour calculer  ',
            font=Theme.FONT_LABEL, text_color=Theme.TEXT_3,
        ).grid(row=0, column=2, sticky='e')

    def _set_status(self, text: str, color: str) -> None:
        self._status_dot.configure(text_color=color)
        self._status_lbl.configure(text=text, text_color=color)

    # ── Solve callback ───────────────────────────────────────────────────

    def _on_solve(self, raw: dict) -> None:
        try:
            problem = self._parser.parse_problem(
                raw['obj_expr'], raw['constraints_text'], raw['obj_type'])
        except ValueError as exc:
            messagebox.showerror('Erreur de syntaxe', str(exc), parent=self)
            return

        ok, msg = self._validator.validate_problem(problem)
        if not ok:
            messagebox.showerror('Problème invalide', msg, parent=self)
            return

        result = SimplexSolver(
            c=problem['obj_coeffs'],
            A=problem['A'],
            b=problem['b'],
            constraint_types=problem['constraint_types'],
            var_names=problem['var_names'],
            obj_type=problem['obj_type'],
        ).solve()

        figure = None
        ok2, _ = self._validator.validate_for_graph(problem)
        if ok2 and result.status == 'optimal':
            figure = self._plotter.create_figure(
                c=problem['obj_coeffs'],
                A=problem['A'],
                b=problem['b'],
                var_names=problem['var_names'],
                optimal_point=result.optimal_solution,
                optimal_value=result.optimal_value,
                obj_type=problem['obj_type'],
            )

        self._last_figure  = figure
        self._last_problem = problem
        self._last_result  = result

        self._results_panel.display_results(problem, result, figure)

        ot       = 'Max' if raw['obj_type'] == 'max' else 'Min'
        vars_str = ', '.join(problem['var_names'])
        detail   = (f'Z* = {result.optimal_value:.4g}'
                    if result.status == 'optimal' else result.status)

        self._input_panel.add_history({
            'status':  result.status,
            'summary': f'{ot} Z({vars_str})',
            'detail':  detail,
        })

        if result.status == 'optimal':
            self._set_status(
                f'Solution optimale  ·  Z* = {result.optimal_value:.4g}'
                f'  ·  {len(result.iterations) - 1} itération(s)',
                Theme.GREEN_LT,
            )
        elif result.status == 'unbounded':
            self._set_status('Problème non borné', Theme.AMBER_LT)
        else:
            self._set_status(f'{result.message[:90]}', Theme.RED)

    # ── PDF export ───────────────────────────────────────────────────────

    def _export_pdf(self) -> None:
        if self._last_result is None:
            messagebox.showinfo('Aucun résultat',
                                'Effectuez un calcul avant d\'exporter.',
                                parent=self)
            return

        path = filedialog.asksaveasfilename(
            parent=self,
            defaultextension='.pdf',
            filetypes=[('PDF files', '*.pdf'), ('All files', '*.*')],
            initialfile='resultats_smia.pdf',
            title='Enregistrer les résultats',
        )
        if not path:
            return

        ok = self._exporter.export_pdf(
            path, self._last_problem, self._last_result, self._last_figure,
        )
        if ok:
            messagebox.showinfo('Export réussi',
                                f'Fichier enregistré :\n{path}', parent=self)
        else:
            messagebox.showerror('Erreur export',
                                 'Impossible d\'exporter le PDF.', parent=self)

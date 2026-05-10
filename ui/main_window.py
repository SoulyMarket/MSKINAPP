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
    """Root window of LP Solver Pro."""

    def __init__(self):
        super().__init__()
        Theme.setup()   # root window now exists → safe to create CTkFont objects

        self.title('LP Solver Pro — Résolution de Programmes Linéaires')
        self.geometry('1360x860')
        self.minsize(1050, 680)
        self.configure(fg_color=Theme.BG_DARK)

        self._parser    = LPParser()
        self._validator = Validator()
        self._plotter   = GraphPlotter()
        self._exporter  = Exporter()

        self._last_figure = None
        self._last_problem = None
        self._last_result  = None

        self._build()
        self.bind('<Control-Return>', lambda _e: self._input_panel.trigger_solve())

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # ---- Header bar ----
        header = ctk.CTkFrame(
            self, fg_color=Theme.BG_MEDIUM, height=56, corner_radius=0,
        )
        header.grid(row=0, column=0, columnspan=2, sticky='ew')
        header.grid_propagate(False)
        header.grid_columnconfigure(2, weight=1)

        ctk.CTkLabel(
            header, text='LP Solver Pro',
            font=Theme.FONT_TITLE, text_color=Theme.ACCENT_BLUE,
        ).grid(row=0, column=0, padx=20, pady=10, sticky='w')

        ctk.CTkLabel(
            header,
            text='Résolution par Simplexe & Méthode Graphique',
            font=Theme.FONT_BODY, text_color=Theme.TEXT_SECONDARY,
        ).grid(row=0, column=1, padx=10, pady=10, sticky='w')

        # Export button
        ctk.CTkButton(
            header, text='📄 Exporter PDF',
            font=Theme.FONT_BODY,
            fg_color=Theme.BG_LIGHT, hover_color=Theme.BG_CARD,
            text_color=Theme.TEXT_SECONDARY,
            border_color=Theme.BORDER, border_width=1,
            height=32, width=140, corner_radius=Theme.RADIUS_SM,
            command=self._export_pdf,
        ).grid(row=0, column=3, padx=14, pady=10, sticky='e')

        # ---- Separator ----
        ctk.CTkFrame(self, height=1, fg_color=Theme.BORDER).grid(
            row=0, column=0, columnspan=2, sticky='sew')

        # ---- Input sidebar ----
        self._input_panel = InputPanel(self, on_solve=self._on_solve)
        self._input_panel.grid(
            row=1, column=0, sticky='nsew', padx=(10, 5), pady=10)

        # ---- Results area ----
        self._results_panel = ResultsPanel(self)
        self._results_panel.grid(
            row=1, column=1, sticky='nsew', padx=(5, 10), pady=10)

    # ------------------------------------------------------------------
    # Solve callback
    # ------------------------------------------------------------------

    def _on_solve(self, raw: dict):
        obj_expr        = raw['obj_expr']
        constraints_text = raw['constraints_text']
        obj_type        = raw['obj_type']

        # --- Parse ---
        try:
            problem = self._parser.parse_problem(obj_expr, constraints_text, obj_type)
        except ValueError as exc:
            messagebox.showerror('Erreur de syntaxe', str(exc), parent=self)
            return

        # --- Validate ---
        ok, msg = self._validator.validate_problem(problem)
        if not ok:
            messagebox.showerror('Problème invalide', msg, parent=self)
            return

        # --- Solve (simplex) ---
        solver = SimplexSolver(
            c=problem['obj_coeffs'],
            A=problem['A'],
            b=problem['b'],
            constraint_types=problem['constraint_types'],
            var_names=problem['var_names'],
            obj_type=problem['obj_type'],
        )
        result = solver.solve()

        # --- Graph (only for 2-variable problems) ---
        figure = None
        can_graph, _ = self._validator.validate_for_graph(problem)
        if can_graph and result.status == 'optimal':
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

        # --- Display ---
        self._results_panel.display_results(problem, result, figure)

        # --- History entry ---
        ot = 'Max' if obj_type == 'max' else 'Min'
        vars_str = ', '.join(problem['var_names'])
        if result.status == 'optimal':
            detail = f'Z* = {result.optimal_value:.4g}'
        else:
            detail = result.status
        self._input_panel.add_history({
            'status': result.status,
            'summary': f'{ot} Z({vars_str})',
            'detail': detail,
        })

    # ------------------------------------------------------------------
    # PDF export
    # ------------------------------------------------------------------

    def _export_pdf(self):
        if self._last_result is None:
            messagebox.showinfo(
                'Aucun résultat',
                'Résolvez un problème avant d\'exporter.',
                parent=self,
            )
            return

        path = filedialog.asksaveasfilename(
            parent=self,
            defaultextension='.pdf',
            filetypes=[('PDF files', '*.pdf'), ('All files', '*.*')],
            initialfile='resultats_lp.pdf',
            title='Enregistrer les résultats en PDF',
        )
        if not path:
            return

        ok = self._exporter.export_pdf(
            path,
            self._last_problem,
            self._last_result,
            self._last_figure,
        )
        if ok:
            messagebox.showinfo('Export réussi', f'Fichier enregistré :\n{path}', parent=self)
        else:
            messagebox.showerror('Erreur export', 'Impossible d\'exporter le PDF.', parent=self)

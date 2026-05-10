"""Right panel: tabs for graph, simplex tableaux, and final results."""
import tkinter as tk
from typing import Optional

import customtkinter as ctk
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from ui.theme import Theme


class ResultsPanel(ctk.CTkFrame):
    """Tabbed results area (Graphique | Simplexe | Résultats)."""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=Theme.BG_MEDIUM,
            corner_radius=Theme.RADIUS_LG,
            **kwargs,
        )
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._canvas_widget: Optional[FigureCanvasTkAgg] = None
        self._toolbar: Optional[NavigationToolbar2Tk] = None
        self._build()

    # ------------------------------------------------------------------

    def _build(self):
        self._tabs = ctk.CTkTabview(
            self,
            fg_color=Theme.BG_CARD,
            segmented_button_fg_color=Theme.BG_LIGHT,
            segmented_button_selected_color=Theme.ACCENT_BLUE,
            segmented_button_selected_hover_color='#1f6feb',
            segmented_button_unselected_color=Theme.BG_LIGHT,
            segmented_button_unselected_hover_color=Theme.BG_MEDIUM,
            text_color=Theme.TEXT_PRIMARY,
            corner_radius=Theme.RADIUS_LG,
        )
        self._tabs.grid(row=0, column=0, sticky='nsew', padx=10, pady=10)

        for name in ('📈  Graphique', '📊  Simplexe', '✅  Résultats'):
            self._tabs.add(name)

        for tab_name in ('📈  Graphique', '📊  Simplexe', '✅  Résultats'):
            frame = self._tabs.tab(tab_name)
            frame.grid_rowconfigure(0, weight=1)
            frame.grid_columnconfigure(0, weight=1)

        # ---- Graphique tab ----
        self._graph_container = ctk.CTkFrame(
            self._tabs.tab('📈  Graphique'),
            fg_color=Theme.BG_DARK, corner_radius=Theme.RADIUS_MD,
        )
        self._graph_container.grid(row=0, column=0, sticky='nsew', padx=6, pady=6)
        self._graph_container.grid_rowconfigure(1, weight=1)
        self._graph_container.grid_columnconfigure(0, weight=1)

        self._graph_placeholder = ctk.CTkLabel(
            self._graph_container,
            text='Résolvez un problème à 2 variables pour\nafficher la résolution graphique.',
            font=Theme.FONT_BODY, text_color=Theme.TEXT_MUTED,
        )
        self._graph_placeholder.grid(row=0, column=0, padx=20, pady=60)

        # ---- Simplexe tab ----
        self._simplex_scroll = ctk.CTkScrollableFrame(
            self._tabs.tab('📊  Simplexe'),
            fg_color=Theme.BG_DARK, corner_radius=Theme.RADIUS_MD,
        )
        self._simplex_scroll.grid(row=0, column=0, sticky='nsew', padx=6, pady=6)
        self._simplex_scroll.grid_columnconfigure(0, weight=1)

        self._simplex_placeholder = ctk.CTkLabel(
            self._simplex_scroll,
            text='Les tableaux du simplexe s\'afficheront ici.',
            font=Theme.FONT_BODY, text_color=Theme.TEXT_MUTED,
        )
        self._simplex_placeholder.grid(row=0, column=0, pady=60)

        # ---- Résultats tab ----
        self._results_scroll = ctk.CTkScrollableFrame(
            self._tabs.tab('✅  Résultats'),
            fg_color=Theme.BG_DARK, corner_radius=Theme.RADIUS_MD,
        )
        self._results_scroll.grid(row=0, column=0, sticky='nsew', padx=6, pady=6)
        self._results_scroll.grid_columnconfigure(0, weight=1)

        self._results_placeholder = ctk.CTkLabel(
            self._results_scroll,
            text='Les résultats finaux s\'afficheront ici.',
            font=Theme.FONT_BODY, text_color=Theme.TEXT_MUTED,
        )
        self._results_placeholder.grid(row=0, column=0, pady=60)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def display_results(self, problem: dict, result, figure: Optional[Figure] = None):
        self._show_simplex(result)
        self._show_final_results(problem, result)
        if figure is not None:
            self._show_graph(figure)
        else:
            self._clear_graph()

    # ------------------------------------------------------------------
    # Graph tab
    # ------------------------------------------------------------------

    def _show_graph(self, figure: Figure):
        self._clear_graph()

        self._canvas_widget = FigureCanvasTkAgg(
            figure, master=self._graph_container
        )
        self._canvas_widget.draw()

        toolbar_frame = ctk.CTkFrame(
            self._graph_container, fg_color=Theme.BG_LIGHT, height=32,
            corner_radius=0,
        )
        toolbar_frame.grid(row=0, column=0, sticky='ew')

        self._toolbar = NavigationToolbar2Tk(
            self._canvas_widget, toolbar_frame, pack_toolbar=False
        )
        self._toolbar.update()
        self._toolbar.pack(side='left', fill='x')

        widget = self._canvas_widget.get_tk_widget()
        widget.grid(row=1, column=0, sticky='nsew')

    def _clear_graph(self):
        if self._canvas_widget:
            self._canvas_widget.get_tk_widget().grid_forget()
            self._canvas_widget = None
        if self._toolbar:
            self._toolbar.destroy()
            self._toolbar = None
        self._graph_placeholder.grid(row=0, column=0, padx=20, pady=60)

    # ------------------------------------------------------------------
    # Simplex tab
    # ------------------------------------------------------------------

    def _show_simplex(self, result):
        for widget in self._simplex_scroll.winfo_children():
            widget.destroy()

        if not result.iterations:
            ctk.CTkLabel(
                self._simplex_scroll,
                text='Aucune itération disponible.',
                font=Theme.FONT_BODY, text_color=Theme.TEXT_MUTED,
            ).grid(row=0, column=0, pady=40)
            return

        row_idx = 0
        for snap in result.iterations:
            row_idx = self._render_tableau(snap, row_idx)
            row_idx += 1   # spacing

    def _render_tableau(self, snap: dict, start_row: int) -> int:
        it = snap['iteration']
        tab = snap['tableau']
        names = snap['all_var_names']
        basis_n = snap['basis_names']
        m_rows = tab.shape[0] - 1

        # ---- Header card ----
        if it == 0:
            header_text = '◆  Tableau Initial'
            header_color = Theme.ACCENT_BLUE
        else:
            header_text = (
                f'◆  Itération {it}   │   '
                f'Entrante : {snap["entering"]}   │   '
                f'Sortante : {snap["leaving"]}   │   '
                f'Pivot : {snap["pivot"]:.4f}'
            )
            header_color = Theme.ACCENT_GREEN

        header_card = ctk.CTkFrame(
            self._simplex_scroll,
            fg_color=Theme.BG_LIGHT, corner_radius=Theme.RADIUS_SM,
            border_color=header_color, border_width=1,
        )
        header_card.grid(
            row=start_row, column=0, sticky='ew',
            padx=8, pady=(8, 2),
        )
        ctk.CTkLabel(
            header_card, text=header_text,
            font=Theme.FONT_MONO, text_color=header_color,
            anchor='w',
        ).pack(padx=10, pady=6, anchor='w')

        start_row += 1

        # ---- Table grid ----
        table_frame = ctk.CTkFrame(
            self._simplex_scroll,
            fg_color=Theme.BG_CARD, corner_radius=Theme.RADIUS_SM,
        )
        table_frame.grid(row=start_row, column=0, sticky='ew', padx=8, pady=(0, 2))

        col_labels = ['Base'] + names + ['RHS']
        n_cols = len(col_labels)

        # Column headers
        for c, label in enumerate(col_labels):
            bg = Theme.ACCENT_BLUE if c == 0 else (
                Theme.ACCENT_ORANGE if c == n_cols - 1 else Theme.BG_LIGHT
            )
            cell = ctk.CTkFrame(
                table_frame, fg_color=bg,
                corner_radius=0,
                border_color=Theme.BORDER, border_width=1,
            )
            cell.grid(row=0, column=c, sticky='nsew', ipadx=1, ipady=1)
            ctk.CTkLabel(
                cell, text=label,
                font=Theme.FONT_MONO_SM, text_color=Theme.TEXT_PRIMARY,
                width=52,
            ).pack(padx=4, pady=3)

        # Constraint rows
        entering_idx = (
            names.index(snap['entering']) + 1
            if snap.get('entering') and snap['entering'] in names else -1
        )

        for r in range(m_rows):
            row_bg = Theme.BG_CARD if r % 2 == 0 else Theme.BG_LIGHT
            for c in range(n_cols):
                if c == 0:
                    text = basis_n[r]
                    fg = Theme.BG_MEDIUM
                    tc = Theme.ACCENT_PURPLE
                elif c == n_cols - 1:
                    val = tab[r, -1]
                    text = f'{val:.4f}'
                    fg = Theme.BG_MEDIUM
                    tc = Theme.ACCENT_ORANGE
                else:
                    val = tab[r, c - 1]
                    text = f'{val:.4f}'
                    fg = row_bg
                    tc = Theme.TEXT_PRIMARY
                    # Highlight entering column
                    if c == entering_idx and snap.get('entering'):
                        fg = '#1c2c1c'
                        tc = Theme.ACCENT_GREEN

                cell = ctk.CTkFrame(
                    table_frame, fg_color=fg,
                    corner_radius=0,
                    border_color=Theme.BORDER, border_width=1,
                )
                cell.grid(row=r + 1, column=c, sticky='nsew', ipadx=1, ipady=1)
                ctk.CTkLabel(
                    cell, text=text,
                    font=Theme.FONT_MONO_SM, text_color=tc, width=52,
                ).pack(padx=4, pady=2)

        # Objective row
        for c in range(n_cols):
            if c == 0:
                text = 'Z'
                fg = Theme.ACCENT_PURPLE
                tc = '#ffffff'
            elif c == n_cols - 1:
                val = tab[-1, -1]
                text = f'{val:.4f}'
                fg = '#2d2500'
                tc = Theme.ACCENT_ORANGE
            else:
                val = tab[-1, c - 1]
                text = f'{val:.4f}'
                fg = '#1a1a2e'
                tc = Theme.TEXT_PRIMARY

            cell = ctk.CTkFrame(
                table_frame, fg_color=fg,
                corner_radius=0,
                border_color=Theme.BORDER, border_width=1,
            )
            cell.grid(row=m_rows + 1, column=c, sticky='nsew', ipadx=1, ipady=1)
            ctk.CTkLabel(
                cell, text=text,
                font=Theme.FONT_MONO_SM, text_color=tc, width=52,
            ).pack(padx=4, pady=2)

        return start_row

    # ------------------------------------------------------------------
    # Results tab
    # ------------------------------------------------------------------

    def _show_final_results(self, problem: dict, result):
        for widget in self._results_scroll.winfo_children():
            widget.destroy()

        row = 0

        # Status banner
        if result.status == 'optimal':
            banner_color = Theme.ACCENT_GREEN
            banner_text  = '✓  Solution Optimale Trouvée'
        elif result.status == 'unbounded':
            banner_color = Theme.ACCENT_ORANGE
            banner_text  = '⚠  Problème Non Borné'
        else:
            banner_color = Theme.ACCENT_RED
            banner_text  = '✗  Erreur de Résolution'

        banner = ctk.CTkFrame(
            self._results_scroll,
            fg_color=banner_color, corner_radius=Theme.RADIUS_MD, height=50,
        )
        banner.grid(row=row, column=0, sticky='ew', padx=10, pady=(10, 6))
        ctk.CTkLabel(
            banner, text=banner_text,
            font=Theme.FONT_HEADING, text_color='#ffffff',
        ).pack(expand=True, fill='both', padx=16, pady=12)
        row += 1

        # Message
        if result.message:
            msg_card = Theme.card(self._results_scroll)
            msg_card.grid(row=row, column=0, sticky='ew', padx=10, pady=4)
            ctk.CTkLabel(
                msg_card, text=result.message,
                font=Theme.FONT_BODY, text_color=Theme.TEXT_SECONDARY,
                wraplength=520, justify='left',
            ).pack(padx=14, pady=10, anchor='w')
            row += 1

        if result.status != 'optimal':
            return

        # Optimal value
        val_card = Theme.card(self._results_scroll)
        val_card.grid(row=row, column=0, sticky='ew', padx=10, pady=4)
        val_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            val_card, text='Valeur Optimale',
            font=Theme.FONT_HEADING, text_color=Theme.TEXT_SECONDARY,
        ).grid(row=0, column=0, padx=14, pady=(10, 2), sticky='w')

        ctk.CTkLabel(
            val_card,
            text=f'Z* = {result.optimal_value:.6g}',
            font=ctk.CTkFont(family='Consolas', size=22, weight='bold'),
            text_color=Theme.ACCENT_ORANGE,
        ).grid(row=1, column=0, padx=14, pady=(0, 10), sticky='w')
        row += 1

        # Solution values
        sol_card = Theme.card(self._results_scroll)
        sol_card.grid(row=row, column=0, sticky='ew', padx=10, pady=4)
        sol_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            sol_card, text='Solution Optimale',
            font=Theme.FONT_HEADING, text_color=Theme.TEXT_SECONDARY,
        ).grid(row=0, column=0, padx=14, pady=(10, 6), sticky='w')

        for i, (vn, val) in enumerate(zip(result.var_names, result.optimal_solution)):
            row_frame = ctk.CTkFrame(sol_card, fg_color=Theme.BG_LIGHT,
                                     corner_radius=Theme.RADIUS_SM)
            row_frame.grid(row=i + 1, column=0, sticky='ew', padx=10, pady=2)
            row_frame.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                row_frame, text=f'  {vn}',
                font=Theme.FONT_MONO, text_color=Theme.ACCENT_BLUE, width=60,
            ).grid(row=0, column=0, padx=8, pady=6, sticky='w')

            ctk.CTkLabel(
                row_frame, text='=',
                font=Theme.FONT_MONO, text_color=Theme.TEXT_MUTED,
            ).grid(row=0, column=1, pady=6)

            ctk.CTkLabel(
                row_frame,
                text=f'{val:.6g}',
                font=ctk.CTkFont(family='Consolas', size=13, weight='bold'),
                text_color=Theme.TEXT_PRIMARY,
            ).grid(row=0, column=2, padx=12, pady=6, sticky='e')

        row += 1

        # Problem summary
        row += 1
        summary_card = Theme.card(self._results_scroll)
        summary_card.grid(row=row, column=0, sticky='ew', padx=10, pady=4)
        summary_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            summary_card, text='Résumé du Problème',
            font=Theme.FONT_HEADING, text_color=Theme.TEXT_SECONDARY,
        ).grid(row=0, column=0, padx=14, pady=(10, 4), sticky='w')

        ot  = 'Maximisation' if problem['obj_type'] == 'max' else 'Minimisation'
        nv  = problem['n_vars']
        nc  = len(problem['A'])
        nit = len(result.iterations) - 1

        for label, value in [
            ('Type', ot),
            ('Variables', str(nv)),
            ('Contraintes', str(nc)),
            ('Itérations', str(nit)),
        ]:
            r_frame = ctk.CTkFrame(summary_card, fg_color='transparent')
            r_frame.grid(row=summary_card.grid_size()[1], column=0,
                         sticky='ew', padx=14, pady=1)
            r_frame.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(
                r_frame, text=label + ' :',
                font=Theme.FONT_BODY, text_color=Theme.TEXT_MUTED, width=110,
            ).grid(row=0, column=0, sticky='w')
            ctk.CTkLabel(
                r_frame, text=value,
                font=Theme.FONT_BODY, text_color=Theme.TEXT_PRIMARY,
            ).grid(row=0, column=1, sticky='w')

        ctk.CTkFrame(summary_card, height=8, fg_color='transparent').grid(
            row=99, column=0)

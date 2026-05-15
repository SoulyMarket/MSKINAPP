"""Right panel: graph, simplex (tk.Text coloured), results metrics."""
import tkinter as tk
from typing import Optional

import customtkinter as ctk
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from ui.theme import Theme

# ── colour map for tk.Text simplex display ───────────────────────────────
_T = {
    'bg':        '#09091f',
    'header0':   '#8b5cf6',   # initial tableau label
    'headerN':   '#10b981',   # iteration label
    'info':      '#7c7cb8',   # sub-info line
    'sep':       '#252558',   # separator chars
    'col_h':     '#7c7cb8',   # column header text
    'col_h_rhs': '#d97706',   # RHS column header
    'basis':     '#8b5cf6',   # basic-variable name
    'val':       '#ede9fe',   # regular value
    'enter':     '#10b981',   # entering column value
    'rhs':       '#d97706',   # RHS value
    'z_base':    '#8b5cf6',   # Z label
    'z_val':     '#ede9fe',   # Z row value
    'z_rhs':     '#f59e0b',   # Z RHS
}


class ResultsPanel(ctk.CTkFrame):
    """Tabbed display: Graphique · Simplexe · Résultats."""

    def __init__(self, master, **kw):
        super().__init__(
            master,
            fg_color=Theme.BG_PANEL,
            corner_radius=Theme.R_LG,
            **kw,
        )
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._canvas_ref: Optional[FigureCanvasTkAgg] = None
        self._toolbar_ref: Optional[NavigationToolbar2Tk] = None
        self._build()

    # ── Build ────────────────────────────────────────────────────────────

    def _build(self) -> None:
        self._tabs = ctk.CTkTabview(
            self,
            fg_color=Theme.BG_CARD,
            segmented_button_fg_color=Theme.BG_RAISED,
            segmented_button_selected_color=Theme.VIOLET,
            segmented_button_selected_hover_color=Theme.VIOLET_LT,
            segmented_button_unselected_color=Theme.BG_RAISED,
            segmented_button_unselected_hover_color=Theme.BG_HOVER,
            text_color=Theme.TEXT_1,
            corner_radius=Theme.R_LG,
        )
        self._tabs.grid(row=0, column=0, sticky='nsew', padx=10, pady=10)

        for name in ('Graphe', 'Tableau', 'Solution'):
            tab = self._tabs.add(name)
            tab.grid_rowconfigure(0, weight=1)
            tab.grid_columnconfigure(0, weight=1)

        self._build_graph_tab()
        self._build_simplex_tab()
        self._build_results_tab()

    # ── Graph tab ────────────────────────────────────────────────────────

    def _build_graph_tab(self) -> None:
        tab = self._tabs.tab('Graphe')

        self._graph_outer = ctk.CTkFrame(
            tab, fg_color=Theme.BG_BASE,
            border_color=Theme.BORDER, border_width=1,
            corner_radius=Theme.R_MD,
        )
        self._graph_outer.grid(row=0, column=0, sticky='nsew', padx=6, pady=6)
        self._graph_outer.grid_rowconfigure(1, weight=1)
        self._graph_outer.grid_columnconfigure(0, weight=1)

        self._graph_ph = ctk.CTkLabel(
            self._graph_outer,
            text='Résolvez un problème à 2 variables\npour afficher la résolution graphique.',
            font=Theme.FONT_SMALL, text_color=Theme.TEXT_3,
        )
        self._graph_ph.grid(row=0, column=0, pady=60)

    # ── Simplex tab ──────────────────────────────────────────────────────

    def _build_simplex_tab(self) -> None:
        tab = self._tabs.tab('Tableau')

        container = ctk.CTkFrame(
            tab, fg_color=Theme.BG_BASE,
            border_color=Theme.BORDER, border_width=1,
            corner_radius=Theme.R_MD,
        )
        container.grid(row=0, column=0, sticky='nsew', padx=6, pady=6)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # Native tk.Text for tag-based colouring
        self._simplex_text = tk.Text(
            container,
            bg=_T['bg'],
            fg=_T['val'],
            font=('Consolas', 10),
            relief='flat',
            bd=0,
            padx=16,
            pady=12,
            wrap='none',
            state='disabled',
            cursor='arrow',
            selectbackground=Theme.BG_HOVER,
            inactiveselectbackground=Theme.BG_HOVER,
        )

        vsb = ctk.CTkScrollbar(container, command=self._simplex_text.yview,
                               fg_color=Theme.BG_CARD, button_color=Theme.BORDER_LIT)
        hsb = ctk.CTkScrollbar(container, orientation='horizontal',
                               command=self._simplex_text.xview,
                               fg_color=Theme.BG_CARD, button_color=Theme.BORDER_LIT)

        self._simplex_text.configure(
            yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        self._simplex_text.grid(row=0, column=0, sticky='nsew')

        self._configure_text_tags()

    def _configure_text_tags(self) -> None:
        t = self._simplex_text
        t.tag_configure('header0',   foreground=_T['header0'],
                        font=('Consolas', 11, 'bold'))
        t.tag_configure('headerN',   foreground=_T['headerN'],
                        font=('Consolas', 11, 'bold'))
        t.tag_configure('info',      foreground=_T['info'])
        t.tag_configure('sep',       foreground=_T['sep'])
        t.tag_configure('col_h',     foreground=_T['col_h'],
                        background='#141435')
        t.tag_configure('col_h_rhs', foreground=_T['col_h_rhs'],
                        background='#141435')
        t.tag_configure('basis',     foreground=_T['basis'],
                        font=('Consolas', 10, 'bold'))
        t.tag_configure('val',       foreground=_T['val'])
        t.tag_configure('enter',     foreground=_T['enter'],
                        background='#0d2a1a')
        t.tag_configure('rhs',       foreground=_T['rhs'])
        t.tag_configure('z_base',    foreground=_T['z_base'],
                        font=('Consolas', 10, 'bold'),
                        background='#1a1a42')
        t.tag_configure('z_val',     foreground=_T['z_val'],
                        background='#1a1a42')
        t.tag_configure('z_rhs',     foreground=_T['z_rhs'],
                        background='#1a1a42',
                        font=('Consolas', 10, 'bold'))

    # ── Results tab ──────────────────────────────────────────────────────

    def _build_results_tab(self) -> None:
        tab = self._tabs.tab('Solution')

        self._results_scroll = ctk.CTkScrollableFrame(
            tab, fg_color=Theme.BG_BASE,
            corner_radius=Theme.R_MD,
        )
        self._results_scroll.grid(row=0, column=0, sticky='nsew', padx=6, pady=6)
        self._results_scroll.grid_columnconfigure(0, weight=1)

        self._results_ph = ctk.CTkLabel(
            self._results_scroll,
            text='La solution s\'affichera ici après le calcul.',
            font=Theme.FONT_SMALL, text_color=Theme.TEXT_3,
        )
        self._results_ph.grid(row=0, column=0, pady=60)

    # ── Public API ───────────────────────────────────────────────────────

    def display_results(
        self,
        problem: dict,
        result,
        figure: Optional[Figure] = None,
    ) -> None:
        self._render_simplex(result)
        self._render_results(problem, result)
        if figure is not None:
            self._show_graph(figure)
        else:
            self._clear_graph()

    # ── Graph rendering ──────────────────────────────────────────────────

    def _show_graph(self, figure: Figure) -> None:
        self._clear_graph()
        self._graph_ph.grid_remove()

        toolbar_bar = ctk.CTkFrame(
            self._graph_outer, fg_color=Theme.BG_RAISED, height=30, corner_radius=0,
        )
        toolbar_bar.grid(row=0, column=0, sticky='ew')

        self._canvas_ref = FigureCanvasTkAgg(figure, master=self._graph_outer)
        self._canvas_ref.draw()

        self._toolbar_ref = NavigationToolbar2Tk(
            self._canvas_ref, toolbar_bar, pack_toolbar=False,
        )
        self._toolbar_ref.config(background=Theme.BG_RAISED)
        for w in self._toolbar_ref.winfo_children():
            try:
                w.config(background=Theme.BG_RAISED)
            except Exception:
                pass
        self._toolbar_ref.update()
        self._toolbar_ref.pack(side='left', fill='x')

        self._canvas_ref.get_tk_widget().grid(row=1, column=0, sticky='nsew')

    def _clear_graph(self) -> None:
        if self._canvas_ref:
            self._canvas_ref.get_tk_widget().destroy()
            self._canvas_ref = None
        if self._toolbar_ref:
            self._toolbar_ref.destroy()
            self._toolbar_ref = None
        self._graph_ph.grid(row=0, column=0, pady=80)

    # ── Simplex rendering ────────────────────────────────────────────────

    def _render_simplex(self, result) -> None:
        t = self._simplex_text
        t.configure(state='normal')
        t.delete('1.0', 'end')

        if not result.iterations:
            t.insert('end', '  Aucune itération disponible.\n', 'info')
            t.configure(state='disabled')
            return

        for snap in result.iterations:
            self._insert_tableau(snap)
            t.insert('end', '\n')

        t.configure(state='disabled')

    def _insert_tableau(self, snap: dict) -> None:
        t  = self._simplex_text
        it = snap['iteration']

        names   = snap['all_var_names']
        basis_n = snap['basis_names']
        tab     = snap['tableau']
        m_rows  = tab.shape[0] - 1

        entering     = snap.get('entering')
        entering_idx = names.index(entering) if entering and entering in names else -1

        # Column widths
        W_BASE = 8
        W_VAL  = 9

        sep_width = W_BASE + 2 + (W_VAL + 3) * (len(names) + 1) + 2
        sep_line  = '─' * sep_width + '\n'

        # ── Header ───────────────────────────────────────────────────────
        if it == 0:
            t.insert('end', f'  ◆  TABLEAU INITIAL\n', 'header0')
        else:
            t.insert('end',
                     f'  ◆  ITÉRATION {it}\n', 'headerN')
            t.insert('end',
                     f'     ↳  Entrante : {snap["entering"]:<6}'
                     f'  Sortante : {snap["leaving"]:<6}'
                     f'  Pivot : {snap["pivot"]:.4f}\n', 'info')

        t.insert('end', '  ' + sep_line, 'sep')

        # ── Column header row ─────────────────────────────────────────────
        t.insert('end', f"  {'Base':>{W_BASE}}", 'col_h')
        for name in names:
            t.insert('end', f"  │  {name:>{W_VAL-1}}", 'col_h')
        t.insert('end', f"  │  {'RHS':>{W_VAL-1}}\n", 'col_h_rhs')
        t.insert('end', '  ' + sep_line, 'sep')

        # ── Constraint rows ───────────────────────────────────────────────
        for r in range(m_rows):
            t.insert('end', f"  {basis_n[r]:>{W_BASE}}", 'basis')
            for c_idx in range(len(names)):
                val = tab[r, c_idx]
                tag = 'enter' if c_idx == entering_idx else 'val'
                t.insert('end', f"  │  {val:>{W_VAL-1}.3f}", tag)
            t.insert('end', f"  │  {tab[r, -1]:>{W_VAL-1}.3f}\n", 'rhs')

        # ── Z row ─────────────────────────────────────────────────────────
        t.insert('end', '  ' + sep_line, 'sep')
        t.insert('end', f"  {'Z':>{W_BASE}}", 'z_base')
        for c_idx in range(len(names)):
            t.insert('end', f"  │  {tab[-1, c_idx]:>{W_VAL-1}.3f}", 'z_val')
        t.insert('end', f"  │  {tab[-1, -1]:>{W_VAL-1}.3f}\n", 'z_rhs')

    # ── Results rendering ────────────────────────────────────────────────

    def _render_results(self, problem: dict, result) -> None:
        for w in self._results_scroll.winfo_children():
            w.destroy()

        row = 0

        # ── Status banner ─────────────────────────────────────────────────
        if result.status == 'optimal':
            banner_bg   = Theme.GREEN
            banner_text = 'Solution optimale trouvée'
        elif result.status == 'unbounded':
            banner_bg   = Theme.AMBER
            banner_text = 'Problème non borné'
        else:
            banner_bg   = Theme.RED
            banner_text = 'Échec de résolution'

        banner = ctk.CTkFrame(
            self._results_scroll, fg_color=banner_bg,
            corner_radius=Theme.R_MD, height=52,
        )
        banner.grid(row=row, column=0, sticky='ew', padx=10, pady=(10, 6))
        ctk.CTkLabel(
            banner, text=banner_text,
            font=ctk.CTkFont(family='Segoe UI', size=13, weight='bold'),
            text_color='#ffffff',
        ).pack(expand=True, fill='both', padx=18, pady=14)
        row += 1

        # ── Message card ──────────────────────────────────────────────────
        if result.message:
            mc = self._card(row)
            row += 1
            ctk.CTkLabel(
                mc, text=result.message,
                font=Theme.FONT_BODY, text_color=Theme.TEXT_2,
                wraplength=560, justify='left', anchor='w',
            ).pack(padx=16, pady=12, anchor='w')

        if result.status != 'optimal':
            return

        # ── Two-column metric row ─────────────────────────────────────────
        metric_row = ctk.CTkFrame(
            self._results_scroll, fg_color='transparent',
        )
        metric_row.grid(row=row, column=0, sticky='ew', padx=10, pady=4)
        metric_row.grid_columnconfigure((0, 1), weight=1)
        row += 1

        # Left card: optimal value
        opt_card = ctk.CTkFrame(
            metric_row,
            fg_color=Theme.BG_CARD,
            border_color=Theme.AMBER, border_width=1,
            corner_radius=Theme.R_MD,
        )
        opt_card.grid(row=0, column=0, sticky='nsew', padx=(0, 4))

        ctk.CTkLabel(
            opt_card, text='VALEUR OPTIMALE',
            font=Theme.FONT_HEADING, text_color=Theme.TEXT_3,
        ).pack(anchor='w', padx=16, pady=(14, 2))

        ctk.CTkLabel(
            opt_card,
            text=f'Z* = {result.optimal_value:.6g}',
            font=ctk.CTkFont(family='Consolas', size=24, weight='bold'),
            text_color=Theme.AMBER_LT,
        ).pack(anchor='w', padx=16, pady=(0, 16))

        # Right card: variable values
        sol_card = ctk.CTkFrame(
            metric_row,
            fg_color=Theme.BG_CARD,
            border_color=Theme.VIOLET, border_width=1,
            corner_radius=Theme.R_MD,
        )
        sol_card.grid(row=0, column=1, sticky='nsew', padx=(4, 0))
        sol_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            sol_card, text='SOLUTION OPTIMALE',
            font=Theme.FONT_HEADING, text_color=Theme.TEXT_3,
        ).grid(row=0, column=0, sticky='w', padx=16, pady=(14, 6))

        for i, (vn, val) in enumerate(zip(result.var_names, result.optimal_solution)):
            rf = ctk.CTkFrame(sol_card, fg_color=Theme.BG_RAISED, corner_radius=Theme.R_SM)
            rf.grid(row=i + 1, column=0, sticky='ew', padx=10, pady=2)
            rf.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(
                rf, text=f'  {vn}',
                font=Theme.FONT_MONO,
                text_color=Theme.VIOLET_LT, width=54,
            ).grid(row=0, column=0, padx=6, pady=7, sticky='w')

            ctk.CTkLabel(
                rf, text='=', font=Theme.FONT_MONO, text_color=Theme.TEXT_3,
            ).grid(row=0, column=1, pady=7)

            ctk.CTkLabel(
                rf, text=f'{val:.6g}',
                font=ctk.CTkFont(family='Consolas', size=12, weight='bold'),
                text_color=Theme.TEXT_1,
            ).grid(row=0, column=2, padx=12, pady=7, sticky='e')

        ctk.CTkFrame(sol_card, height=8, fg_color='transparent').grid(
            row=99, column=0)

        # ── Summary card ──────────────────────────────────────────────────
        sum_card = self._card(row)
        row += 1
        sum_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            sum_card, text='DÉTAILS',
            font=Theme.FONT_HEADING, text_color=Theme.TEXT_3,
        ).grid(row=0, column=0, sticky='w', padx=16, pady=(14, 6))

        fields = [
            ('Type',        'Maximisation' if problem['obj_type'] == 'max' else 'Minimisation'),
            ('Variables',   str(problem['n_vars'])),
            ('Contraintes', str(len(problem['A']))),
            ('Itérations',  str(len(result.iterations) - 1)),
        ]
        for i, (lbl, val) in enumerate(fields):
            rf = ctk.CTkFrame(sum_card, fg_color='transparent')
            rf.grid(row=i + 1, column=0, sticky='ew', padx=16, pady=2)
            rf.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(
                rf, text=lbl + ' :',
                font=Theme.FONT_BODY, text_color=Theme.TEXT_3, width=100,
            ).grid(row=0, column=0, sticky='w')
            ctk.CTkLabel(
                rf, text=val,
                font=ctk.CTkFont(family='Segoe UI', size=12, weight='bold'),
                text_color=Theme.TEXT_1,
            ).grid(row=0, column=1, sticky='w')

        ctk.CTkFrame(sum_card, height=10, fg_color='transparent').grid(
            row=99, column=0)

    # ── Helper ───────────────────────────────────────────────────────────

    def _card(self, row: int) -> ctk.CTkFrame:
        card = ctk.CTkFrame(
            self._results_scroll,
            fg_color=Theme.BG_CARD,
            border_color=Theme.BORDER, border_width=1,
            corner_radius=Theme.R_MD,
        )
        card.grid(row=row, column=0, sticky='ew', padx=10, pady=4)
        card.grid_columnconfigure(0, weight=1)
        return card

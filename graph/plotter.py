"""Matplotlib figure for 2-variable LP — Nebula Dark colour scheme."""
import itertools
from typing import List, Optional, Tuple

import numpy as np
import matplotlib.patches as mpatches
from matplotlib.figure import Figure
from matplotlib.patches import Polygon as MplPolygon

# ── Nebula palette (matches the UI theme) ────────────────────────────────
_BG      = '#09091f'
_PANEL   = '#141435'
_GRID    = '#1a1a42'
_TEXT    = '#c4c4e0'
_AXES    = '#38385a'
_FEASIBLE       = '#7c3aed'
_FEASIBLE_EDGE  = '#8b5cf6'
_OPTIMAL        = '#f59e0b'
_VERTEX         = '#ede9fe'

_CONSTRAINT_COLORS = [
    '#ef4444',   # red
    '#3b82f6',   # blue
    '#10b981',   # emerald
    '#f59e0b',   # amber
    '#8b5cf6',   # violet
    '#06b6d4',   # cyan
    '#f97316',   # orange
    '#ec4899',   # pink
]


class GraphPlotter:
    """Produces a Matplotlib Figure for 2-variable LP problems."""

    def create_figure(
        self,
        c: List[float],
        A: List[List[float]],
        b: List[float],
        var_names: List[str],
        optimal_point: Optional[np.ndarray] = None,
        optimal_value: Optional[float] = None,
        obj_type: str = 'max',
    ) -> Figure:
        c_arr = np.array(c, dtype=float)
        A_arr = np.array(A, dtype=float)
        b_arr = np.array(b, dtype=float)
        m     = len(b_arr)

        x_max, y_max = self._bounds(A_arr, b_arr)
        vertices     = self._feasible_vertices(A_arr, b_arr, x_max, y_max)

        # ── Figure & axes ────────────────────────────────────────────────
        fig = Figure(figsize=(9, 7), dpi=100, facecolor=_BG)
        ax  = fig.add_subplot(111, facecolor=_BG)

        for spine in ax.spines.values():
            spine.set_color(_AXES)
        ax.tick_params(colors=_TEXT, labelsize=9)
        ax.grid(True, color=_GRID, linewidth=0.7, alpha=1.0, zorder=0)
        ax.set_axisbelow(True)

        x_lim = x_max * 1.15
        y_lim = y_max * 1.15
        ax.set_xlim(-0.3, x_lim)
        ax.set_ylim(-0.3, y_lim)

        # ── Feasible region ──────────────────────────────────────────────
        if len(vertices) >= 3:
            hull = self._ccw_sort(np.array(vertices))
            if hull is not None:
                poly = MplPolygon(
                    hull, closed=True,
                    facecolor=_FEASIBLE, alpha=0.14,
                    edgecolor=_FEASIBLE_EDGE, linewidth=1.5, linestyle='--',
                    label='Région réalisable', zorder=1,
                )
                ax.add_patch(poly)

        # ── Constraint lines ─────────────────────────────────────────────
        x_plot = np.linspace(0, x_lim, 600)
        legend_handles = []

        for i in range(m):
            color = _CONSTRAINT_COLORS[i % len(_CONSTRAINT_COLORS)]
            a1, a2 = A_arr[i, 0], A_arr[i, 1]
            bi = b_arr[i]
            label = f'C{i+1} : {self._fmt_cstr(A_arr[i], bi)}'

            if abs(a2) > 1e-10:
                y_line = (bi - a1 * x_plot) / a2
                mask = (y_line >= -0.5) & (y_line <= y_lim * 1.2)
                if mask.any():
                    (ln,) = ax.plot(x_plot[mask], y_line[mask],
                                    color=color, linewidth=2,
                                    label=label, zorder=3)
                    legend_handles.append(ln)
            elif abs(a1) > 1e-10:
                xv = bi / a1
                if -0.5 <= xv <= x_lim * 1.2:
                    ln = ax.axvline(xv, color=color, linewidth=2,
                                    label=label, zorder=3)
                    legend_handles.append(ln)

        # ── Iso-Z* line (objective isocurve at optimal value) ────────────
        if (optimal_value is not None
                and len(c_arr) >= 2
                and abs(c_arr[1]) > 1e-10):
            y_iso = (optimal_value - c_arr[0] * x_plot) / c_arr[1]
            mask  = (y_iso >= -0.5) & (y_iso <= y_lim * 1.2)
            if mask.any():
                (iso_ln,) = ax.plot(
                    x_plot[mask], y_iso[mask],
                    color=_OPTIMAL, linewidth=1.8, linestyle=':',
                    alpha=0.75, label=f'Z = {optimal_value:.4g}', zorder=4,
                )
                legend_handles.append(iso_ln)

        # ── Axis lines ───────────────────────────────────────────────────
        ax.axhline(0, color=_AXES, linewidth=1.2, zorder=2)
        ax.axvline(0, color=_AXES, linewidth=1.2, zorder=2)

        # ── Vertices ─────────────────────────────────────────────────────
        for v in vertices:
            ax.plot(v[0], v[1], 'o', color=_VERTEX, markersize=6,
                    markeredgecolor=_FEASIBLE_EDGE, markeredgewidth=1.2, zorder=5)
            ax.annotate(
                f'({v[0]:.3g}, {v[1]:.3g})',
                xy=(v[0], v[1]),
                xytext=(8, 5), textcoords='offset points',
                fontsize=7.5, color=_TEXT,
                bbox=dict(boxstyle='round,pad=0.25',
                          facecolor=_PANEL, alpha=0.9, edgecolor='none'),
                zorder=6,
            )

        # ── Optimal point ────────────────────────────────────────────────
        if optimal_point is not None and len(optimal_point) >= 2:
            ox, oy = float(optimal_point[0]), float(optimal_point[1])
            ax.plot(ox, oy, '*', color=_OPTIMAL, markersize=22, zorder=10,
                    markeredgecolor='#ffffff', markeredgewidth=0.5,
                    label=f'Optimal  Z = {optimal_value:.4g}')
            ax.annotate(
                f'  Optimal\n  ({ox:.4g}, {oy:.4g})\n  Z = {optimal_value:.4g}',
                xy=(ox, oy),
                xytext=(16, 10), textcoords='offset points',
                fontsize=9, color=_OPTIMAL, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.45',
                          facecolor=_PANEL,
                          edgecolor=_OPTIMAL, alpha=0.95),
                zorder=11,
            )

        # ── Labels & legend ──────────────────────────────────────────────
        xn = var_names[0] if var_names else 'x₁'
        yn = var_names[1] if len(var_names) > 1 else 'x₂'
        ax.set_xlabel(xn, fontsize=12, color=_TEXT, labelpad=8)
        ax.set_ylabel(yn, fontsize=12, color=_TEXT, labelpad=8)
        ax.set_title('Résolution Graphique', fontsize=14, color=_TEXT,
                     fontweight='bold', pad=14)

        if legend_handles:
            feasible_patch = mpatches.Patch(
                facecolor=_FEASIBLE, alpha=0.3, label='Région réalisable',
            )
            ax.legend(
                handles=legend_handles + [feasible_patch],
                loc='upper right',
                facecolor=_PANEL,
                edgecolor='#252558',
                labelcolor=_TEXT,
                fontsize=8.5,
            )

        fig.tight_layout(pad=1.5)
        return fig

    # ── Private helpers ──────────────────────────────────────────────────

    def _bounds(self, A: np.ndarray, b: np.ndarray) -> Tuple[float, float]:
        x_max = y_max = 20.0
        for i in range(len(b)):
            if abs(A[i, 0]) > 1e-10:
                x_max = max(x_max, b[i] / A[i, 0] * 1.6)
            if abs(A[i, 1]) > 1e-10:
                y_max = max(y_max, b[i] / A[i, 1] * 1.6)
        return max(x_max, 5.0), max(y_max, 5.0)

    def _feasible_vertices(
        self, A: np.ndarray, b: np.ndarray, x_max: float, y_max: float,
    ) -> List[np.ndarray]:
        A_aug = np.vstack([A, [-1.0, 0.0], [0.0, -1.0]])
        b_aug = np.hstack([b, [0.0, 0.0]])
        vertices: List[np.ndarray] = []

        for i, j in itertools.combinations(range(len(b_aug)), 2):
            Asys = np.array([A_aug[i], A_aug[j]])
            bsys = np.array([b_aug[i], b_aug[j]])
            try:
                if abs(np.linalg.det(Asys)) < 1e-10:
                    continue
                x = np.linalg.solve(Asys, bsys)
                if (A_aug @ x <= b_aug + 1e-8).all() and (x >= -1e-8).all():
                    x = np.maximum(x, 0.0)
                    if x[0] <= x_max * 1.5 and x[1] <= y_max * 1.5:
                        if not any(np.linalg.norm(x - v) < 1e-6 for v in vertices):
                            vertices.append(x)
            except np.linalg.LinAlgError:
                pass
        return vertices

    @staticmethod
    def _ccw_sort(pts: np.ndarray) -> Optional[np.ndarray]:
        if len(pts) < 3:
            return None
        center = pts.mean(axis=0)
        angles = np.arctan2(pts[:, 1] - center[1], pts[:, 0] - center[0])
        return pts[np.argsort(angles)]

    @staticmethod
    def _fmt_cstr(a: np.ndarray, b: float) -> str:
        parts = []
        for i, ai in enumerate(a):
            if abs(ai) < 1e-10:
                continue
            var = f'x{i + 1}'
            parts.append(var if ai == 1.0 else (f'-{var}' if ai == -1.0 else f'{ai:g}{var}'))
        lhs = ' + '.join(parts).replace('+ -', '- ')
        return f'{lhs} ≤ {b:g}'

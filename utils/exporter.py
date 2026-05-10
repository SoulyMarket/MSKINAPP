"""PDF export using reportlab (falls back to plain text if not installed)."""
import datetime
import io
from typing import List, Optional

from matplotlib.figure import Figure


class Exporter:
    """Exports LP resolution results to a formatted PDF."""

    def export_pdf(
        self,
        filename: str,
        problem: dict,
        result,
        figure: Optional[Figure] = None,
    ) -> bool:
        try:
            return self._export_reportlab(filename, problem, result, figure)
        except ImportError:
            return self._export_fallback_text(filename, problem, result)
        except Exception as exc:
            print(f'Export error: {exc}')
            return False

    # ------------------------------------------------------------------

    def _export_reportlab(self, filename, problem, result, figure) -> bool:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import (
            HRFlowable, Image as RLImage, Paragraph, SimpleDocTemplate,
            Spacer, Table, TableStyle,
        )

        doc = SimpleDocTemplate(
            filename, pagesize=A4,
            leftMargin=2 * cm, rightMargin=2 * cm,
            topMargin=2 * cm, bottomMargin=2 * cm,
        )
        styles = getSampleStyleSheet()

        S_TITLE = ParagraphStyle(
            'LPTitle', parent=styles['Heading1'], fontSize=20,
            spaceAfter=18, alignment=TA_CENTER,
            textColor=colors.HexColor('#1a237e'),
        )
        S_H2 = ParagraphStyle(
            'LPH2', parent=styles['Heading2'], fontSize=13,
            spaceBefore=14, spaceAfter=8,
            textColor=colors.HexColor('#283593'),
        )
        S_BODY = ParagraphStyle(
            'LPBody', parent=styles['Normal'], fontSize=10, spaceAfter=4,
        )
        S_CODE = ParagraphStyle(
            'LPCode', parent=styles['Code'], fontSize=8.5,
            fontName='Courier', spaceAfter=2,
            backColor=colors.HexColor('#f0f4ff'),
        )

        story = []

        story.append(Paragraph('Résolution de Programme Linéaire', S_TITLE))
        story.append(Paragraph(
            f"Généré le {datetime.datetime.now().strftime('%d/%m/%Y à %H:%M')}",
            S_BODY,
        ))
        story.append(HRFlowable(width='100%', thickness=2,
                                color=colors.HexColor('#1a237e')))
        story.append(Spacer(1, 0.4 * cm))

        # Problem formulation
        story.append(Paragraph('Formulation du Problème', S_H2))
        ot = 'Maximiser' if problem['obj_type'] == 'max' else 'Minimiser'
        story.append(Paragraph(
            f"<b>{ot} :</b>  Z = {self._fmt_obj(problem)}", S_BODY
        ))
        story.append(Spacer(1, 0.2 * cm))
        story.append(Paragraph('<b>Sous les contraintes :</b>', S_BODY))
        for i, (row, bi) in enumerate(zip(problem['A'], problem['b'])):
            story.append(Paragraph(
                f"  C{i + 1} :  {self._fmt_cstr(row, problem['var_names'], bi)}", S_CODE
            ))
        for vn in problem['var_names']:
            story.append(Paragraph(f"  {vn}  ≥  0", S_CODE))

        # Results
        story.append(Spacer(1, 0.4 * cm))
        story.append(Paragraph('Résultats', S_H2))
        status_labels = {
            'optimal':   '✓ Solution Optimale Trouvée',
            'unbounded': '✗ Problème Non Borné',
            'error':     '✗ Erreur',
        }
        story.append(Paragraph(
            f"<b>Statut :</b> {status_labels.get(result.status, result.status)}", S_BODY
        ))
        if result.status == 'optimal':
            story.append(Paragraph(
                f"<b>Valeur optimale :</b> Z* = {result.optimal_value:.6g}", S_BODY
            ))
            for vn, val in zip(result.var_names, result.optimal_solution):
                story.append(Paragraph(f"  {vn} = {val:.6g}", S_CODE))

        # Graph
        if figure is not None:
            story.append(Spacer(1, 0.4 * cm))
            story.append(Paragraph('Représentation Graphique', S_H2))
            buf = io.BytesIO()
            figure.savefig(buf, format='PNG', dpi=120,
                           bbox_inches='tight', facecolor='white')
            buf.seek(0)
            story.append(RLImage(buf, width=14.5 * cm, height=10.5 * cm))

        # Simplex tableaux
        if result.iterations:
            story.append(Spacer(1, 0.4 * cm))
            story.append(Paragraph(
                f"Tableaux du Simplexe ({len(result.iterations) - 1} itération(s))", S_H2
            ))
            for snap in result.iterations:
                it = snap['iteration']
                if it == 0:
                    story.append(Paragraph('<b>Tableau Initial</b>', S_BODY))
                else:
                    story.append(Paragraph(
                        f"<b>Itération {it}</b>  —  "
                        f"Entrante : {snap['entering']}  |  "
                        f"Sortante : {snap['leaving']}  |  "
                        f"Pivot : {snap['pivot']:.4f}",
                        S_BODY,
                    ))

                tab     = snap['tableau']
                names   = snap['all_var_names']
                basis_n = snap['basis_names']
                m_rows  = tab.shape[0] - 1

                header = ['Base'] + names + ['RHS']
                data   = [header]
                for i in range(m_rows):
                    data.append(
                        [basis_n[i]]
                        + [f'{v:.3f}' for v in tab[i, :-1]]
                        + [f'{tab[i, -1]:.3f}']
                    )
                data.append(
                    ['Z']
                    + [f'{v:.3f}' for v in tab[-1, :-1]]
                    + [f'{tab[-1, -1]:.3f}']
                )

                col_w = 13.5 / len(header)
                t = Table(data, colWidths=[col_w * cm] * len(header))
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#283593')),
                    ('TEXTCOLOR',  (0, 0), (-1, 0), colors.white),
                    ('FONTNAME',   (0, 0), (-1, -1), 'Courier'),
                    ('FONTSIZE',   (0, 0), (-1, -1), 6.5),
                    ('GRID',       (0, 0), (-1, -1), 0.4, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -2),
                     [colors.white, colors.HexColor('#e8eaf6')]),
                    ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#fffde7')),
                ]))
                story.append(t)
                story.append(Spacer(1, 0.25 * cm))

        doc.build(story)
        return True

    def _export_fallback_text(self, filename: str, problem: dict, result) -> bool:
        txt = filename.replace('.pdf', '_results.txt')
        with open(txt, 'w', encoding='utf-8') as f:
            f.write('RÉSOLUTION DE PROGRAMME LINÉAIRE\n')
            f.write('=' * 50 + '\n')
            f.write(f'Statut : {result.status}\n')
            if result.status == 'optimal':
                f.write(f'Z* = {result.optimal_value:.6g}\n')
                for vn, val in zip(result.var_names, result.optimal_solution):
                    f.write(f'  {vn} = {val:.6g}\n')
        return True

    # ------------------------------------------------------------------

    def _fmt_obj(self, problem: dict) -> str:
        parts = []
        for c, v in zip(problem['obj_coeffs'], problem['var_names']):
            if abs(c) < 1e-10:
                continue
            parts.append(f'{c:g}{v}' if c != 1.0 else v)
        return ' + '.join(parts).replace('+ -', '- ')

    def _fmt_cstr(self, row: List[float], var_names: List[str], bi: float) -> str:
        parts = []
        for c, v in zip(row, var_names):
            if abs(c) < 1e-10:
                continue
            parts.append(f'{c:g}{v}' if c != 1.0 else v)
        lhs = ' + '.join(parts).replace('+ -', '- ')
        return f'{lhs}  ≤  {bi:g}'

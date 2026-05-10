from typing import Tuple


class Validator:
    """Validates parsed LP problem dictionaries before solving."""

    def validate_problem(self, problem: dict) -> Tuple[bool, str]:
        """Return (is_valid, error_message)."""
        errors = []

        if problem['n_vars'] == 0:
            errors.append("La fonction objectif ne contient aucune variable.")

        if not problem['A']:
            errors.append("Aucune contrainte n'a été saisie.")

        for i, ct in enumerate(problem['constraint_types']):
            if ct != '<=':
                errors.append(
                    f"Contrainte {i + 1} : type '{ct}' non supporté. "
                    "Seules les contraintes  ≤  sont acceptées par le simplexe simple."
                )

        for i, bi in enumerate(problem['b']):
            if bi < -1e-10:
                errors.append(
                    f"Contrainte {i + 1} : membre droit {bi:.4g} < 0. "
                    "Le simplexe simple requiert b_i ≥ 0."
                )

        n = problem['n_vars']
        for i, row in enumerate(problem['A']):
            if len(row) != n:
                errors.append(
                    f"Contrainte {i + 1} : nombre de variables incohérent "
                    f"(attendu {n}, obtenu {len(row)})."
                )

        if errors:
            return False, '\n'.join(f'• {e}' for e in errors)
        return True, ''

    def validate_for_graph(self, problem: dict) -> Tuple[bool, str]:
        """Check whether the problem can be plotted (requires exactly 2 variables)."""
        if problem['n_vars'] != 2:
            return False, (
                f"La résolution graphique nécessite exactement 2 variables "
                f"({problem['n_vars']} variable(s) détectée(s))."
            )
        return True, ''

import re
from typing import Dict, List, Tuple


class LPParser:
    """Parses linear programming problems from text input using regex."""

    def _parse_linear_expr(self, expr: str) -> Dict[str, float]:
        """Parse '3x1 + 5x2 - 2x3' into {'x1': 3.0, 'x2': 5.0, 'x3': -2.0}."""
        # Remove objective prefix like "Z =", "f =", "min", "max"
        expr = re.sub(r'^[a-zA-Z_][a-zA-Z0-9_]*\s*=\s*', '', expr.strip())
        expr = expr.strip()

        coeffs: Dict[str, float] = {}
        if not expr:
            return coeffs

        # Ensure the expression starts with a sign for uniform splitting
        if not expr.startswith('-'):
            expr = '+' + expr

        # Split into signed tokens
        terms = re.findall(r'[+-][^+-]+', expr)

        for term in terms:
            term = term.strip()
            if not term:
                continue

            # Pattern: sign, optional number, optional *, variable name
            m = re.match(
                r'^([+-])\s*(\d*\.?\d*)\s*\*?\s*([a-zA-Z][a-zA-Z0-9_]*)$',
                term.strip()
            )
            if m:
                sign = 1.0 if m.group(1) == '+' else -1.0
                num_str = m.group(2)
                var = m.group(3)

                coef = 1.0 if (num_str == '' or num_str == '.') else float(num_str)
                coeffs[var] = coeffs.get(var, 0.0) + sign * coef

        return coeffs

    def _parse_constraint(self, expr: str) -> Tuple[Dict[str, float], str, float]:
        """Parse '2x1 + x2 <= 18' → ({'x1': 2.0, 'x2': 1.0}, '<=', 18.0)."""
        expr = expr.strip()

        # Detect operator (order matters: check <= and >= before =)
        match = re.search(r'(<=|>=|=)', expr)
        if not match:
            raise ValueError(f"Opérateur (<=, >=, =) manquant dans : '{expr}'")

        op = match.group(1)
        lhs_str = expr[:match.start()].strip()
        rhs_str = expr[match.end():].strip()

        if not rhs_str:
            raise ValueError(f"Membre droit manquant dans : '{expr}'")

        try:
            rhs = float(rhs_str)
        except ValueError:
            raise ValueError(f"Valeur numérique invalide pour le membre droit : '{rhs_str}'")

        lhs_coeffs = self._parse_linear_expr(lhs_str)
        if not lhs_coeffs:
            raise ValueError(f"Membre gauche vide ou invalide dans : '{expr}'")

        return lhs_coeffs, op, rhs

    def _is_non_negativity(self, line: str) -> bool:
        """Return True if line is a non-negativity condition like 'x1 >= 0'."""
        patterns = [
            r'^[a-zA-Z][a-zA-Z0-9_]*\s*>=\s*0$',
            r'^0\s*<=\s*[a-zA-Z][a-zA-Z0-9_]*$',
            r'^[a-zA-Z][a-zA-Z0-9_,\s]*\s*>=\s*0$',
        ]
        for p in patterns:
            if re.match(p, line.strip()):
                return True
        return False

    def _sort_key(self, var: str):
        """Sort variables like x1, x2, x3 numerically."""
        m = re.match(r'^([a-zA-Z]+)(\d*)$', var)
        if m:
            return (m.group(1), int(m.group(2)) if m.group(2) else 0)
        return (var, 0)

    def parse_problem(
        self,
        obj_expr: str,
        constraints_text: str,
        obj_type: str = 'max'
    ) -> dict:
        """
        Parse a full LP problem from text.

        Returns a dict with:
            obj_coeffs, var_names, n_vars, A, b, constraint_types, obj_type
        """
        # --- Objective function ---
        obj_coeffs_dict = self._parse_linear_expr(obj_expr)
        if not obj_coeffs_dict:
            raise ValueError("La fonction objectif est vide ou invalide.")

        # --- Constraints ---
        constraint_lines = [
            line.strip()
            for line in constraints_text.strip().split('\n')
            if line.strip() and not self._is_non_negativity(line.strip())
        ]
        if not constraint_lines:
            raise ValueError("Aucune contrainte trouvée.")

        parsed_constraints = []
        for line in constraint_lines:
            try:
                parsed_constraints.append(self._parse_constraint(line))
            except ValueError as e:
                raise ValueError(f"Erreur contrainte '{line}' : {e}")

        # --- Collect all variable names ---
        all_vars = set(obj_coeffs_dict.keys())
        for coeffs_dict, _, _ in parsed_constraints:
            all_vars.update(coeffs_dict.keys())

        var_names = sorted(all_vars, key=self._sort_key)
        n = len(var_names)

        # --- Build vectors/matrices ---
        obj_coeffs = [obj_coeffs_dict.get(v, 0.0) for v in var_names]

        A, b, constraint_types = [], [], []
        for coeffs_dict, op, rhs in parsed_constraints:
            A.append([coeffs_dict.get(v, 0.0) for v in var_names])
            b.append(rhs)
            constraint_types.append(op)

        return {
            'obj_coeffs': obj_coeffs,
            'var_names': var_names,
            'n_vars': n,
            'A': A,
            'b': b,
            'constraint_types': constraint_types,
            'obj_type': obj_type,
        }

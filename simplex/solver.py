import numpy as np
from typing import List, Dict, Optional, Any


class SimplexResult:
    """Container for all simplex solver outputs."""

    def __init__(self):
        self.status: str = 'not_solved'          # 'optimal' | 'unbounded' | 'error'
        self.optimal_value: Optional[float] = None
        self.optimal_solution: Optional[np.ndarray] = None
        self.var_names: List[str] = []
        self.slack_names: List[str] = []
        self.all_var_names: List[str] = []
        self.iterations: List[Dict[str, Any]] = []
        self.message: str = ''


class SimplexSolver:
    """
    Standard simplex method with slack variables only.

    Supported problem form:
        Maximize (or minimize)  c·x
        Subject to              A·x <= b,  b >= 0,  x >= 0

    Minimization is handled by negating the objective.
    """

    def __init__(
        self,
        c: List[float],
        A: List[List[float]],
        b: List[float],
        constraint_types: List[str],
        var_names: List[str],
        obj_type: str = 'max',
    ):
        self.c_orig = np.array(c, dtype=float)
        self.A_orig = np.array(A, dtype=float)
        self.b_orig = np.array(b, dtype=float)
        self.constraint_types = constraint_types
        self.var_names = var_names
        self.obj_type = obj_type
        self.n = len(c)   # original variables
        self.m = len(b)   # constraints

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def solve(self) -> SimplexResult:
        res = SimplexResult()
        res.var_names = self.var_names[:]
        res.slack_names = [f's{i + 1}' for i in range(self.m)]
        res.all_var_names = res.var_names + res.slack_names

        # --- Pre-flight checks ---
        for i, (bi, ct) in enumerate(zip(self.b_orig, self.constraint_types)):
            if ct != '<=':
                res.status = 'error'
                res.message = (
                    f"Contrainte {i + 1} : type '{ct}' non supporté.\n"
                    "La méthode du simplexe simple (variables d'écart uniquement) "
                    "ne supporte que les contraintes de type  ≤  avec b ≥ 0."
                )
                return res
            if bi < -1e-10:
                res.status = 'error'
                res.message = (
                    f"Contrainte {i + 1} : membre droit = {bi:.4g} < 0.\n"
                    "La méthode du simplexe simple requiert b_i ≥ 0."
                )
                return res

        # --- Build tableau ---
        c = -self.c_orig.copy() if self.obj_type == 'min' else self.c_orig.copy()
        total = self.n + self.m

        # Shape: (m+1) × (total+1)   [last col = RHS]
        tab = np.zeros((self.m + 1, total + 1))
        tab[:self.m, :self.n] = self.A_orig
        tab[:self.m, self.n:self.n + self.m] = np.eye(self.m)
        tab[:self.m, -1] = self.b_orig
        tab[self.m, :self.n] = -c      # objective row (negated reduced costs)

        basis = list(range(self.n, self.n + self.m))

        res.iterations.append(
            self._snap(tab.copy(), basis[:], res.all_var_names, 0, None, None, None)
        )

        # --- Iterate ---
        for iteration in range(1, 201):
            obj_row = tab[self.m, :-1]
            entering = int(np.argmin(obj_row))

            if obj_row[entering] >= -1e-10:
                res.status = 'optimal'
                break

            # Minimum ratio test
            col = tab[:self.m, entering]
            rhs = tab[:self.m, -1]
            ratios = np.where(col > 1e-10, rhs / col, np.inf)

            if np.all(np.isinf(ratios)):
                res.status = 'unbounded'
                res.message = (
                    "Le problème est non borné : la fonction objectif peut croître "
                    "indéfiniment dans la direction de la variable entrante "
                    f"'{res.all_var_names[entering]}'."
                )
                return res

            leaving_row = int(np.argmin(ratios))
            leaving = basis[leaving_row]
            pivot_val = tab[leaving_row, entering]

            entering_name = res.all_var_names[entering]
            leaving_name = res.all_var_names[leaving]

            # Pivot operation
            tab[leaving_row] /= pivot_val
            for i in range(self.m + 1):
                if i != leaving_row:
                    tab[i] -= tab[i, entering] * tab[leaving_row]

            basis[leaving_row] = entering

            res.iterations.append(
                self._snap(
                    tab.copy(), basis[:], res.all_var_names,
                    iteration, entering_name, leaving_name, pivot_val
                )
            )
        else:
            res.status = 'error'
            res.message = "Non convergé après 200 itérations (possible cycle)."
            return res

        # --- Extract solution ---
        sol = np.zeros(total)
        for i, bi in enumerate(basis):
            sol[bi] = tab[i, -1]

        res.optimal_solution = sol[:self.n]
        raw_obj = tab[self.m, -1]
        res.optimal_value = -raw_obj if self.obj_type == 'min' else raw_obj

        n_iter = len(res.iterations) - 1
        res.message = (
            f"✓ Solution optimale trouvée en {n_iter} itération(s).\n"
            f"  Valeur optimale : Z* = {res.optimal_value:.6g}"
        )
        return res

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _snap(
        self,
        tab: np.ndarray,
        basis: List[int],
        all_names: List[str],
        iteration: int,
        entering: Optional[str],
        leaving: Optional[str],
        pivot: Optional[float],
    ) -> Dict[str, Any]:
        return {
            'iteration': iteration,
            'tableau': tab,
            'basis': basis[:],
            'basis_names': [all_names[b] for b in basis],
            'all_var_names': all_names[:],
            'entering': entering,
            'leaving': leaving,
            'pivot': pivot,
        }

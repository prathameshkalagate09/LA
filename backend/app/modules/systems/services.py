import sympy as sp
from sympy import Matrix, Rational, latex, simplify


def parse_vector_string(vec_data):
    """Parse a list of strings into a SymPy column Matrix (vector)."""
    parsed = []
    for val in vec_data:
        v = str(val).strip()
        if not v:
            v = '0'
        if '/' in v:
            parts = v.split('/')
            parsed.append(Rational(int(parts[0]), int(parts[1])))
        elif '.' in v:
            parsed.append(sp.Float(v))
        else:
            try:
                parsed.append(sp.Integer(v))
            except Exception:
                parsed.append(sp.sympify(v))
    return Matrix(parsed)


def parse_matrix_data(matrix_data):
    """Parse 2D list of strings into SymPy Matrix."""
    rows = len(matrix_data)
    cols = len(matrix_data[0]) if rows > 0 else 0
    parsed = []
    for r in range(rows):
        row_parsed = []
        for c in range(cols):
            val = str(matrix_data[r][c]).strip()
            if not val:
                val = '0'
            if '/' in val:
                parts = val.split('/')
                row_parsed.append(Rational(int(parts[0]), int(parts[1])))
            elif '.' in val:
                row_parsed.append(sp.Float(val))
            else:
                try:
                    row_parsed.append(sp.Integer(val))
                except Exception:
                    row_parsed.append(sp.sympify(val))
        parsed.append(row_parsed)
    return Matrix(parsed)


def _augmented_latex(aug, n_vars):
    """Render augmented matrix [A|b] as a LaTeX array with a vertical bar."""
    rows, cols = aug.shape
    n_aug = cols - n_vars  # Number of constant columns (usually 1)
    col_spec = "c" * n_vars + "|" + "c" * n_aug
    rows_tex = []
    for r in range(rows):
        rows_tex.append(" & ".join([latex(aug[r, c]) for c in range(cols)]))
    return "\\left[\\begin{array}{" + col_spec + "} " + " \\\\ ".join(rows_tex) + " \\end{array}\\right]"


def solve_system_gauss_jordan(A_data, b_data):
    """
    Solve a system Ax = b using Gauss-Jordan elimination.
    Returns a step-by-step derivation.
    """
    A = parse_matrix_data(A_data)
    b_vec = parse_vector_string(b_data)

    m, n = A.shape  # m equations, n unknowns
    if m != len(b_vec):
        raise ValueError(
            f"Matrix A has {m} rows but vector b has {len(b_vec)} entries. They must match.")

    steps = []
    steps.append({
        "label": "Step 1: Write the system and form the augmented matrix",
        "explanation": f"We have a system of {m} equations and {n} unknowns. "
                       f"We form the augmented matrix $[A \\mid b]$ by appending the constant vector to the coefficient matrix:",
        "latex": _augmented_latex(A.row_join(b_vec), n)
    })

    # Perform row reduction step by step
    aug = A.row_join(b_vec).applyfunc(sp.Rational)  # keep exact fractions
    step_num = 2
    pivot_cols = []
    r_idx = 0

    for c in range(n):
        if r_idx >= m:
            break

        # Find pivot
        pivot_row = -1
        for r in range(r_idx, m):
            if aug[r, c] != 0:
                pivot_row = r
                break

        if pivot_row == -1:
            continue  # no pivot in this column - free variable

        pivot_cols.append(c)

        # Row swap if needed
        if pivot_row != r_idx:
            aug.row_swap(r_idx, pivot_row)
            steps.append({
                "label": f"Step {step_num}: Swap $R_{{{r_idx+1}}}$ and $R_{{{pivot_row+1}}}$",
                "explanation": f"Swap rows to bring a non-zero pivot to row {r_idx+1}:",
                "latex": _augmented_latex(aug, n)
            })
            step_num += 1

        # Scale pivot row to 1
        pivot_val = aug[r_idx, c]
        if pivot_val != 1:
            aug.row_op(r_idx, lambda val, _col, pv=pivot_val: sp.Rational(val, pv))
            steps.append({
                "label": f"Step {step_num}: Scale $R_{{{r_idx+1}}} \\leftarrow \\frac{{1}}{{{latex(pivot_val)}}} R_{{{r_idx+1}}}$",
                "explanation": f"Make the pivot in row {r_idx+1}, column {c+1} equal to 1:",
                "latex": _augmented_latex(aug, n)
            })
            step_num += 1

        # Eliminate all other rows
        ops_done = []
        for r in range(m):
            if r != r_idx and aug[r, c] != 0:
                factor = aug[r, c]
                aug.row_op(r, lambda val, col, f=factor, pr=r_idx: val - f * aug[pr, col])
                ops_done.append(f"R_{{{r+1}}} \\leftarrow R_{{{r+1}}} - ({latex(factor)}) R_{{{r_idx+1}}}")

        if ops_done:
            steps.append({
                "label": f"Step {step_num}: Eliminate column {c+1} entries",
                "explanation": "Zero out all other entries in column " + str(c+1) + ":",
                "latex": _augmented_latex(aug, n)
            })
            step_num += 1

        r_idx += 1

    # Classify and express solution
    rank_A = len(pivot_cols)

    # Check for inconsistency: any row with all zeros in A but non-zero in b
    inconsistent = False
    for r in range(m):
        row_A_zero = all(aug[r, c] == 0 for c in range(n))
        if row_A_zero and aug[r, n] != 0:
            inconsistent = True
            steps.append({
                "label": f"Step {step_num}: Identify the inconsistency",
                "explanation": f"Row {r+1} of the reduced matrix is $[0, 0, \\ldots, 0 \\mid {latex(aug[r, n])}]$, which represents the equation $0 = {latex(aug[r, n])}$ — a contradiction. Therefore the system has no solution.",
                "latex": _augmented_latex(aug, n)
            })
            return {
                "steps": steps,
                "result": "\\text{No Solution (Inconsistent System)}",
                "solution_type": "inconsistent"
            }

    # Free variables
    all_cols = list(range(n))
    free_cols = [c for c in all_cols if c not in pivot_cols]

    if not free_cols:
        # Unique solution
        x_vals = [aug[i, n] for i in range(rank_A)]
        var_names = [f"x_{{{i+1}}}" for i in range(n)]
        solution_terms = " \\\\ ".join([f"{var_names[i]} &= {latex(x_vals[i])}" for i in range(n)])
        steps.append({
            "label": f"Step {step_num}: Unique Solution",
            "explanation": "The rank equals the number of unknowns. Back-substitution gives a unique solution for each variable:",
            "latex": "\\begin{aligned} " + solution_terms + " \\end{aligned}"
        })
        result_parts = ", ".join([f"{var_names[i]} = {latex(x_vals[i])}" for i in range(n)])
        return {
            "steps": steps,
            "result": result_parts,
            "solution_type": "unique"
        }
    else:
        # Infinite solutions — express in parametric form
        free_var_names = [f"t_{{{i+1}}}" for i in range(len(free_cols))]
        var_names = [f"x_{{{i+1}}}" for i in range(n)]

        pivot_map = {c: i for i, c in enumerate(pivot_cols)}
        solution_exprs = {}

        for fc_idx, fc in enumerate(free_cols):
            solution_exprs[fc] = sp.Symbol(f"t_{fc_idx+1}")

        for i, pc in enumerate(pivot_cols):
            expr = aug[i, n]
            for fc_idx, fc in enumerate(free_cols):
                expr = expr - aug[i, fc] * solution_exprs[fc]
            solution_exprs[pc] = simplify(expr)

        # Build parametric solution LaTeX
        solution_latex_parts = []
        for i in range(n):
            solution_latex_parts.append(f"{var_names[i]} &= {latex(solution_exprs[i])}")

        free_var_label = ", ".join([f"{free_var_names[i]} \\in \\mathbb{{R}}" for i in range(len(free_cols))])
        param_sol = "\\begin{aligned} " + " \\\\ ".join(solution_latex_parts) + " \\end{aligned}"

        steps.append({
            "label": f"Step {step_num}: Identify free variables and express general solution",
            "explanation": f"The free variables are: {', '.join([f'x_{{{fc+1}}}' for fc in free_cols])}. "
                           f"Setting them as parameters ({free_var_label}), the general solution is:",
            "latex": param_sol
        })

        result = f"Free variables: {', '.join([f'x_{{{fc+1}}}' for fc in free_cols])}; infinitely many solutions."
        return {
            "steps": steps,
            "result": result,
            "solution_type": "infinite"
        }



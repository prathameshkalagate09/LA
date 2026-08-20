import sympy as sp
from sympy import Matrix, Rational, latex


def parse_matrix_data(matrix_data):
    """Parse 2D list of strings into SymPy Matrix."""
    rows = len(matrix_data)
    cols = len(matrix_data[0]) if rows > 0 else 0
    parsed = []
    for r in range(rows):
        row = []
        for c in range(cols):
            val = str(matrix_data[r][c]).strip() or '0'
            if '/' in val:
                parts = val.split('/')
                row.append(Rational(int(parts[0]), int(parts[1])))
            elif '.' in val:
                row.append(sp.Float(val))
            else:
                try:
                    row.append(sp.Integer(val))
                except Exception:
                    row.append(sp.sympify(val))
        parsed.append(row)
    return Matrix(parsed)


def step_cramers_rule(A_data, b_data):
    """Solve Ax = b using Cramer's Rule with full step-by-step derivation."""
    A = parse_matrix_data(A_data)
    n = A.shape[0]
    if n != A.shape[1]:
        raise ValueError("Cramer's Rule requires a square coefficient matrix.")

    b = Matrix([sp.sympify(str(v).strip() or '0') for v in b_data])

    det_A = A.det()

    if det_A == 0:
        raise ValueError(
            "Cramer's Rule requires a non-zero determinant $\\det(A) \\neq 0$. "
            "The system may have no solution or infinitely many solutions."
        )

    steps = [
        {
            "label": "Step 1: Set up the system Ax = b",
            "explanation": f"We solve the {n}×{n} system $Ax = b$ using Cramer's Rule, which requires $\\det(A) \\neq 0$:",
            "latex": f"A = {latex(A)}, \\quad b = {latex(b)}"
        },
        {
            "label": "Step 2: Compute det(A)",
            "explanation": "First compute the determinant of the coefficient matrix $A$:",
            "latex": f"\\det(A) = {latex(det_A)}"
        }
    ]

    solutions = []
    for i in range(n):
        # Replace column i with b
        Ai = A.copy()
        for r in range(n):
            Ai[r, i] = b[r]
        det_Ai = Ai.det()
        xi = sp.Rational(det_Ai, det_A) if isinstance(det_A, sp.Integer) else det_Ai / det_A
        xi = sp.simplify(xi)
        solutions.append(xi)

        steps.append({
            "label": f"Step {i + 3}: Build A_{i+1} and compute x_{i+1}",
            "explanation": (
                f"Replace column {i+1} of $A$ with $b$ to form $A_{i+1}$. "
                f"Then $x_{i+1} = \\dfrac{{\\det(A_{i+1})}}{{\\det(A)}}$:"
            ),
            "latex": (
                f"A_{{{i+1}}} = {latex(Ai)}, \\quad "
                f"\\det(A_{{{i+1}}}) = {latex(det_Ai)}, \\quad "
                f"x_{{{i+1}}} = \\dfrac{{{latex(det_Ai)}}}{{{latex(det_A)}}} = {latex(xi)}"
            )
        })

    # Final solution vector
    x_vec = Matrix(solutions)
    sol_latex = ", \\quad ".join([f"x_{{{i+1}}} = {latex(solutions[i])}" for i in range(n)])

    steps.append({
        "label": f"Step {n + 3}: Solution vector x",
        "explanation": "The complete solution to the system using Cramer's Rule:",
        "latex": f"x = {latex(x_vec)}, \\quad \\text{{i.e.}} \\quad {sol_latex}"
    })

    return {"steps": steps, "result": latex(x_vec)}

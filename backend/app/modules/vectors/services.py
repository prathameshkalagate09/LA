import sympy as sp
from sympy import Matrix, Rational, latex, sqrt, acos, pi, simplify, zeros


def parse_vector_string(vec_data):
    """Parse a list of strings into a SymPy column Matrix."""
    parsed = []
    for val in vec_data:
        v = str(val).strip() or '0'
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
    rows = len(matrix_data)
    cols = len(matrix_data[0]) if rows > 0 else 0
    parsed = []
    for r in range(rows):
        row = []
        for c in range(cols):
            v = str(matrix_data[r][c]).strip() or '0'
            if '/' in v:
                parts = v.split('/')
                row.append(Rational(int(parts[0]), int(parts[1])))
            elif '.' in v:
                row.append(sp.Float(v))
            else:
                try:
                    row.append(sp.Integer(v))
                except Exception:
                    row.append(sp.sympify(v))
        parsed.append(row)
    return Matrix(parsed)


# ─────────────────────────────────────────────
#  BASIC VECTOR OPERATIONS
# ─────────────────────────────────────────────

def step_vector_addition(u_data, v_data, subtract=False):
    u = parse_vector_string(u_data)
    v = parse_vector_string(v_data)
    if u.shape != v.shape:
        raise ValueError(f"Vectors must have the same dimension. u has {u.shape[0]} components, v has {v.shape[0]}.")
    op = '-' if subtract else '+'
    result = u - v if subtract else u + v
    steps = [
        {
            "label": "Step 1: Write the vectors",
            "explanation": f"Perform component-wise {'subtraction' if subtract else 'addition'}:",
            "latex": f"u = {latex(u)}, \\quad v = {latex(v)}"
        },
        {
            "label": "Step 2: Add/subtract corresponding components",
            "explanation": f"$(u {op} v)_i = u_i {op} v_i$ for each component $i$:",
            "latex": f"u {op} v = {latex(result)}"
        }
    ]
    return {"steps": steps, "result": latex(result),
            "plot_data": {"u": [float(x) for x in u], "v": [float(x) for x in v], "result": [float(x) for x in result], "op": op}}


def step_scalar_mult(u_data, scalar_str):
    u = parse_vector_string(u_data)
    s = sp.sympify(scalar_str.replace('/', '/'))
    result = s * u
    steps = [
        {
            "label": "Step 1: Write the scalar and vector",
            "explanation": "Multiply each component of the vector by the scalar:",
            "latex": f"k = {latex(s)}, \\quad u = {latex(u)}"
        },
        {
            "label": "Step 2: Compute component products",
            "explanation": f"$(ku)_i = k \\cdot u_i$:",
            "latex": f"ku = {latex(result)}"
        }
    ]
    return {"steps": steps, "result": latex(result)}


def step_dot_product(u_data, v_data):
    u = parse_vector_string(u_data)
    v = parse_vector_string(v_data)
    if u.shape != v.shape:
        raise ValueError(f"Vectors must have the same dimension for dot product.")
    n = u.shape[0]
    terms = [f"({latex(u[i])})({latex(v[i])})" for i in range(n)]
    result = simplify(u.dot(v))
    steps = [
        {
            "label": "Step 1: Write the vectors",
            "explanation": "The dot product is defined as $u \\cdot v = \\sum_{i=1}^n u_i v_i$:",
            "latex": f"u = {latex(u)}, \\quad v = {latex(v)}"
        },
        {
            "label": "Step 2: Multiply corresponding components and sum",
            "explanation": "Expand the sum:",
            "latex": f"u \\cdot v = {' + '.join(terms)} = {latex(result)}"
        }
    ]
    return {"steps": steps, "result": latex(result)}


def step_cross_product(u_data, v_data):
    """Compute vector cross product u x v with step-by-step determinant expansion."""
    u = parse_vector_string(u_data)
    v = parse_vector_string(v_data)
    if u.shape != v.shape:
        raise ValueError("Vectors must have the same dimension for cross product.")
    
    dim = u.shape[0]
    if dim not in (2, 3):
        raise ValueError("Cross product is defined for 2D and 3D vectors.")

    if dim == 2:
        u_3d = Matrix([u[0], u[1], 0])
        v_3d = Matrix([v[0], v[1], 0])
    else:
        u_3d = u
        v_3d = v

    cp_3d = u_3d.cross(v_3d)

    steps = [
        {
            "label": "Step 1: Write the vectors",
            "explanation": "The cross product $u \\times v$ is defined for 3D vectors using the formal determinant:",
            "latex": f"u = {latex(u)}, \\quad v = {latex(v)}"
        }
    ]

    if dim == 2:
        steps.append({
            "label": "Step 2: Embed 2D vectors into 3D space",
            "explanation": "Extend 2D vectors $(u_1, u_2)$ and $(v_1, v_2)$ into 3D by setting the z-component to 0:",
            "latex": f"u_{{3D}} = {latex(u_3d)}, \\quad v_{{3D}} = {latex(v_3d)}"
        })

    det_matrix_latex = "\\begin{vmatrix} \\mathbf{\\hat{i}} & \\mathbf{\\hat{j}} & \\mathbf{\\hat{k}} \\\\ " \
                       f"{latex(u_3d[0])} & {latex(u_3d[1])} & {latex(u_3d[2])} \\\\ " \
                       f"{latex(v_3d[0])} & {latex(v_3d[1])} & {latex(v_3d[2])} \\end{{vmatrix}}"

    sub_i = f"({latex(u_3d[1])} \\cdot {latex(v_3d[2])} - {latex(u_3d[2])} \\cdot {latex(v_3d[1])})"
    sub_j = f"({latex(u_3d[0])} \\cdot {latex(v_3d[2])} - {latex(u_3d[2])} \\cdot {latex(v_3d[0])})"
    sub_k = f"({latex(u_3d[0])} \\cdot {latex(v_3d[1])} - {latex(u_3d[1])} \\cdot {latex(v_3d[0])})"

    expansion_latex = f"\\mathbf{{\\hat{{i}}}} {sub_i} - \\mathbf{{\\hat{{j}}}} {sub_j} + \\mathbf{{\\hat{{k}}}} {sub_k}"

    steps.append({
        "label": f"Step {len(steps)+1}: Set up the formal determinant expansion",
        "explanation": "Expand along the first row containing unit basis vectors $\\mathbf{\\hat{i}}, \\mathbf{\\hat{j}}, \\mathbf{\\hat{k}}$:",
        "latex": f"u \\times v = {det_matrix_latex} = {expansion_latex}"
    })

    steps.append({
        "label": f"Step {len(steps)+1}: Evaluate component determinants",
        "explanation": "Compute the numerical values for each component vector:",
        "latex": f"u \\times v = {latex(cp_3d)}"
    })

    plot_u = [float(x) for x in u_3d]
    plot_v = [float(x) for x in v_3d]
    plot_cp = [float(x) for x in cp_3d]

    return {
        "steps": steps,
        "result": latex(cp_3d),
        "plot_data": {
            "u": plot_u,
            "v": plot_v,
            "result": plot_cp,
            "op": "\\times"
        }
    }


def step_magnitude(u_data):
    u = parse_vector_string(u_data)
    sq_sum = simplify(u.dot(u))
    result = simplify(sqrt(sq_sum))
    sq_terms = " + ".join([f"({latex(u[i])})^2" for i in range(u.shape[0])])
    steps = [
        {
            "label": "Step 1: Write the vector",
            "explanation": "The magnitude (norm) is $\\|u\\| = \\sqrt{u \\cdot u} = \\sqrt{\\sum_i u_i^2}$:",
            "latex": f"u = {latex(u)}"
        },
        {
            "label": "Step 2: Sum squared components",
            "explanation": "Square each component and add:",
            "latex": f"\\|u\\|^2 = {sq_terms} = {latex(sq_sum)}"
        },
        {
            "label": "Step 3: Take square root",
            "explanation": "Final magnitude:",
            "latex": f"\\|u\\| = \\sqrt{{{latex(sq_sum)}}} = {latex(result)}"
        }
    ]
    return {"steps": steps, "result": latex(result)}


def step_angle_between(u_data, v_data):
    u = parse_vector_string(u_data)
    v = parse_vector_string(v_data)
    if u.shape != v.shape:
        raise ValueError("Vectors must have same dimension.")
    dot = simplify(u.dot(v))
    mag_u = simplify(sqrt(u.dot(u)))
    mag_v = simplify(sqrt(v.dot(v)))
    if mag_u == 0 or mag_v == 0:
        raise ValueError("Cannot compute angle with a zero vector.")
    cos_theta = simplify(dot / (mag_u * mag_v))
    theta = simplify(acos(cos_theta))
    steps = [
        {
            "label": "Step 1: Recall the angle formula",
            "explanation": "The angle $\\theta$ between two vectors satisfies $\\cos\\theta = \\frac{u \\cdot v}{\\|u\\|\\|v\\|}$:",
            "latex": f"u = {latex(u)}, \\quad v = {latex(v)}"
        },
        {
            "label": "Step 2: Compute dot product and magnitudes",
            "explanation": "Evaluate numerator and denominator:",
            "latex": f"u \\cdot v = {latex(dot)}, \\quad \\|u\\| = {latex(mag_u)}, \\quad \\|v\\| = {latex(mag_v)}"
        },
        {
            "label": "Step 3: Find $\\cos\\theta$",
            "explanation": "Divide the dot product by the product of magnitudes:",
            "latex": f"\\cos\\theta = \\frac{{{latex(dot)}}}{{{latex(mag_u)} \\cdot {latex(mag_v)}}} = {latex(cos_theta)}"
        },
        {
            "label": "Step 4: Compute the angle",
            "explanation": "Apply the arccosine function:",
            "latex": f"\\theta = \\arccos\\left({latex(cos_theta)}\\right) = {latex(theta)}"
        }
    ]
    return {"steps": steps, "result": latex(theta)}


def step_projection(u_data, v_data):
    u = parse_vector_string(u_data)
    v = parse_vector_string(v_data)
    if u.shape != v.shape:
        raise ValueError("Vectors must have same dimension for projection.")
    dot_uv = simplify(u.dot(v))
    dot_vv = simplify(v.dot(v))
    if dot_vv == 0:
        raise ValueError("Cannot project onto the zero vector.")
    scalar = simplify(dot_uv / dot_vv)
    proj = simplify(scalar * v)
    perp = simplify(u - proj)
    steps = [
        {
            "label": "Step 1: Recall the projection formula",
            "explanation": "The projection of $u$ onto $v$ is $\\text{proj}_v u = \\frac{u \\cdot v}{\\|v\\|^2} v$:",
            "latex": f"u = {latex(u)}, \\quad v = {latex(v)}"
        },
        {
            "label": "Step 2: Compute $u \\cdot v$ and $\\|v\\|^2$",
            "explanation": "Evaluate the dot products:",
            "latex": f"u \\cdot v = {latex(dot_uv)}, \\quad \\|v\\|^2 = {latex(dot_vv)}"
        },
        {
            "label": "Step 3: Compute the scalar coefficient",
            "explanation": "The scalar factor determines how much of $v$ is in the direction of $u$:",
            "latex": f"\\frac{{u \\cdot v}}{{\\|v\\|^2}} = \\frac{{{latex(dot_uv)}}}{{{latex(dot_vv)}}} = {latex(scalar)}"
        },
        {
            "label": "Step 4: Compute the projection vector",
            "explanation": "Multiply the scalar by $v$:",
            "latex": f"\\text{{proj}}_v u = {latex(scalar)} \\cdot {latex(v)} = {latex(proj)}"
        },
        {
            "label": "Step 5: Compute the perpendicular component",
            "explanation": "The component of $u$ perpendicular to $v$ is $u - \\text{proj}_v u$:",
            "latex": f"u - \\text{{proj}}_v u = {latex(u)} - {latex(proj)} = {latex(perp)}"
        }
    ]
    return {
        "steps": steps, "result": latex(proj),
        "plot_data": {
            "u": [float(x) for x in u],
            "v": [float(x) for x in v],
            "proj": [float(x) for x in proj],
            "perp": [float(x) for x in perp]
        }
    }


# ─────────────────────────────────────────────
#  LINEAR TRANSFORMATIONS
# ─────────────────────────────────────────────

def step_linear_transformation_analysis(M_data):
    """Analyze T: R^n -> R^m defined by matrix M."""
    M = parse_matrix_data(M_data)
    m, n = M.shape
    rank = M.rank()
    nullity = n - rank
    rref, pivots = M.rref()
    null_vecs = M.nullspace()
    col_space = [M.col(p) for p in pivots]

    null_latex = ", ".join([latex(v) for v in null_vecs]) if null_vecs else "\\{0\\}"
    col_latex = ", ".join([latex(v) for v in col_space]) if col_space else "\\{0\\}"

    steps = [
        {
            "label": "Step 1: Identify the transformation",
            "explanation": f"The linear transformation $T: \\mathbb{{R}}^{{{n}}} \\rightarrow \\mathbb{{R}}^{{{m}}}$ is defined by the standard matrix $M$:",
            "latex": f"M = {latex(M)}"
        },
        {
            "label": "Step 2: Compute the Kernel (Null Space)",
            "explanation": "The kernel is the set of all $x$ such that $T(x) = Mx = 0$. Solve $Mx = 0$:",
            "latex": f"\\ker(T) = \\text{{Null}}(M): \\quad {null_latex}"
        },
        {
            "label": "Step 3: Compute the Image (Column Space)",
            "explanation": "The image (range) of $T$ is spanned by the pivot columns of $M$:",
            "latex": f"\\text{{Im}}(T) = \\text{{Col}}(M): \\quad {col_latex}"
        },
        {
            "label": "Step 4: Rank and Nullity",
            "explanation": "By the Rank-Nullity Theorem: $\\text{rank}(T) + \\text{nullity}(T) = n$ (dimension of domain):",
            "latex": f"\\text{{rank}}(T) = {rank}, \\quad \\text{{nullity}}(T) = {nullity}, \\quad {rank} + {nullity} = {n} \\checkmark"
        },
        {
            "label": "Step 5: Injectivity and Surjectivity",
            "explanation": f"$T$ is injective (one-to-one) iff nullity = 0 (nullity = {nullity} → {'✓ Injective' if nullity == 0 else '✗ Not injective'}). "
                           f"$T$ is surjective (onto) iff rank = m (rank = {rank}, m = {m} → {'✓ Surjective' if rank == m else '✗ Not surjective'}).",
            "latex": f"\\text{{Injective: }} {'\\text{{Yes}}' if nullity == 0 else '\\text{{No}}'}, \\quad \\text{{Surjective: }} {'\\text{{Yes}}' if rank == m else '\\text{{No}}'}"
        }
    ]
    # Inverse if square and bijective
    if m == n and rank == n:
        inv = M.inv()
        steps.append({
            "label": "Step 6: Inverse Transformation",
            "explanation": "$T$ is bijective (both injective and surjective), so the inverse transformation $T^{-1}$ exists with standard matrix $M^{-1}$:",
            "latex": f"M^{{-1}} = {latex(inv)}"
        })
    return {"steps": steps, "result": f"\\text{{rank}} = {rank}, \\quad \\text{{nullity}} = {nullity}"}


def step_transformation_composition(M1_data, M2_data):
    """Compute T1 ∘ T2 where T1 has matrix M1, T2 has matrix M2."""
    M1 = parse_matrix_data(M1_data)
    M2 = parse_matrix_data(M2_data)
    if M1.shape[1] != M2.shape[0]:
        raise ValueError(f"Incompatible dimensions for composition: T2 maps to ℝ^{M2.shape[0]} but T1 expects ℝ^{M1.shape[1]}.")
    result = M1 * M2
    steps = [
        {
            "label": "Step 1: Identify the transformations",
            "explanation": f"$T_1: \\mathbb{{R}}^{{{M1.shape[1]}}} \\rightarrow \\mathbb{{R}}^{{{M1.shape[0]}}}$ with matrix $M_1$, and $T_2: \\mathbb{{R}}^{{{M2.shape[1]}}} \\rightarrow \\mathbb{{R}}^{{{M2.shape[0]}}}$ with matrix $M_2$:",
            "latex": f"M_1 = {latex(M1)}, \\quad M_2 = {latex(M2)}"
        },
        {
            "label": "Step 2: Verify compatibility",
            "explanation": f"For $T_1 \\circ T_2$ to be defined, the number of columns of $M_1$ must equal the number of rows of $M_2$: {M1.shape[1]} = {M2.shape[0]} ✓",
            "latex": f"T_1 \\circ T_2 : \\mathbb{{R}}^{{{M2.shape[1]}}} \\rightarrow \\mathbb{{R}}^{{{M1.shape[0]}}}"
        },
        {
            "label": "Step 3: Multiply the standard matrices",
            "explanation": "The standard matrix of the composition is the matrix product $M_1 M_2$:",
            "latex": f"M_1 M_2 = {latex(M1)} \\cdot {latex(M2)} = {latex(result)}"
        }
    ]
    return {"steps": steps, "result": latex(result)}


# ─────────────────────────────────────────────
#  GRAM-SCHMIDT ORTHOGONALIZATION
# ─────────────────────────────────────────────

def step_gram_schmidt(vectors_data):
    """Perform Gram-Schmidt orthogonalization on a set of linearly independent vectors."""
    vecs = [parse_vector_string(v) for v in vectors_data]
    n = vecs[0].shape[0]
    for i, v in enumerate(vecs[1:], 1):
        if v.shape[0] != n:
            raise ValueError(f"All vectors must have the same dimension.")

    steps = [
        {
            "label": "Step 1: Write the input vectors",
            "explanation": f"We apply the Gram-Schmidt process to convert the {len(vecs)} given vectors into an orthogonal (and then orthonormal) basis:",
            "latex": ", ".join([f"v_{{{i+1}}} = {latex(vecs[i])}" for i in range(len(vecs))])
        }
    ]

    orthogonal = []
    for i, v in enumerate(vecs):
        u = v.copy()
        proj_terms = []
        for j, prev_u in enumerate(orthogonal):
            dot_vp = simplify(v.dot(prev_u))
            dot_pp = simplify(prev_u.dot(prev_u))
            if dot_pp == 0:
                raise ValueError(f"Zero vector encountered during orthogonalization at step {j+1}. The input vectors may be linearly dependent.")
            coeff = simplify(dot_vp / dot_pp)
            proj = simplify(coeff * prev_u)
            u = simplify(u - proj)
            proj_terms.append(f"\\frac{{{latex(dot_vp)}}}{{{latex(dot_pp)}}} u_{{{j+1}}}")

        formula_latex = f"u_{{{i+1}}} = v_{{{i+1}}}"
        if proj_terms:
            formula_latex += " - " + " - ".join(proj_terms)

        steps.append({
            "label": f"Step {i+2}: Compute $u_{{{i+1}}}$",
            "explanation": f"Subtract the projections of $v_{{{i+1}}}$ onto all previously computed orthogonal vectors:",
            "latex": f"{formula_latex} = {latex(u)}"
        })
        orthogonal.append(u)

    # Normalize
    orthonormal = []
    norm_terms = []
    for i, u in enumerate(orthogonal):
        mag_sq = simplify(u.dot(u))
        mag = simplify(sp.sqrt(mag_sq))
        if mag == 0:
            raise ValueError(f"Zero vector $u_{{{i+1}}}$ encountered. Input vectors are likely dependent.")
        e = simplify(u / mag)
        orthonormal.append(e)
        norm_terms.append(f"e_{{{i+1}}} = \\frac{{u_{{{i+1}}}}}{{\\|u_{{{i+1}}}\\|}} = \\frac{{{latex(u)}}}{{{latex(mag)}}} = {latex(e)}")

    steps.append({
        "label": f"Step {len(vecs)+2}: Normalize to obtain orthonormal basis",
        "explanation": "Divide each orthogonal vector by its magnitude to get unit vectors:",
        "latex": " \\qquad ".join(norm_terms)
    })
    steps.append({
        "label": "Step (Final): Orthonormal basis",
        "explanation": "The resulting orthonormal set $\\{e_1, \\ldots, e_k\\}$ forms an orthonormal basis for the span of the original vectors:",
        "latex": "\\left\\{" + ", ".join([f"e_{{{i+1}}} = {latex(orthonormal[i])}" for i in range(len(orthonormal))]) + "\\right\\}"
    })

    result = "\\{" + ", ".join([latex(e) for e in orthonormal]) + "\\}"
    return {
        "steps": steps, "result": result,
        "plot_data": {
            "original": [[float(x) for x in v] for v in vecs],
            "orthogonal": [[float(x) for x in u] for u in orthogonal],
            "orthonormal": [[float(x) for x in e] for e in orthonormal]
        }
    }


# ─────────────────────────────────────────────
#  CRAMER'S RULE
# ─────────────────────────────────────────────

def step_cramers_rule(A_data, b_data):
    """Solve Ax = b using Cramer's Rule with step-by-step determinant evaluation."""
    from app.modules.systems.services import parse_matrix_data as parse_m, parse_vector_string as parse_v
    A = parse_m(A_data)
    b = parse_v(b_data)
    n = A.shape[0]
    if A.shape[0] != A.shape[1]:
        raise ValueError("Cramer's Rule requires a square coefficient matrix.")
    if len(b) != n:
        raise ValueError(f"Vector b must have {n} entries to match matrix A.")
    det_A = simplify(A.det())
    if det_A == 0:
        raise ValueError("The determinant of A is 0 — Cramer's Rule does not apply (system has no unique solution).")

    steps = [
        {
            "label": "Step 1: Write the system and verify det(A) ≠ 0",
            "explanation": f"Cramer's Rule applies when $\\det(A) \\neq 0$. The coefficient matrix is $A$ ({n}×{n}):",
            "latex": f"A = {latex(A)}, \\quad b = {latex(b)}, \\quad \\det(A) = {latex(det_A)}"
        }
    ]

    solutions = []
    for i in range(n):
        Ai = A.copy()
        Ai[:, i] = b
        det_Ai = simplify(Ai.det())
        xi = simplify(det_Ai / det_A)
        solutions.append(xi)
        steps.append({
            "label": f"Step {i+2}: Compute $x_{{{i+1}}}$ using $A_{{{i+1}}}$",
            "explanation": f"Replace column {i+1} of $A$ with $b$ to form $A_{{{i+1}}}$, then $x_{{{i+1}}} = \\det(A_{{{i+1}}}) / \\det(A)$:",
            "latex": f"A_{{{i+1}}} = {latex(Ai)}, \\quad \\det(A_{{{i+1}}}) = {latex(det_Ai)}, \\quad x_{{{i+1}}} = \\frac{{{latex(det_Ai)}}}{{{latex(det_A)}}} = {latex(xi)}"
        })

    x_vec = Matrix(solutions)
    steps.append({
        "label": "Step (Final): Solution vector",
        "explanation": "The unique solution to the system is:",
        "latex": f"x = {latex(x_vec)}"
    })
    return {"steps": steps, "result": latex(x_vec)}

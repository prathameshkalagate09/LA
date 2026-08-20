import sympy as sp
from sympy import Matrix, Rational, latex, simplify, sqrt, acos, deg, eye


def parse_vector(v_input):
    """Parse vector input (list or list of lists) into a SymPy column vector Matrix."""
    if isinstance(v_input, list):
        if len(v_input) > 0 and isinstance(v_input[0], list):
            flat = [str(item[0]).strip() if isinstance(item, list) else str(item).strip() for item in v_input]
        else:
            flat = [str(item).strip() for item in v_input]
    else:
        flat = [str(v_input).strip()]

    parsed = []
    for val in flat:
        val_str = val if val else '0'
        if '/' in val_str:
            parts = val_str.split('/')
            parsed.append(Rational(int(parts[0]), int(parts[1])))
        elif '.' in val_str:
            parsed.append(sp.Float(val_str))
        else:
            try:
                parsed.append(sp.Integer(val_str))
            except Exception:
                parsed.append(sp.sympify(val_str))
    return Matrix(parsed)


def parse_matrix_data(matrix_data):
    """Parse 2D list of strings into a SymPy Matrix."""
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


def step_inner_product(u_data, v_data, matrix_W_data=None):
    """Calculate Inner Product <u,v>, Norms ||u||, ||v||, Distance d(u,v), Angle, and Cauchy-Schwarz."""
    u = parse_vector(u_data)
    v = parse_vector(v_data)

    if u.shape != v.shape:
        raise ValueError(f"Vector dimensions must match. u is {u.shape[0]}x1, v is {v.shape[0]}x1.")

    n = u.shape[0]

    # Check for weight matrix W
    if matrix_W_data:
        W = parse_matrix_data(matrix_W_data)
        if W.shape != (n, n):
            raise ValueError(f"Weight matrix W must be {n}x{n} square matrix.")
        is_weighted = True
    else:
        W = eye(n)
        is_weighted = False

    # Inner Product <u,v>_W = u^T W v
    inner_uv = simplify((u.T * W * v)[0, 0])
    inner_uu = simplify((u.T * W * u)[0, 0])
    inner_vv = simplify((v.T * W * v)[0, 0])

    norm_u = simplify(sqrt(inner_uu))
    norm_v = simplify(sqrt(inner_vv))

    # Distance d(u,v) = ||u - v||
    diff = u - v
    inner_diff = simplify((diff.T * W * diff)[0, 0])
    dist_uv = simplify(sqrt(inner_diff))

    is_orthogonal = (inner_uv == 0)

    # Angle cos(theta) = <u,v> / (||u|| * ||v||)
    cos_theta = None
    angle_deg = None
    if norm_u != 0 and norm_v != 0:
        cos_theta = simplify(inner_uv / (norm_u * norm_v))
        try:
            val_float = float(cos_theta)
            val_clamped = max(-1.0, min(1.0, val_float))
            angle_rad = sp.acos(val_clamped)
            angle_deg = float(angle_rad * 180 / sp.pi)
        except Exception:
            angle_deg = None

    steps = [
        {
            "label": "Step 1: Write input vectors and inner product definition",
            "explanation": f"Given $u, v \\in \\mathbb{{R}}^{{{n}}}$" + (f" and weight matrix $W$:" if is_weighted else ":"),
            "latex": f"u = {latex(u)}, \\quad v = {latex(v)}" + (f", \\quad W = {latex(W)}" if is_weighted else "")
        },
        {
            "label": "Step 2: Compute Inner Product $\\langle u, v \\rangle$",
            "explanation": f"The {'weighted ' if is_weighted else ''}inner product $\\langle u, v \\rangle" + ("_W = u^T W v$" if is_weighted else " = u \\cdot v$") + ":",
            "latex": f"\\langle u, v \\rangle = {latex(inner_uv)}"
        },
        {
            "label": "Step 3: Compute Vector Norms $\|u\|$ and $\|v\|$",
            "explanation": f"Norm $\|x\| = \\sqrt{{\\langle x, x \\rangle}}$:",
            "latex": f"\\|u\\| = \\sqrt{{\\langle u, u \\rangle}} = \\sqrt{{{latex(inner_uu)}}} = {latex(norm_u)}, \\quad \\|v\\| = \\sqrt{{\\langle v, v \\rangle}} = \\sqrt{{{latex(inner_vv)}}} = {latex(norm_v)}"
        },
        {
            "label": "Step 4: Compute Distance $d(u, v)$",
            "explanation": f"Distance $d(u, v) = \\|u - v\\|$:",
            "latex": f"u - v = {latex(diff)}, \\quad d(u, v) = \\sqrt{{{latex(inner_diff)}}} = {latex(dist_uv)}"
        },
        {
            "label": "Step 5: Check Orthogonality and Angle",
            "explanation": f"• **Orthogonality**: $\\langle u, v \\rangle = {latex(inner_uv)} \\implies$ {'**Orthogonal** ✓' if is_orthogonal else '**Not Orthogonal**'}. \\\\\n" +
                           (f"• **Angle $\\theta$**: $\\cos \\theta = \\frac{{\\langle u, v \\rangle}}{{\\|u\\| \\|v\\|}} = {latex(cos_theta)}$" +
                            (f" $\\implies \\theta \\approx {angle_deg:.2f}^\\circ$" if angle_deg is not None else "") if cos_theta is not None else ""),
            "latex": f"\\text{{Orthogonal: }} {'\\text{{Yes}}' if is_orthogonal else '\\text{{No}}'}" + (f", \\quad \\cos \\theta = {latex(cos_theta)}" if cos_theta is not None else "")
        },
        {
            "label": "Step 6: Verify Cauchy-Schwarz Inequality",
            "explanation": f"Cauchy-Schwarz states $|\\langle u, v \\rangle| \\le \\|u\\| \\|v\\|$:",
            "latex": f"|{latex(inner_uv)}| \\le ({latex(norm_u)})({latex(norm_v)}) \\implies {latex(abs(inner_uv))} \\le {latex(simplify(norm_u * norm_v))} \\quad \\checkmark"
        }
    ]

    res_str = f"\\langle u, v \\rangle = {latex(inner_uv)}, \\quad \\|u\\| = {latex(norm_u)}, \\quad \\|v\\| = {latex(norm_v)}, \\quad d(u,v) = {latex(dist_uv)}"
    return {"steps": steps, "result": res_str}


def step_orthogonal_projection(u_data, v_data):
    """Compute Orthogonal Projection of u onto v, proj_v(u), and orthogonal component z = u - proj_v(u)."""
    u = parse_vector(u_data)
    v = parse_vector(v_data)

    if u.shape != v.shape:
        raise ValueError(f"Vector dimensions must match. u is {u.shape[0]}x1, v is {v.shape[0]}x1.")

    dot_uv = simplify(u.dot(v))
    dot_vv = simplify(v.dot(v))

    if dot_vv == 0:
        raise ValueError("Cannot project onto the zero vector v.")

    coeff = simplify(dot_uv / dot_vv)
    proj = simplify(coeff * v)
    orth_comp = simplify(u - proj)

    # Verification: orth_comp . v = 0
    dot_verify = simplify(orth_comp.dot(v))

    steps = [
        {
            "label": "Step 1: Write input vectors",
            "explanation": "We project vector $u$ onto vector $v$:",
            "latex": f"u = {latex(u)}, \\quad v = {latex(v)}"
        },
        {
            "label": "Step 2: Compute dot products $u \\cdot v$ and $v \\cdot v$",
            "explanation": "Find scalar projections numerator and denominator:",
            "latex": f"u \\cdot v = {latex(dot_uv)}, \\quad v \\cdot v = \\|v\\|^2 = {latex(dot_vv)}"
        },
        {
            "label": "Step 3: Compute Orthogonal Projection $\\text{proj}_v(u)$",
            "explanation": "$\\text{proj}_v(u) = \\frac{u \\cdot v}{v \\cdot v} v$:",
            "latex": f"\\text{{proj}}_v(u) = \\frac{{{latex(dot_uv)}}}{{{latex(dot_vv)}}} {latex(v)} = {latex(coeff)} {latex(v)} = {latex(proj)}"
        },
        {
            "label": "Step 4: Compute Component Orthogonal to $v$",
            "explanation": "Vector $z = u - \\text{proj}_v(u)$ is orthogonal to $v$:",
            "latex": f"z = u - \\text{{proj}}_v(u) = {latex(u)} - {latex(proj)} = {latex(orth_comp)}"
        },
        {
            "label": "Step 5: Verify Orthogonality of $z$ and $v$",
            "explanation": "Verify $z \\cdot v = 0$:",
            "latex": f"z \\cdot v = {latex(orth_comp)} \\cdot {latex(v)} = {latex(dot_verify)} \\quad \\checkmark"
        }
    ]

    return {
        "steps": steps,
        "result": f"\\text{{proj}}_v(u) = {latex(proj)}, \\quad z = {latex(orth_comp)}",
        "plot_data": {
            "u": [float(x) for x in u],
            "v": [float(x) for x in v],
            "proj": [float(x) for x in proj],
            "orth": [float(x) for x in orth_comp]
        }
    }


def step_gram_schmidt(vectors_data):
    """Perform Gram-Schmidt orthogonalization on a set of linearly independent vectors."""
    vecs = [parse_vector(v) for v in vectors_data]
    n = vecs[0].shape[0]
    for i, v in enumerate(vecs[1:], 1):
        if v.shape[0] != n:
            raise ValueError("All vectors must have the same dimension.")

    steps = [
        {
            "label": "Step 1: Write input vectors",
            "explanation": f"We apply the Gram-Schmidt process to convert the {len(vecs)} given vectors into an orthogonal (and orthonormal) basis:",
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
                raise ValueError(f"Zero vector encountered during orthogonalization at step {j+1}. Vectors may be linearly dependent.")
            coeff = simplify(dot_vp / dot_pp)
            proj = simplify(coeff * prev_u)
            u = simplify(u - proj)
            proj_terms.append(f"\\frac{{{latex(dot_vp)}}}{{{latex(dot_pp)}}} u_{{{j+1}}}")

        formula_latex = f"u_{{{i+1}}} = v_{{{i+1}}}"
        if proj_terms:
            formula_latex += " - " + " - ".join(proj_terms)

        steps.append({
            "label": f"Step {i+2}: Compute orthogonal vector $u_{{{i+1}}}$",
            "explanation": f"Subtract projections of $v_{{{i+1}}}$ onto previously computed orthogonal vectors:",
            "latex": f"{formula_latex} = {latex(u)}"
        })
        orthogonal.append(u)

    # Normalize to get orthonormal basis
    orthonormal = []
    norm_terms = []
    for i, u in enumerate(orthogonal):
        mag_sq = simplify(u.dot(u))
        mag = simplify(sqrt(mag_sq))
        if mag == 0:
            raise ValueError(f"Zero vector $u_{{{i+1}}}$ encountered. Input vectors are likely linearly dependent.")
        e = simplify(u / mag)
        orthonormal.append(e)
        norm_terms.append(f"e_{{{i+1}}} = \\frac{{u_{{{i+1}}}}}{{\\|u_{{{i+1}}}\\|}} = \\frac{{{latex(u)}}}{{{latex(mag)}}} = {latex(e)}")

    steps.append({
        "label": f"Step {len(vecs)+2}: Normalize vectors to obtain Orthonormal Basis",
        "explanation": "Divide each orthogonal vector by its magnitude to obtain unit vectors:",
        "latex": " \\qquad ".join(norm_terms)
    })
    steps.append({
        "label": "Step (Final): Orthonormal Basis",
        "explanation": "The resulting set $\\{e_1, \\ldots, e_k\\}$ forms an orthonormal basis:",
        "latex": "\\left\\{" + ", ".join([f"e_{{{i+1}}} = {latex(orthonormal[i])}" for i in range(len(orthonormal))]) + "\\right\\}"
    })

    result = "\\{" + ", ".join([latex(e) for e in orthonormal]) + "\\}"
    return {
        "steps": steps,
        "result": result,
        "plot_data": {
            "original": [[float(x) for x in v] for v in vecs],
            "orthogonal": [[float(x) for x in u] for u in orthogonal],
            "orthonormal": [[float(x) for x in e] for e in orthonormal]
        }
    }

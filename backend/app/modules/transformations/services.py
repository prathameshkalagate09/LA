import sympy as sp
from sympy import Matrix, Rational, latex, simplify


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


def parse_vector_data(vec_data):
    """Parse a list of strings into a SymPy column vector."""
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


def _is_zero_vector(vec):
    return all(simplify(x) == 0 for x in vec)


def _to_float_list(vec):
    try:
        return [float(x) for x in vec]
    except Exception:
        return None


def step_linearity_verification(M_data, u_data, v_data, scalar_data):
    """Verify linearity identities T(u+v)=T(u)+T(v) and T(cu)=cT(u) for T(x)=Mx."""
    M = parse_matrix_data(M_data)
    m, n = M.shape

    u = parse_vector_data(u_data)
    v = parse_vector_data(v_data)
    if len(u) != n or len(v) != n:
        raise ValueError(f"Vectors u and v must each have dimension {n} to match matrix M ({m}x{n}).")

    c = sp.sympify(str(scalar_data).strip() or '1')

    u_plus_v = u + v
    cu = simplify(c * u)

    Tu = simplify(M * u)
    Tv = simplify(M * v)
    T_u_plus_v = simplify(M * u_plus_v)
    rhs_add = simplify(Tu + Tv)

    T_cu = simplify(M * cu)
    cTu = simplify(c * Tu)

    additivity_holds = _is_zero_vector(T_u_plus_v - rhs_add)
    homogeneity_holds = _is_zero_vector(T_cu - cTu)

    steps = [
        {
            "label": "Step 1: Define T and inputs",
            "explanation": f"Let $T: \\mathbb{{R}}^{{{n}}} \\to \\mathbb{{R}}^{{{m}}}$ be defined by $T(x)=Mx$. We test linearity using vectors $u, v$ and scalar $c$.",
            "latex": f"M={latex(M)}, \\quad u={latex(u)}, \\quad v={latex(v)}, \\quad c={latex(c)}"
        },
        {
            "label": "Step 2: Compute u+v and cu",
            "explanation": "Form the inputs used in the two linearity identities.",
            "latex": f"u+v={latex(u_plus_v)}, \\quad cu={latex(cu)}"
        },
        {
            "label": "Step 3: Apply T to each required vector",
            "explanation": "Compute all transformed vectors needed for both comparisons.",
            "latex": f"T(u)={latex(Tu)},\\;T(v)={latex(Tv)},\\;T(u+v)={latex(T_u_plus_v)},\\;T(cu)={latex(T_cu)}"
        },
        {
            "label": "Step 4: Verify additivity",
            "explanation": "Compare the left and right sides of $T(u+v)=T(u)+T(v)$.",
            "latex": f"T(u+v)={latex(T_u_plus_v)}, \\quad T(u)+T(v)={latex(rhs_add)} \\Rightarrow {latex(T_u_plus_v)} {'=' if additivity_holds else '\\neq'} {latex(rhs_add)}"
        },
        {
            "label": "Step 5: Verify homogeneity",
            "explanation": "Compare the left and right sides of $T(cu)=cT(u)$.",
            "latex": f"T(cu)={latex(T_cu)}, \\quad cT(u)={latex(cTu)} \\Rightarrow {latex(T_cu)} {'=' if homogeneity_holds else '\\neq'} {latex(cTu)}"
        },
        {
            "label": "Step 6: Conclusion",
            "explanation": "A transformation is linear iff both additivity and homogeneity hold.",
            "latex": f"\\text{{Additivity: }} {'\\text{True}' if additivity_holds else '\\text{False}'}, \\quad \\text{{Homogeneity: }} {'\\text{True}' if homogeneity_holds else '\\text{False}'}"
        }
    ]

    domain_dim_supported = n in (2, 3)
    codomain_dim_supported = m in (2, 3)

    plot_data = None
    domain_vectors = {
        "u": _to_float_list(u),
        "v": _to_float_list(v),
        "u_plus_v": _to_float_list(u_plus_v),
        "cu": _to_float_list(cu),
    }
    codomain_vectors = {
        "Tu": _to_float_list(Tu),
        "Tv": _to_float_list(Tv),
        "T_u_plus_v": _to_float_list(T_u_plus_v),
        "Tu_plus_Tv": _to_float_list(rhs_add),
        "T_cu": _to_float_list(T_cu),
        "cTu": _to_float_list(cTu),
    }

    if domain_dim_supported and codomain_dim_supported and all(v is not None for v in domain_vectors.values()) and all(v is not None for v in codomain_vectors.values()):
        plot_data = {
            "domain": {
                "dimension": n,
                **domain_vectors
            },
            "codomain": {
                "dimension": m,
                **codomain_vectors
            }
        }

    is_linear = additivity_holds and homogeneity_holds
    result = "\\text{Linear}" if is_linear else "\\text{Not Linear}"
    return {
        "steps": steps,
        "result": result,
        "checks": {
            "additivity": additivity_holds,
            "homogeneity": homogeneity_holds,
            "is_linear": is_linear
        },
        "plot_data": plot_data
    }

"""Prepare entered formulas and explain numerical parameterization."""

from expressions import (evaluate, field_function, parameter_function,
                         parse_expression)
from integration import (finite_number, line_integral_parametric,
                         parameter_integrand, point_values)


def build_problem(dimension, coordinate_texts, derivative_texts, field_texts):
    """Turn each entered formula into an ordinary Python function."""
    if dimension not in (2, 3):
        raise ValueError("Dimension must be 2 or 3.")
    if (len(coordinate_texts) != dimension
            or len(derivative_texts) != dimension):
        raise ValueError("Enter one coordinate and derivative per axis.")
    coordinates = []
    derivatives = []
    fields = []
    for text in coordinate_texts:
        coordinates.append(parameter_function(text))
    for text in derivative_texts:
        derivatives.append(parameter_function(text, 20000))
    for text in field_texts:
        fields.append(field_function(text, dimension))
    return coordinates, derivatives, fields


def substitute(expression, coordinate_texts):
    """Replace whole coordinate names by their parameter expressions."""
    result = ""
    i = 0
    while i < len(expression):
        if expression[i].isalpha():
            start = i
            while i < len(expression) and expression[i].isalpha():
                i += 1
            name = expression[start:i]
            if name in ["x", "y", "z"]:
                index = ["x", "y", "z"].index(name)
                result += "(" + coordinate_texts[index] + ")"
            else:
                result += name
        else:
            result += expression[i]
            i += 1
    return result


def solution_steps(kind, coordinate_texts, derivative_texts, field_texts,
                   coordinates, derivatives, fields, a, b, n, result):
    """Explain substitution and show actual sampled trapezoid values."""
    dimension = len(coordinates)
    axes = ["x", "y", "z"][:dimension]
    text = "1. PARAMETERIZATION\n"
    for i in range(dimension):
        text += f"{axes[i]}(t) = {coordinate_texts[i]}\n"
    text += f"Traversal: t from {a:.12g} to {b:.12g}.\n\n"
    text += "2. DERIVATIVES AND RULES\n"
    text += ("Rules: (t^m)' = m*t^(m-1); (sin t)' = cos t;\n"
             "(cos t)' = -sin t; (exp t)' = exp t.\n"
             "Constant: c' = 0; sum: (u+v)' = u'+v'.\n"
             "Product: (u*v)' = u'*v + u*v'.\n"
             "Quotient: (u/v)' = (u'*v-u*v')/v^2.\n"
             "Chain: (F(u(t)))' = F'(u(t))*u'(t).\n")
    for i in range(dimension):
        text += f"{axes[i]}'(t) = {derivative_texts[i]} (entered)\n"
    text += "Derivatives are supplied by you, not automatically proved.\n\n"
    text += "3. SUBSTITUTE INTO THE LINE INTEGRAL\n"
    if kind == "first":
        text += "I1 = integral_C f ds; ds is nonnegative arc length.\n"
        speed_terms = []
        for derivative in derivative_texts:
            speed_terms.append("(" + derivative + ")^2")
        speed = "sqrt(" + " + ".join(speed_terms) + ")"
        density = substitute(field_texts[0], coordinate_texts)
        text += "ds = " + speed + " |dt|\n"
        text += "f(r(t)) = " + density + "\n"
        text += "g(t) = (" + density + ") * " + speed + "\n"
        lower = min(a, b)
        upper = max(a, b)
        text += "I1 = integral g(t) dt with sorted bounds; "
        text += "reversing traversal preserves the value.\n"
    else:
        text += "I2 = integral_C P dx + Q dy"
        if dimension == 3:
            text += " + R dz"
        text += "\n"
        terms = []
        for i in range(dimension):
            component = substitute(field_texts[i], coordinate_texts)
            text += f"{['P', 'Q', 'R'][i]}(r(t)) = {component}\n"
            text += f"d{axes[i]} = ({derivative_texts[i]}) dt\n"
            terms.append("(" + component + ")*(" + derivative_texts[i]
                         + ")")
        text += "g(t) = " + " + ".join(terms) + "\n"
        lower = a
        upper = b
        text += "I2 = integral g(t) dt; signed bounds preserve direction.\n"
    text += f"Integral bounds used: [{lower:.12g}, {upper:.12g}].\n\n"
    text += "4. COMPOSITE TRAPEZOIDAL RULE\n"
    h = (upper - lower) / n
    text += f"n = {n}; h = (b_used-a_used)/n = {h:.12g}\n"
    text += "t_i = a_used + i*h\n"
    text += "T = h*[g(t_0)/2 + sum(g(t_i), i=1..n-1) + g(t_n)/2]\n"
    text += "Each interior node belongs to two trapezoids; endpoints to one.\n"
    integrand = parameter_integrand(kind, coordinates, derivatives, fields)
    indices = [0]
    for i in [1, 2, n - 1, n]:
        if 0 <= i <= n and i not in indices:
            indices.append(i)
    indices.sort()
    text += "\nSelected actual nodes (not the entire partition):\n"
    text += "i | t_i | r(t_i) | g(t_i)\n"
    for i in indices:
        t = lower + i * h
        if i == n:
            t = upper
        point = point_values(coordinates, t)
        point_text = []
        for value in point:
            point_text.append(f"{value:.8g}")
        text += (f"{i} | {t:.8g} | ({', '.join(point_text)})"
                 f" | {integrand(t):.12g}\n")
    text += "\nFirst trapezoid contributions h*(g(t_i)+g(t_(i+1)))/2:\n"
    for i in range(min(3, n)):
        left = lower + i * h
        right = lower + (i + 1) * h
        if i + 1 == n:
            right = upper
        contribution = h * (integrand(left) / 2 + integrand(right) / 2)
        text += f"Panel {i + 1}: {contribution:.12g}\n"
    if n > 3:
        text += f"The remaining {n - 3} panels are included in the result.\n"
    text += f"\n5. NUMERICAL RESULT\nT = {result:.12g}\n"
    text += ("This is numerical quadrature, not a symbolic antiderivative.\n"
             "For g with continuous second derivative, error is O(h^2).")
    return text


def solve_custom(kind, dimension, coordinate_texts, derivative_texts,
                 field_texts, a, b, n, exact_text=""):
    """Build, integrate and explain a user-entered mathematical problem."""
    coordinates, derivatives, fields = build_problem(
        dimension, coordinate_texts, derivative_texts, field_texts)
    value = line_integral_parametric(
        kind, coordinates, derivatives, fields, a, b, n)
    summary = (f"Result: {value:.12g}\nDimension: {dimension}D\n"
               f"Traversal: {a:.12g} -> {b:.12g}; n = {n}\n"
               f"Signed traversal step: {(b - a) / n:.12g}\n")
    if a == b:
        summary += "Direction: stationary (zero interval)\n"
    elif b > a:
        summary += "Direction: increasing parameter\n"
    else:
        summary += "Direction: decreasing parameter\n"
    if exact_text.strip():
        parsed = parse_expression(exact_text, [])
        exact = finite_number(evaluate(parsed, [], []))
        summary += (f"User-supplied exact reference: {exact:.12g}\n"
                    f"Absolute difference: {abs(value - exact):.6g}\n"
                    "The reference is supplied by you, not proved by the app.")
    else:
        summary += "Exact value: not supplied for this custom problem."
    steps = solution_steps(
        kind, coordinate_texts, derivative_texts, field_texts,
        coordinates, derivatives, fields, a, b, n, value)
    return summary, steps, coordinates, derivatives, fields

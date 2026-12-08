"""Solve structured conditions with our own limited calculus rules."""

from analytic_rules import antiderivative, polynomial_coefficients
from custom_problem import build_problem, solution_steps, substitute
from differentiation import (binary, differentiate, number_text,
                             simplify_expression)
from expressions import evaluate, parameter_function, parse_expression
from integration import finite_number, line_integral_parametric


def constant_expression(text):
    """Read a numeric condition such as 2*pi or sqrt(2)."""
    return evaluate(parse_expression(text, []), [], [])


def read_point(text, dimension):
    """Read comma-separated point coordinates, including constant formulas."""
    text = text.strip()
    if text.startswith("(") and text.endswith(")"):
        depth = 0
        closing = -1
        for i in range(len(text)):
            if text[i] == "(":
                depth += 1
            elif text[i] == ")":
                depth -= 1
                if depth == 0:
                    closing = i
                    break
        if closing == len(text) - 1:
            text = text[1:-1]
    parts = text.split(",")
    if len(parts) != dimension:
        raise ValueError(f"Enter {dimension} comma-separated coordinates.")
    values = []
    for part in parts:
        values.append(constant_expression(part.strip()))
    return values


def prepare_path(mode, dimension, coordinates, point_a, point_b,
                 graph_y, graph_z, center, radius, a, b):
    """Derive a parameterization from the selected geometric conditions."""
    if dimension not in (2, 3):
        raise ValueError("Choose 2D or 3D.")
    if mode == "segment":
        start = read_point(point_a, dimension)
        end = read_point(point_b, dimension)
        result = []
        for i in range(dimension):
            displacement = number_text(end[i] - start[i])
            result.append(binary("+", number_text(start[i]),
                                 binary("*", displacement, "t")))
        rule = "Segment rule: r(t)=A+t*(B-A), 0<=t<=1."
        return result, 0.0, 1.0, rule
    if mode == "graph":
        result = ["t"]
        for formula in [graph_y, graph_z][:dimension - 1]:
            parse_expression(formula, ["x"])
            result.append(substitute(formula, ["t"]))
        rule = "Graph rule: set x=t, then y=phi(t), z=psi(t) if 3D."
    elif mode == "circle":
        origin = read_point(center, dimension)
        r = constant_expression(radius)
        if r <= 0:
            raise ValueError("Circle radius must be positive.")
        result = [binary("+", number_text(origin[0]),
                         binary("*", number_text(r), "cos(t)")),
                  binary("+", number_text(origin[1]),
                         binary("*", number_text(r), "sin(t)"))]
        if dimension == 3:
            result.append(number_text(origin[2]))
        rule = "Circle rule: x=cx+r*cos(t), y=cy+r*sin(t); z=cz in 3D."
    elif mode == "parametric":
        if len(coordinates) != dimension:
            raise ValueError("Supply one coordinate per dimension.")
        result = coordinates[:dimension]
        rule = "The given parameterization is used directly."
    else:
        raise ValueError("Choose a supported path description.")
    return result, constant_expression(a), constant_expression(b), rule


def transformed_formula(kind, coordinates, derivatives, fields):
    """Substitute and simplify the actual one-variable integrand."""
    if kind == "first":
        speed_squared = "0"
        for derivative in derivatives:
            term = simplify_expression("(" + derivative + ")^2")
            speed_squared = binary("+", speed_squared, term)
        speed = simplify_expression("sqrt(" + speed_squared + ")")
        density = simplify_expression(substitute(fields[0], coordinates))
        return simplify_expression(binary("*", density, speed))
    result = "0"
    for i in range(len(coordinates)):
        component = simplify_expression(substitute(fields[i], coordinates))
        term = simplify_expression(binary("*", component, derivatives[i]))
        result = binary("+", result, term)
    return simplify_expression(result)


def polynomial_text(coefficients):
    """Format polynomial coefficients in ascending powers of t."""
    terms = []
    for power in range(len(coefficients)):
        coefficient = coefficients[power]
        if coefficient == 0:
            continue
        magnitude = format(abs(coefficient), ".12g")
        if power == 0:
            term = magnitude
        else:
            variable = "t" if power == 1 else f"t^{power}"
            term = variable if abs(coefficient) == 1 else (
                magnitude + "*" + variable)
        if not terms:
            terms.append(("-" if coefficient < 0 else "") + term)
        else:
            terms.append((" - " if coefficient < 0 else " + ") + term)
    return "".join(terms) if terms else "0"


def analytic_verification(g, lower, upper, kind):
    """Apply a limited primitive rule without hiding the numerical result."""
    try:
        primitive, rule = antiderivative(g)
        if primitive is None:
            return None, rule + "\nThe numerical result above remains valid."
        first = min(lower, upper) if kind == "first" else lower
        last = max(lower, upper) if kind == "first" else upper
        function = parameter_function(primitive, 100000)
        first_value = function(first)
        last_value = function(last)
        analytic = finite_number(last_value - first_value)
        explanation = rule + f"\nA(t) = {primitive} + C\n"
        explanation += "Newton-Leibniz rule: I = A(b_used)-A(a_used).\n"
        explanation += (f"I = {last_value:.12g} - ({first_value:.12g})"
                        f" = {analytic:.12g}\n")
        explanation += "Constants and analytic formula use floating point."
        return analytic, explanation
    except (ValueError, ArithmeticError) as error:
        return None, "Analytic verification unavailable: " + str(error)


def solve_conditions(kind, dimension, mode, coordinates, fields, n,
                     a="0", b="1", point_a="0,0", point_b="1,1",
                     graph_y="x^2", graph_z="0", center="0,0",
                     radius="1"):
    """Find a path, derivatives, quadrature and a supported primitive."""
    coordinates, lower, upper, path_rule = prepare_path(
        mode, dimension, coordinates, point_a, point_b,
        graph_y, graph_z, center, radius, a, b)
    derivatives = []
    derivative_steps = "2. AUTOMATIC DIFFERENTIATION\n"
    axes = ["x", "y", "z"]
    for i in range(dimension):
        derivative, rules = differentiate(coordinates[i])
        derivatives.append(derivative)
        derivative_steps += f"\n{axes[i]}(t) = {coordinates[i]}\n"
        for rule in rules:
            derivative_steps += rule + "\n"
        derivative_steps += f"Therefore {axes[i]}'(t) = {derivative}\n"
    functions, tangents, field_functions = build_problem(
        dimension, coordinates, derivatives, fields)
    numeric = line_integral_parametric(
        kind, functions, tangents, field_functions, lower, upper, n)
    summary = (f"Result: {numeric:.12g}\nDimension: {dimension}D\n"
               f"Traversal: {lower:.12g} -> {upper:.12g}; n = {n}\n"
               f"Signed traversal step: {(upper - lower) / n:.12g}")
    steps = solution_steps(
        kind, coordinates, derivatives, fields, functions, tangents,
        field_functions, lower, upper, n, numeric)
    start = steps.index("2. DERIVATIVES AND RULES")
    end = steps.index("3. SUBSTITUTE INTO THE LINE INTEGRAL")
    steps = steps[:start] + derivative_steps + "\n" + steps[end:]
    given = "GIVEN DATA\n"
    field_names = ["f"] if kind == "first" else ["P", "Q", "R"]
    for i in range(len(fields)):
        given += field_names[i] + " = " + fields[i] + "\n"
    if mode == "segment":
        given += "Segment from A=(" + point_a + ") to B=(" + point_b + ").\n"
    elif mode == "graph":
        given += "Curve: y=" + graph_y
        if dimension == 3:
            given += ", z=" + graph_z
        given += "; x from " + a + " to " + b + ".\n"
    elif mode == "circle":
        given += "Circle center=(" + center + "), radius=" + radius + ".\n"
    else:
        given += "Curve supplied in parametric form.\n"
    steps = given + "\nGIVEN PATH: " + path_rule + "\n\n" + steps
    steps = steps.replace(
        "This is numerical quadrature, not a symbolic antiderivative.",
        "The numerical value above uses trapezoids. "
        "Supported analytic verification follows below.")
    g = transformed_formula(kind, coordinates, derivatives, fields)
    symbolic = "\n\n6. SIMPLIFIED INTEGRAND AND ANALYTIC RULES\n"
    coefficients = polynomial_coefficients(g)
    if coefficients is None:
        symbolic += "g(t) = " + g + "\n"
    else:
        symbolic += ("After collecting like powers of t: g(t) = "
                     + polynomial_text(coefficients) + "\n")
    symbolic += "Simplification: constants, 0/1 identities, "
    symbolic += "u*u=u^2 and sin(u)^2+cos(u)^2=1 when matched.\n"
    analytic, explanation = analytic_verification(g, lower, upper, kind)
    symbolic += explanation
    if analytic is None:
        summary += "\nAnalytic result: not found by the supported rules."
    else:
        summary += f"\nAnalytic result (supported rule): {analytic:.12g}"
        summary += f"\nAbsolute difference: {abs(numeric - analytic):.6g}"
    steps += symbolic
    return summary, steps, functions, tangents, field_functions

"""Line integrals using one hand-written trapezoidal rule."""

import math


def finite_number(value):
    """Reject non-real, boolean and non-finite values."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Expected a real number.")
    if not math.isfinite(value):
        raise ValueError("All numbers and computed values must be finite.")
    return value


def validate_inputs(a, b, n):
    """Check finite bounds and a positive integer interval count."""
    finite_number(a)
    finite_number(b)
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer.")
    finite_number(b - a)


def trapezoidal_rule(function, a, b, n):
    """Approximate an oriented integral on [a, b]."""
    validate_inputs(a, b, n)
    if not callable(function):
        raise ValueError("The integrand must be a function.")
    if a == b:
        finite_number(function(a))
        return 0.0
    h = (b - a) / n
    finite_number(h)
    if h == 0:
        raise ValueError("Step too small for floating-point arithmetic.")
    left_value = finite_number(function(a))
    right_value = finite_number(function(b))
    total = left_value / 2 + right_value / 2
    for i in range(1, n):
        t = a + i * h
        value = finite_number(function(t))
        total += value
        finite_number(total)
    return finite_number(h * total)


def line_integral_first(f, x, y, dx, dy, a, b, n):
    """Integrate scalar density against nonnegative arc length."""
    return line_integral_parametric(
        "first", [x, y], [dx, dy], [f], a, b, n)


def line_integral_second(p, q, x, y, dx, dy, a, b, n):
    """Integrate the dot product of field and tangent."""
    return line_integral_parametric(
        "second", [x, y], [dx, dy], [p, q], a, b, n)


def point_values(functions, t):
    """Evaluate a coordinate or derivative list at parameter t."""
    values = []
    for function in functions:
        values.append(finite_number(function(t)))
    return values


def field_value(function, point):
    """Evaluate a scalar or vector component in two or three dimensions."""
    if len(point) == 2:
        return finite_number(function(point[0], point[1]))
    return finite_number(function(point[0], point[1], point[2]))


def parameter_integrand(kind, coordinates, derivatives, fields):
    """Build g(t) = density*speed or the field/tangent dot product."""
    def integrand(t):
        """Substitute one parameter value in the line-integral formula."""
        point = point_values(coordinates, t)
        tangent = point_values(derivatives, t)
        total = 0.0
        if kind == "first":
            for value in tangent:
                total += value * value
            speed = math.sqrt(finite_number(total))
            return finite_number(field_value(fields[0], point) * speed)
        for i in range(len(point)):
            total += field_value(fields[i], point) * tangent[i]
        return finite_number(total)

    return integrand


def line_integral_parametric(kind, coordinates, derivatives, fields,
                             a, b, n):
    """Integrate a manually defined smooth curve in 2D or 3D."""
    validate_inputs(a, b, n)
    if kind not in ("first", "second"):
        raise ValueError("Choose first or second kind.")
    dimension = len(coordinates)
    if dimension not in (2, 3) or len(derivatives) != dimension:
        raise ValueError("Supply 2 or 3 coordinates and their derivatives.")
    expected = 1 if kind == "first" else dimension
    if len(fields) != expected:
        raise ValueError("Supply one scalar or one component per axis.")
    # Arc length is nonnegative; the field itself may have either sign.
    if kind == "first" and a > b:
        a, b = b, a
    integrand = parameter_integrand(kind, coordinates, derivatives, fields)
    return trapezoidal_rule(integrand, a, b, n)


def square(t):
    """Return the convergence benchmark t squared."""
    return t * t


def exact_value(kind, curve, field, a, b):
    """Return a known analytic value, or None for an unlisted case."""
    finite_number(a)
    finite_number(b)
    if a == b:
        return 0.0
    if kind == "first":
        lower = min(a, b)
        upper = max(a, b)
        if curve == "line":
            if field == "one":
                return math.sqrt(2) * (upper - lower)
            if field == "sum":
                return math.sqrt(2) * (upper ** 2 - lower ** 2)
            if field == "squares":
                return 2 * math.sqrt(2) * (upper ** 3 - lower ** 3) / 3
        if curve == "circle":
            if field in ("one", "squares"):
                return upper - lower
            if field == "sum":
                return (math.sin(upper) - math.cos(upper)
                        - math.sin(lower) + math.cos(lower))
        if curve == "parabola" and field == "one":
            return parabola_primitive(upper) - parabola_primitive(lower)
    if kind == "second":
        if field == "constant":
            if curve == "circle":
                return math.cos(b) - math.cos(a)
            return b - a
        if field == "radial":
            if curve == "circle":
                return 0.0
            if curve == "line":
                return b ** 2 - a ** 2
            if curve == "parabola":
                return (b ** 2 + b ** 4 - a ** 2 - a ** 4) / 2
        if field == "rotation":
            if curve == "circle":
                return b - a
            if curve == "line":
                return 0.0
            if curve == "parabola":
                return (b ** 3 - a ** 3) / 3
    return None


def parabola_primitive(t):
    """Antiderivative of sqrt(1 + 4*t*t)."""
    return t * math.sqrt(1 + 4 * t * t) / 2 + math.asinh(2 * t) / 4


def step_size(a, b, n):
    """Return the signed parameter step, including reverse traversal."""
    validate_inputs(a, b, n)
    return (b - a) / n

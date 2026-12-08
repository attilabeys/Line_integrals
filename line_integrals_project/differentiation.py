"""A limited symbolic differentiator written with lists and calculus rules."""

from expressions import FUNCTIONS, apply_function, parse_expression
from integration import finite_number


def number_text(value):
    """Represent a finite constant as a formula readable by our parser."""
    return repr(float(finite_number(value)))


def constant_value(text):
    """Recognize a plain numeric constant, or return None."""
    try:
        return float(text)
    except ValueError:
        return None


def binary(operator, left, right):
    """Build an expression with constant folding and elementary identities."""
    if operator == "*" and left.startswith("-(") and right.startswith("-("):
        left = left[2:-1]
        right = right[2:-1]
    if operator == "^" and constant_value(right) == 2:
        if left.startswith("-("):
            left = left[2:-1]
    a = constant_value(left)
    b = constant_value(right)
    if a is not None and b is not None:
        if operator == "+":
            return number_text(a + b)
        if operator == "-":
            return number_text(a - b)
        if operator == "*":
            return number_text(a * b)
        if operator == "/":
            return number_text(a / b)
        return number_text(a ** b)
    if operator == "+":
        l_kind, l_arg = trig_square(left)
        r_kind, r_arg = trig_square(right)
        if (l_arg is not None and l_arg == r_arg
                and [l_kind, r_kind] in [["sin", "cos"], ["cos", "sin"]]):
            return "1"
        if a == 0:
            return right
        if b == 0:
            return left
    if operator == "-":
        if b == 0:
            return left
        if left == right:
            return "0"
    if operator == "*":
        if a == 0 or b == 0:
            return "0"
        if a == 1:
            return right
        if b == 1:
            return left
        if left == right:
            return "(" + left + ")^(2)"
    if operator == "/" and b == 1:
        return left
    if operator == "^":
        if b == 0:
            return "1"
        if b == 1:
            return left
        if b == 2:
            return "(" + left + ")^(2)"
    return "(" + left + ")" + operator + "(" + right + ")"


def negate(text):
    """Negate a formula without executing Python code."""
    value = constant_value(text)
    if value is not None:
        return number_text(-value)
    if text.startswith("-("):
        return text[2:-1]
    return "-(" + text + ")"


def trig_square(text):
    """Recognize the exact canonical shape of sin(u)^2 or cos(u)^2."""
    for name in ["sin", "cos"]:
        prefix = "(" + name + "("
        suffix = "))^(2)"
        if text.startswith(prefix) and text.endswith(suffix):
            return name, text[len(prefix):-len(suffix)]
    return None, None


def simplify_expression(expression):
    """Apply only explicit identities and constant folding, iteratively."""
    stack = []
    for token in parse_expression(expression, ["t"], 100000):
        if isinstance(token, float):
            stack.append(number_text(token))
        elif token in ("t", "pi", "e"):
            stack.append(token)
        elif token == "neg":
            stack.append(negate(stack.pop()))
        elif token in FUNCTIONS:
            u = stack.pop()
            value = constant_value(u)
            if value is not None:
                stack.append(number_text(apply_function(token, value)))
            else:
                stack.append(token + "(" + u + ")")
        else:
            right = stack.pop()
            left = stack.pop()
            stack.append(binary(token, left, right))
    return stack[0]


def outer_derivative(name, u):
    """Return F'(u) for a supported elementary function F."""
    if name == "sin":
        return "cos(" + u + ")"
    if name == "cos":
        return "-sin(" + u + ")"
    if name == "tan":
        return "1/(cos(" + u + ")^2)"
    if name == "sqrt":
        return "1/(2*sqrt(" + u + "))"
    if name == "exp":
        return "exp(" + u + ")"
    if name in ("log", "ln"):
        return "1/(" + u + ")"
    if name == "asin":
        return "1/sqrt(1-(" + u + ")^2)"
    if name == "acos":
        return "-1/sqrt(1-(" + u + ")^2)"
    if name == "atan":
        return "1/(1+(" + u + ")^2)"
    if name == "sinh":
        return "cosh(" + u + ")"
    if name == "cosh":
        return "sinh(" + u + ")"
    if name == "tanh":
        return "1/(cosh(" + u + ")^2)"
    if name == "asinh":
        return "1/sqrt(1+(" + u + ")^2)"
    # abs has a corner at zero and needs piecewise reasoning.
    raise ValueError("Automatic differentiation does not support abs(t). "
                     "Split the curve into smooth pieces instead.")


def differentiate(expression):
    """Return a derivative formula and the actual rules used, no recursion."""
    parsed = parse_expression(expression, ["t"])
    stack = []
    steps = []
    for token in parsed:
        if isinstance(token, float):
            stack.append([number_text(token), "0"])
        elif token in ("pi", "e"):
            stack.append([token, "0"])
        elif token == "t":
            stack.append(["t", "1"])
        elif token == "neg":
            u, du = stack.pop()
            result = negate(du)
            stack.append([negate(u), result])
            steps.append(f"Minus rule: d(-({u}))/dt = {result}")
        elif token in FUNCTIONS:
            u, du = stack.pop()
            if constant_value(du) == 0:
                result = "0"
                rule = "Constant rule"
            else:
                result = binary("*", outer_derivative(token, u), du)
                rule = "Chain rule: F'(u)*u'"
            stack.append([token + "(" + u + ")", result])
            steps.append(f"{rule}: d({token}({u}))/dt = {result}")
        else:
            v, dv = stack.pop()
            u, du = stack.pop()
            if token in ("+", "-"):
                result = binary(token, du, dv)
                rule = "Sum/difference rule"
            elif token == "*":
                result = binary("+", binary("*", du, v),
                                binary("*", u, dv))
                rule = "Product rule: u'*v+u*v'"
            elif token == "/":
                numerator = binary("-", binary("*", du, v),
                                   binary("*", u, dv))
                result = binary("/", numerator, binary("^", v, "2"))
                rule = "Quotient rule: (u'*v-u*v')/v^2"
            elif constant_value(dv) == 0:
                if constant_value(du) == 0 or constant_value(v) == 0:
                    result = "0"
                else:
                    power = binary("^", u, binary("-", v, "1"))
                    result = binary("*", binary("*", v, power), du)
                rule = "Power + chain rule: v*u^(v-1)*u' (v constant)"
            else:
                terms = binary("+", binary("*", dv, "ln(" + u + ")"),
                               binary("*", v, binary("/", du, u)))
                result = binary("*", binary("^", u, v), terms)
                rule = "Variable power rule (requires positive base)"
            original = binary(token, u, v)
            stack.append([original, result])
            steps.append(f"{rule}: d({original})/dt = {result}")
        if len(stack[-1][1]) > 15000:
            raise ValueError("Derivative is too complex for this solver.")
    original, derivative = stack[0]
    if not steps:
        steps.append("Basic rule: d(t)/dt=1; d(constant)/dt=0.")
    return simplify_expression(derivative), steps

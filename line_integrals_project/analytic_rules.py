"""Limited antiderivatives: polynomials and one elementary linear argument."""

import math

from differentiation import binary, number_text
from expressions import FUNCTIONS, apply_function, parse_expression
from integration import finite_number


def polynomial_product(left, right):
    """Multiply coefficient lists in ascending powers of t."""
    if len(left) + len(right) > 32:
        return None
    result = [0.0] * (len(left) + len(right) - 1)
    for i in range(len(left)):
        for j in range(len(right)):
            result[i + j] += left[i] * right[j]
    return result


def polynomial_coefficients(expression):
    """Recognize a polynomial using list arithmetic; otherwise return None."""
    parsed = parse_expression(expression, ["t"], 100000)
    stack = []
    for token in parsed:
        if isinstance(token, float):
            stack.append([token])
        elif token in ("pi", "e"):
            stack.append([math.pi if token == "pi" else math.e])
        elif token == "t":
            stack.append([0.0, 1.0])
        elif token == "neg" or token in FUNCTIONS:
            value = stack.pop()
            if value is None:
                result = None
            elif token == "neg":
                result = []
                for coefficient in value:
                    result.append(-coefficient)
            elif len(value) == 1:
                result = [finite_number(apply_function(token, value[0]))]
            else:
                result = None
            stack.append(result)
        else:
            right = stack.pop()
            left = stack.pop()
            result = None
            if left is not None and right is not None:
                if token in ("+", "-"):
                    result = [0.0] * max(len(left), len(right))
                    for i in range(len(left)):
                        result[i] += left[i]
                    for i in range(len(right)):
                        if token == "+":
                            result[i] += right[i]
                        else:
                            result[i] -= right[i]
                elif token == "*":
                    result = polynomial_product(left, right)
                elif token == "/" and len(right) == 1 and right[0] != 0:
                    result = []
                    for coefficient in left:
                        result.append(coefficient / right[0])
                elif token == "^" and len(right) == 1:
                    power = right[0]
                    if power == int(power) and 0 <= power <= 30:
                        result = [1.0]
                        for i in range(int(power)):
                            result = polynomial_product(result, left)
                            if result is None:
                                break
            if result is not None:
                while len(result) > 1 and result[-1] == 0:
                    result.pop()
                for coefficient in result:
                    finite_number(coefficient)
            stack.append(result)
    return stack[0]


def polynomial_antiderivative(coefficients):
    """Integrate each coefficient with the power rule."""
    result = "0"
    for i in range(len(coefficients)):
        if coefficients[i] != 0:
            coefficient = number_text(coefficients[i] / (i + 1))
            term = binary("*", coefficient, binary("^", "t", str(i + 1)))
            result = binary("+", result, term)
    return result


def antiderivative(expression):
    """Find a primitive only when an explicitly supported rule applies."""
    coefficients = polynomial_coefficients(expression)
    if coefficients is not None:
        return (polynomial_antiderivative(coefficients),
                "Power rule: integrate c*t^k as c*t^(k+1)/(k+1).")
    # Recognize exactly F(a*t+b) for sin, cos, or exp.
    parsed = parse_expression(expression, ["t"], 100000)
    if parsed[-1] in ("sin", "cos", "exp", "sqrt"):
        name = parsed[-1]
        # Recover the argument as infix with a stack.
        stack = []
        for token in parsed[:-1]:
            if isinstance(token, float):
                stack.append(number_text(token))
            elif token in ("t", "pi", "e"):
                stack.append(token)
            elif token == "neg":
                stack.append("-(" + stack.pop() + ")")
            elif token in FUNCTIONS:
                stack.append(token + "(" + stack.pop() + ")")
            else:
                right = stack.pop()
                left = stack.pop()
                stack.append(binary(token, left, right))
        argument = stack[0]
        coefficients = polynomial_coefficients(argument)
        if (name == "sqrt" and coefficients is not None
                and len(coefficients) == 3 and coefficients[1] == 0
                and coefficients[0] > 0 and coefficients[2] > 0):
            a = coefficients[0]
            b = coefficients[2]
            term = "t*sqrt(" + argument + ")/2"
            factor = number_text(a / (2 * math.sqrt(b)))
            inner = number_text(math.sqrt(b / a)) + "*t"
            primitive = term + "+(" + factor + ")*asinh(" + inner + ")"
            return (primitive, "Arc-length rule for sqrt(A+B*t^2), "
                    "A>0, B>0, using asinh.")
        if name == "sqrt":
            return None, "No supported square-root primitive rule applies."
        if coefficients is not None and len(coefficients) == 2:
            slope = coefficients[1]
            if slope != 0:
                if name == "sin":
                    primitive = "-cos(" + argument + ")"
                elif name == "cos":
                    primitive = "sin(" + argument + ")"
                else:
                    primitive = "exp(" + argument + ")"
                return (binary("/", primitive, number_text(slope)),
                        "Linear substitution: integrate F(a*t+b) "
                        "using its primitive divided by a.")
    return None, "No antiderivative rule in this limited solver applies."

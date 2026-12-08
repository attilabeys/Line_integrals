"""Read mathematical expressions with two stacks, without Python execution."""

import math

from integration import finite_number


FUNCTIONS = ["sin", "cos", "tan", "sqrt", "exp", "log", "ln", "abs",
             "asin", "acos", "atan", "sinh", "cosh", "tanh", "asinh"]


def tokenize(expression, max_length=500):
    """Split a formula into numbers, names, operators and parentheses."""
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("Enter a mathematical expression.")
    if len(expression) > max_length:
        raise ValueError(f"Expression exceeds {max_length} characters.")
    tokens = []
    i = 0
    while i < len(expression):
        char = expression[i]
        if char.isspace():
            i += 1
        elif char.isdigit() or char == ".":
            start = i
            while i < len(expression) and (
                    expression[i].isdigit() or expression[i] == "."):
                i += 1
            if i < len(expression) and expression[i] in "eE":
                i += 1
                if i < len(expression) and expression[i] in "+-":
                    i += 1
                while i < len(expression) and expression[i].isdigit():
                    i += 1
            number = float(expression[start:i])
            tokens.append(finite_number(number))
        elif char.isalpha():
            start = i
            while i < len(expression) and expression[i].isalpha():
                i += 1
            tokens.append(expression[start:i])
        elif expression[i:i + 2] == "**":
            tokens.append("^")
            i += 2
        elif char in "+-*/^()":
            tokens.append(char)
            i += 1
        else:
            raise ValueError("Unsupported character: " + char)
    return tokens


def priority(operator):
    """Return operator precedence: power, unary minus, product, sum."""
    if operator == "^":
        return 4
    if operator == "neg":
        return 3
    if operator in ("*", "/"):
        return 2
    return 1


def parse_expression(expression, variables, max_length=500):
    """Convert infix notation to a postfix list using operator rules."""
    tokens = tokenize(expression, max_length)
    output = []
    operators = []
    need_value = True
    for i in range(len(tokens)):
        token = tokens[i]
        if isinstance(token, float) or token in variables + ["pi", "e"]:
            if not need_value:
                raise ValueError("Missing operator; write 2*t, not 2t.")
            output.append(token)
            need_value = False
        elif token in FUNCTIONS:
            if not need_value or tokens[i + 1:i + 2] != ["("]:
                raise ValueError("Functions need parentheses: sin(t).")
            operators.append(token)
        elif token == "(":
            if not need_value:
                raise ValueError("Missing operator before '('.")
            operators.append(token)
        elif token == ")":
            if need_value:
                raise ValueError("Empty parentheses or missing operand.")
            while operators and operators[-1] != "(":
                output.append(operators.pop())
            if not operators:
                raise ValueError("Unmatched closing parenthesis.")
            operators.pop()
            if operators and operators[-1] in FUNCTIONS:
                output.append(operators.pop())
            need_value = False
        elif token in ["+", "-", "*", "/", "^"]:
            if need_value:
                if token == "-":
                    operators.append("neg")
                elif token != "+":
                    raise ValueError("Missing operand before operator.")
            else:
                while operators and operators[-1] != "(":
                    top = operators[-1]
                    if priority(top) < priority(token):
                        break
                    if priority(top) == priority(token) and token == "^":
                        break
                    output.append(operators.pop())
                operators.append(token)
                need_value = True
        else:
            raise ValueError("Unknown name or variable: " + str(token))
    if need_value:
        raise ValueError("Expression must end with a value.")
    while operators:
        operator = operators.pop()
        if operator == "(":
            raise ValueError("Unmatched opening parenthesis.")
        output.append(operator)
    return output


def apply_function(name, value):
    """Apply one allowed single-argument mathematical function."""
    if name == "sin":
        return math.sin(value)
    if name == "cos":
        return math.cos(value)
    if name == "tan":
        return math.tan(value)
    if name == "sqrt":
        return math.sqrt(value)
    if name == "exp":
        return math.exp(value)
    if name in ("log", "ln"):
        return math.log(value)
    if name == "abs":
        return abs(value)
    if name == "asin":
        return math.asin(value)
    if name == "acos":
        return math.acos(value)
    if name == "atan":
        return math.atan(value)
    if name == "sinh":
        return math.sinh(value)
    if name == "cosh":
        return math.cosh(value)
    if name == "tanh":
        return math.tanh(value)
    if name == "asinh":
        return math.asinh(value)
    raise ValueError("Unknown mathematical function.")


def evaluate(expression, names, values):
    """Evaluate a parsed postfix list with a stack of finite real values."""
    stack = []
    for token in expression:
        if isinstance(token, float):
            stack.append(token)
        elif token in names:
            stack.append(finite_number(values[names.index(token)]))
        elif token == "pi":
            stack.append(math.pi)
        elif token == "e":
            stack.append(math.e)
        elif token == "neg" or token in FUNCTIONS:
            if not stack:
                raise ValueError("Missing function argument.")
            value = stack.pop()
            if token == "neg":
                result = -value
            else:
                result = apply_function(token, value)
            stack.append(finite_number(result))
        else:
            if len(stack) < 2:
                raise ValueError("Missing operand.")
            right = stack.pop()
            left = stack.pop()
            if token == "+":
                result = left + right
            elif token == "-":
                result = left - right
            elif token == "*":
                result = left * right
            elif token == "/":
                result = left / right
            elif token == "^":
                result = left ** right
            else:
                raise ValueError("Unknown operator.")
            stack.append(finite_number(result))
    if len(stack) != 1:
        raise ValueError("Invalid mathematical expression.")
    return stack[0]


def parameter_function(expression, max_length=500):
    """Build a one-parameter function for a coordinate or derivative."""
    parsed = parse_expression(expression, ["t"], max_length)

    def function(t):
        """Evaluate the entered expression at t."""
        return evaluate(parsed, ["t"], [t])

    return function


def field_function(expression, dimension):
    """Build a scalar function or vector component in x,y[,z]."""
    names = ["x", "y"]
    if dimension == 3:
        names.append("z")
    parsed = parse_expression(expression, names)

    def function(x, y, z=0):
        """Evaluate the entered expression at a point."""
        return evaluate(parsed, names, [x, y, z])

    return function

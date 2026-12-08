"""Assertions for manual expressions, worked steps and spatial integrals."""

import math

from custom_problem import build_problem, solve_custom
from expressions import evaluate, parse_expression
from integration import line_integral_parametric


def check_expression(text, expected):
    """Compare an arithmetic expression against an independent answer."""
    value = evaluate(parse_expression(text, []), [], [])
    assert math.isclose(value, expected, abs_tol=1e-12), (text, value)
    print(f"PASS expression: {text} = {value:.12g}")


def integral(kind, coords, derivs, fields, a=0, b=1, n=1000):
    """Integrate a user problem without importing GUI or plotting packages."""
    functions = build_problem(len(coords), coords, derivs, fields)
    coordinates, derivatives, field_functions = functions
    return line_integral_parametric(
        kind, coordinates, derivatives, field_functions, a, b, n)


def run_tests():
    """Verify precedence, domains, custom 2D/3D results and worked output."""
    for text, exact in [
        ("2+3*4", 14), ("(2+3)*4", 20), ("2^3^2", 512),
        ("-2^2", -4), ("(-2)^2", 4), ("2^-2", 0.25),
        ("-2^-2", -0.25), ("2^-2^2", 0.0625), ("--2", 2),
        ("8/4/2", 1), ("2**3", 8), ("1e-3+2E+2", 200.001),
        ("sin(pi/2)", 1), ("-sin(pi/2)^2", -1),
        ("sqrt(4)+exp(0)", 3), ("ln(e)", 1), ("log(e)", 1),
        ("abs(-3)", 3), ("asin(1)+acos(0)", math.pi),
        ("atan(1)", math.pi / 4), ("sinh(0)+tanh(0)+asinh(0)", 0),
        ("cosh(0)+tan(0)", 1),
    ]:
        check_expression(text, exact)
    for text in ["", "2t", "2(3)", "sin t", "sin()", "(1", "1)",
                 "x", "z", "t", "foo(2)", "1,2", "1//2", "1+", "()",
                 "__import__('os')", "math.sin(1)", "[1]", "1e999",
                 "1/0", "sqrt(-1)", "log(0)", "(-1)^0.5", "exp(1000)"]:
        try:
            evaluate(parse_expression(text, []), [], [])
        except (ValueError, ArithmeticError):
            print("PASS rejected formula: " + repr(text))
        else:
            assert False, text

    cases = [
        ("Custom parabola length", "first", ["t", "t^2"], ["1", "2*t"],
         ["1"], 0, 1,
         math.sqrt(5) / 2 + math.asinh(2) / 4),
        ("Scalar depending on y", "first", ["t", "t"], ["1", "1"],
         ["x+y"], 0, 1, math.sqrt(2)),
        ("Circle work", "second", ["cos(t)", "sin(t)"],
         ["-sin(t)", "cos(t)"], ["-y", "x"], 0, 2 * math.pi,
         2 * math.pi),
        ("Spatial line length", "first", ["t", "t", "t"],
         ["1", "1", "1"], ["1"], 0, 1, math.sqrt(3)),
        ("Spatial radial work", "second", ["t", "t", "t"],
         ["1", "1", "1"], ["x", "y", "z"], 0, 1, 1.5),
        ("R dz only", "second", ["0", "0", "t^2"],
         ["0", "0", "2*t"], ["0", "0", "z"], 0, 1, 0.5),
        ("Helix length", "first", ["cos(t)", "sin(t)", "t"],
         ["-sin(t)", "cos(t)", "1"], ["1"], 0, 2 * math.pi,
         2 * math.pi * math.sqrt(2)),
        ("Helix work with R", "second", ["cos(t)", "sin(t)", "t"],
         ["-sin(t)", "cos(t)", "1"], ["-y", "x", "1"],
         0, 2 * math.pi, 4 * math.pi),
        ("Helix scalar z", "first", ["cos(t)", "sin(t)", "t"],
         ["-sin(t)", "cos(t)", "1"], ["z"], 0, 2 * math.pi,
         2 * math.pi ** 2 * math.sqrt(2)),
    ]
    print("\n| Case | Exact | Numerical | Absolute error | Status |")
    print("|---|---:|---:|---:|---|")
    for name, kind, coords, derivs, fields, a, b, exact in cases:
        value = integral(kind, coords, derivs, fields, a, b)
        assert math.isclose(value, exact, rel_tol=0, abs_tol=1e-6), name
        print(f"| {name} | {exact:.12g} | {value:.12g} | "
              f"{abs(value - exact):.6g} | PASS |")
        reversed_value = integral(kind, coords, derivs, fields, b, a)
        expected = value if kind == "first" else -value
        assert math.isclose(reversed_value, expected, abs_tol=1e-9), name
        assert integral(kind, coords, derivs, fields, a, a) == 0

    value = integral("first", ["t", "t", "t"], ["1", "1", "1"],
                     ["-1"], 1, 0)
    assert math.isclose(value, -math.sqrt(3), abs_tol=1e-12)
    summary, steps, coords, derivs, fields = solve_custom(
        "second", 3, ["t", "t", "t"], ["1", "1", "1"],
        ["x", "y", "z"], 0, 1, 2, "3/2")
    assert "Absolute difference: 0" in summary
    assert "R(r(t)) = (t)" in steps and "dz = (1) dt" in steps
    assert "Panel 1: 0.375" in steps
    assert "Panel 2: 1.125" in steps
    assert "T = 1.5" in steps
    summary = solve_custom("first", 2, ["t", "t"], ["1", "1"],
                           ["1"], 0, 1, 10, "sqrt(2)")[0]
    assert "User-supplied exact reference: 1.41421356237" in summary
    try:
        solve_custom("first", 2, ["t", "t"], ["1", "1"],
                     ["1"], 0, 1, 10, "t")
    except ValueError:
        pass
    else:
        assert False, "Reference must not depend on t"
    print("\nAll custom-expression and 3D assertions passed.")


if __name__ == "__main__":
    run_tests()

"""Independent calculus checks for automatic structured-condition solving."""

import math

from analytic_rules import antiderivative
from automatic_solver import read_point, solve_conditions
from differentiation import differentiate, simplify_expression
from expressions import parameter_function


def derivative_check(formula, expected, points):
    """Compare a generated derivative with an independently entered one."""
    derivative, rules = differentiate(formula)
    actual = parameter_function(derivative, 20000)
    reference = parameter_function(expected)
    for t in points:
        assert math.isclose(actual(t), reference(t), rel_tol=1e-11,
                            abs_tol=1e-11), (formula, derivative, t)
    assert rules
    print("PASS derivative: " + formula + " -> " + derivative)


def run_tests():
    """Check calculus rules, curve construction and known solved problems."""
    for formula, expected in [
        ("7", "0"), ("t", "1"), ("t^0", "0"), ("t^3", "3*t^2"),
        ("sin(3*t)", "3*cos(3*t)"), ("cos(t^2)", "-2*t*sin(t^2)"),
        ("t*sin(t)", "sin(t)+t*cos(t)"),
        ("(t+1)/(t+2)", "1/(t+2)^2"), ("sqrt(t)", "1/(2*sqrt(t))"),
        ("exp(2*t)", "2*exp(2*t)"), ("ln(t)", "1/t"),
        ("2^t", "2^t*ln(2)"), ("t^t", "t^t*(ln(t)+1)"),
        ("tan(t)", "1/cos(t)^2"), ("asin(t)", "1/sqrt(1-t^2)"),
        ("acos(t)", "-1/sqrt(1-t^2)"), ("atan(t)", "1/(1+t^2)"),
        ("sinh(t)", "cosh(t)"), ("cosh(t)", "sinh(t)"),
        ("tanh(t)", "1/cosh(t)^2"),
        ("asinh(t)", "1/sqrt(1+t^2)"),
    ]:
        derivative_check(formula, expected, [0.2, 0.5, 0.8])
    try:
        differentiate("abs(t)")
    except ValueError:
        print("PASS unsupported nonsmooth differentiation is explicit")
    else:
        assert False, "abs requires piecewise reasoning"
    assert parameter_function(simplify_expression(
        "sin(t)^2+cos(t)^2"))(0.7) == 1
    assert read_point("(0,sqrt(2))", 2) == [0, math.sqrt(2)]
    assert read_point("0,sqrt(2)", 2) == [0, math.sqrt(2)]

    for formula in ["sin(2*t+1)", "cos(3*t)", "exp(2*t)",
                    "3*t^2+2*t+4", "sqrt(1+4*t^2)"]:
        primitive, rule = antiderivative(formula)
        assert primitive is not None, formula
        # The derivative checker has analytic unit tests above. Here a
        # numerical central difference independently checks each primitive.
        function = parameter_function(primitive, 100000)
        original = parameter_function(formula)
        h = 1e-5
        for t in [0.2, 0.7, 1.1]:
            slope = (function(t + h) - function(t - h)) / (2 * h)
            assert math.isclose(slope, original(t), abs_tol=1e-7), formula
        print("PASS analytic rule: " + formula)
    assert antiderivative("exp(t^2)")[0] is None

    cases = [
        ("Segment length", "first", 2, "segment", [], ["1"], {},
         math.sqrt(2), True),
        ("Segment radial work", "second", 2, "segment", [], ["x", "y"],
         {"point_a": "1,2", "point_b": "3,4"}, 10, True),
        ("Reversed segment work", "second", 2, "segment", [], ["x", "y"],
         {"point_a": "3,4", "point_b": "1,2"}, -10, True),
        ("Graph parabola length", "first", 2, "graph", [], ["1"], {},
         math.sqrt(5) / 2 + math.asinh(2) / 4, True),
        ("Entered parabola parameterization", "first", 2, "parametric",
         ["t", "t^2"], ["1"], {}, math.sqrt(5) / 2 + math.asinh(2) / 4,
         True),
        ("Circle rotation work", "second", 2, "circle", [], ["-y", "x"],
         {"b": "2*pi"}, 2 * math.pi, True),
        ("Reverse circle first kind", "first", 2, "circle", [], ["1"],
         {"a": "2*pi", "b": "0"}, 2 * math.pi, True),
        ("Radius-two circumference", "first", 2, "circle", [], ["1"],
         {"b": "2*pi", "radius": "2"}, 4 * math.pi, False),
        ("Spatial segment work", "second", 3, "segment", [],
         ["x", "y", "z"], {"point_a": "0,0,0", "point_b": "1,1,1"},
         1.5, True),
        ("Pictured 3D segment work", "second", 3, "segment", [],
         ["y", "x+y", "x-y"],
         {"point_a": "1,-1,1", "point_b": "2,3,4"}, 12.5, True),
        ("Explicit helix work", "second", 3, "parametric",
         ["cos(t)", "sin(t)", "t"], ["-y", "x", "1"], {"b": "2*pi"},
         4 * math.pi, True),
        ("Graph numerical fallback", "first", 2, "graph", [],
         ["exp(x^2)"], {}, None, False),
    ]
    print("\n| Case | Reference | Numerical | Status |")
    print("|---|---:|---:|---|")
    for case in cases:
        name, kind, dim, mode, coords, fields, kwargs, exact, analytic = case
        summary, steps, curves, tangents, field_functions = solve_conditions(
            kind, dim, mode, coords, fields, 1000, **kwargs)
        number = float(summary.splitlines()[0].split(": ")[1])
        if exact is not None:
            assert math.isclose(number, exact, rel_tol=0, abs_tol=1e-6), name
        assert "AUTOMATIC DIFFERENTIATION" in steps
        assert "(entered)" not in steps
        if analytic:
            assert "Analytic result" in summary, (name, steps)
            assert "Newton-Leibniz" in steps
        if name == "Entered parabola parameterization":
            assert "Therefore x'(t) =" in steps
            assert "Therefore y'(t) =" in steps
            assert math.isclose(tangents[0](0.5), 1.0, abs_tol=1e-12)
            assert math.isclose(tangents[1](0.5), 1.0, abs_tol=1e-12)
        if name == "Pictured 3D segment work":
            assert "Therefore x'(t) = 1.0" in steps
            assert "Therefore y'(t) = 4.0" in steps
            assert "Therefore z'(t) = 3.0" in steps
            assert "g(t) = 5 + 15*t" in steps
            assert "Newton-Leibniz" in steps
        print(f"| {name} | {exact} | {number:.12g} | PASS |")
    print("\nAll automatic calculus and condition-solving assertions passed.")


if __name__ == "__main__":
    run_tests()

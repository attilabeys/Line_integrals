"""Run with plain Python, math, assert and no GUI dependencies."""

import math

from curves import get_curve
from fields import get_scalar, get_vector
from integration import (exact_value, line_integral_first,
                         line_integral_second, square, trapezoidal_rule)


def first(curve, field, a, b, n=1000):
    """Evaluate a named first-kind example."""
    x, y, dx, dy, default_a, default_b = get_curve(curve)
    return line_integral_first(get_scalar(field), x, y, dx, dy, a, b, n)


def second(curve, field, a, b, n=1000):
    """Evaluate a named second-kind example."""
    x, y, dx, dy, default_a, default_b = get_curve(curve)
    p, q = get_vector(field)
    return line_integral_second(p, q, x, y, dx, dy, a, b, n)


def check(name, exact, value, tolerance=1e-6):
    """Print a result row and assert its absolute tolerance."""
    error = abs(exact - value)
    passed = math.isclose(value, exact, rel_tol=0, abs_tol=tolerance)
    status = "PASS" if passed else "FAIL"
    print(f"| {name} | {exact:.12g} | {value:.12g} | {error:.6g} | {status} |")
    assert passed, name


def negative_density(x, y):
    """Return a signed scalar, not a physical mass density."""
    return -1.0


def infinite(t):
    """Supply an invalid callback result."""
    return math.inf


def not_a_number(t):
    """Supply NaN to test finite-value validation."""
    return math.nan


def singular(t):
    """Supply a real division-by-zero failure."""
    return 1 / t


def huge(t):
    """Supply finite values whose accumulated result overflows."""
    return 1e308


def run_tests():
    """Run the eleven required groups and additional edge cases."""
    print("| Test name | Exact value | Numerical value | "
          "Absolute error | PASS/FAIL |")
    print("|---|---:|---:|---:|---|")
    check("1: integral t^2", 1 / 3, trapezoidal_rule(square, 0, 1, 1000))
    check("2: straight length", math.sqrt(2), first("line", "one", 0, 1))
    check("3: circumference", 2 * math.pi,
          first("circle", "one", 0, 2 * math.pi))
    check("4: variable density", math.sqrt(2), first("line", "sum", 0, 1))
    check("5: radial straight work", 1, second("line", "radial", 0, 1))
    check("6: circular work", 2 * math.pi,
          second("circle", "rotation", 0, 2 * math.pi))
    for curve, a, b in [("line", 0, 1), ("circle", 0, 2 * math.pi)]:
        for field in ["one", "sum", "squares"]:
            check("7: reverse first " + curve + " " + field,
                  first(curve, field, a, b), first(curve, field, b, a))
        for field in ["radial", "rotation", "constant"]:
            check("7: reverse second " + curve + " " + field,
                  -second(curve, field, a, b), second(curve, field, b, a))
    check("8: zero first", 0, first("line", "one", 1, 1))
    check("8: zero second", 0, second("line", "radial", 1, 1))
    for n in [0, -10, 2.5, True, "10", math.nan, math.inf]:
        for method in [first, second]:
            field = "one" if method == first else "radial"
            try:
                method("line", field, 0, 1, n)
            except ValueError:
                print(f"| 9: invalid n={n}, {method.__name__} | "
                      "ValueError | ValueError | N/A | PASS |")
            else:
                assert False, "Invalid n accepted"
    previous = None
    for n in [10, 100, 1000, 10000]:
        value = trapezoidal_rule(square, 0, 1, n)
        error = abs(value - 1 / 3)
        check(f"10: convergence n={n}", 1 / 3, value, 0.002)
        assert math.isclose(error, 1 / (6 * n * n), rel_tol=1e-5)
        if previous is not None:
            assert 99.9 < previous / error < 100.1
        previous = error
    length = math.sqrt(5) / 2 + math.log(2 + math.sqrt(5)) / 4
    check("11: parabola length", length, first("parabola", "one", 0, 1))
    x, y, dx, dy, a, b = get_curve("line")
    check("Signed scalar forward", -math.sqrt(2),
          line_integral_first(negative_density, x, y, dx, dy, 0, 1, 10))
    check("Signed scalar reversed", -math.sqrt(2),
          line_integral_first(negative_density, x, y, dx, dy, 1, 0, 10))
    for a in [math.inf, math.nan, "0", True, None]:
        try:
            trapezoidal_rule(square, a, 1, 10)
        except ValueError:
            print(f"| Invalid bound {a} | ValueError | ValueError | "
                  "N/A | PASS |")
        else:
            assert False, "Invalid bound accepted"
    for function in [infinite, not_a_number, singular, huge]:
        try:
            trapezoidal_rule(function, 0, 1, 10)
        except (ValueError, ArithmeticError) as error:
            print(f"| Callback {function.__name__} | Rejected | "
                  f"{type(error).__name__} | N/A | PASS |")
        else:
            assert False, "Invalid callback result accepted"
    for curve in ["line", "parabola", "circle"]:
        for field in ["radial", "rotation", "constant"]:
            check("Analytic work " + curve + " " + field,
                  exact_value("second", curve, field, -0.5, 0.8),
                  second(curve, field, -0.5, 0.8, 10000))
    print("\nAll assertions passed. Convergence tolerances are stated "
          "in test_integrals.py.")


if __name__ == "__main__":
    run_tests()

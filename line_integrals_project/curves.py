"""Coordinates and analytic derivatives of three smooth curves."""

import math


def line_x(t):
    """Return x(t) = t."""
    return t


def line_y(t):
    """Return y(t) = t."""
    return t


def line_dx(t):
    """Return x'(t) = 1."""
    return 1.0


def line_dy(t):
    """Return y'(t) = 1."""
    return 1.0


def parabola_y(t):
    """Return y(t) = t squared."""
    return t * t


def parabola_dy(t):
    """Return y'(t) = 2t."""
    return 2 * t


def circle_x(t):
    """Return x(t) = cos(t)."""
    return math.cos(t)


def circle_y(t):
    """Return y(t) = sin(t)."""
    return math.sin(t)


def circle_dx(t):
    """Return x'(t) = -sin(t)."""
    return -math.sin(t)


def circle_dy(t):
    """Return y'(t) = cos(t)."""
    return math.cos(t)


def get_curve(name):
    """Return x, y, dx, dy and default bounds."""
    if name == "line":
        return line_x, line_y, line_dx, line_dy, 0.0, 1.0
    if name == "parabola":
        return line_x, parabola_y, line_dx, parabola_dy, 0.0, 1.0
    if name == "circle":
        return circle_x, circle_y, circle_dx, circle_dy, 0.0, 2 * math.pi
    raise ValueError("Unknown curve.")

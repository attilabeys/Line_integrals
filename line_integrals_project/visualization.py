"""Plots built from ordinary Python lists."""

import matplotlib

# Render server-side images without a desktop Tk installation.
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

from curves import get_curve
from integration import (field_value, point_values, square,
                         trapezoidal_rule)


def curve_plot(curve, a, b, n, p=None, q=None):
    """Draw the path, traversal, sampled nodes and optional field."""
    x, y, dx, dy, default_a, default_b = get_curve(curve)
    x_values = []
    y_values = []
    # Smooth display sampling is independent of integration accuracy.
    for i in range(401):
        t = a + (b - a) * i / 400
        x_values.append(x(t))
        y_values.append(y(t))
    fig = plt.figure(figsize=(7, 5))
    plt.plot(x_values, y_values, color="#176b87", label="Curve")
    node_x = []
    node_y = []
    stride = max(1, n // 12)
    for i in range(0, n + 1, stride):
        t = a + (b - a) * i / n
        node_x.append(x(t))
        node_y.append(y(t))
    plt.scatter(node_x, node_y, s=14, color="#176b87",
                label="Selected integration nodes")
    plt.scatter([x(a)], [y(a)], s=110, facecolors="none",
                edgecolors="green", linewidths=2, label="Start", zorder=5)
    plt.scatter([x(b)], [y(b)], marker="x", color="red", s=60,
                label="End", zorder=6)
    if a != b:
        for i in (70, 190, 310):
            plt.annotate("", xy=(x_values[i + 12], y_values[i + 12]),
                         xytext=(x_values[i], y_values[i]),
                         arrowprops={"arrowstyle": "->", "color": "black"})
    if p is not None and q is not None:
        grid_x = []
        grid_y = []
        field_p = []
        field_q = []
        left = min(x_values) - 0.3
        bottom = min(y_values) - 0.3
        width = max(x_values) - left + 0.3
        height = max(y_values) - bottom + 0.3
        for i in range(9):
            for j in range(9):
                gx = left + width * i / 8
                gy = bottom + height * j / 8
                grid_x.append(gx)
                grid_y.append(gy)
                field_p.append(p(gx, gy))
                field_q.append(q(gx, gy))
        plt.quiver(grid_x, grid_y, field_p, field_q, alpha=0.4,
                   color="#8b5e34", label="Vector field")
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.title(curve.title() + " | traversal a to b")
    plt.axis("equal")
    plt.grid(True, alpha=0.25)
    plt.legend(loc="best", fontsize=8)
    plt.tight_layout()
    plt.close(fig)
    return fig


def convergence_plot():
    """Show the measured quadratic benchmark error."""
    counts = [10, 100, 1000, 10000]
    errors = []
    for n in counts:
        errors.append(abs(trapezoidal_rule(square, 0, 1, n) - 1 / 3))
    fig = plt.figure(figsize=(7, 4))
    plt.loglog(counts, errors, "o-", label="Measured absolute error")
    plt.xlabel("Number of intervals n")
    plt.ylabel("Absolute error")
    plt.title("Convergence: integral of t squared on [0, 1]")
    plt.grid(True, which="both", alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.close(fig)
    return fig


def custom_curve_plot(coordinates, fields, kind, a, b, n):
    """Plot entered 2D/3D coordinates and sample vectors on the path."""
    dimension = len(coordinates)
    values = []
    for axis in range(dimension):
        values.append([])
    for i in range(401):
        t = a + (b - a) * i / 400
        point = point_values(coordinates, t)
        for axis in range(dimension):
            values[axis].append(point[axis])
    fig = plt.figure(figsize=(8, 5))
    if dimension == 3:
        axes = fig.add_subplot(111, projection="3d")
    else:
        axes = fig.add_subplot(111)
    axes.plot(*values, color="#176b87", label="Entered curve")
    nodes = []
    for axis in range(dimension):
        nodes.append([])
    stride = max(1, n // 12)
    for i in range(0, n + 1, stride):
        point = point_values(coordinates, a + (b - a) * i / n)
        for axis in range(dimension):
            nodes[axis].append(point[axis])
    axes.scatter(*nodes, s=16, label="Selected integration nodes")
    start = []
    end = []
    for axis in range(dimension):
        start.append([values[axis][0]])
        end.append([values[axis][-1]])
    axes.scatter(*start, s=110, facecolors="none", edgecolors="green",
                 linewidths=2, label="Start")
    axes.scatter(*end, s=65, color="red", marker="x", label="End")
    spans = []
    for axis in range(dimension):
        spans.append(max(values[axis]) - min(values[axis]))
    arrow_length = max(max(spans), 1e-6) * 0.09
    if a != b:
        for i in [70, 190, 310]:
            if dimension == 2:
                axes.annotate("", xy=(values[0][i + 12], values[1][i + 12]),
                              xytext=(values[0][i], values[1][i]),
                              arrowprops={"arrowstyle": "->"})
            else:
                axes.quiver(
                    values[0][i], values[1][i], values[2][i],
                    values[0][i + 12] - values[0][i],
                    values[1][i + 12] - values[1][i],
                    values[2][i + 12] - values[2][i],
                    color="black", length=arrow_length, normalize=True)
    if kind == "second":
        vectors = []
        for function in fields:
            components = []
            for i in range(len(nodes[0])):
                point = []
                for axis in range(dimension):
                    point.append(nodes[axis][i])
                components.append(field_value(function, point))
            vectors.append(components)
        if dimension == 2:
            axes.quiver(nodes[0], nodes[1], vectors[0], vectors[1],
                        color="#b77937", alpha=0.6,
                        label="Field sampled on curve")
        else:
            axes.quiver(nodes[0], nodes[1], nodes[2],
                        vectors[0], vectors[1], vectors[2],
                        color="#b77937", length=arrow_length,
                        normalize=True, label="Field directions on curve")
    axes.set_xlabel("X")
    axes.set_ylabel("Y")
    if dimension == 3:
        axes.set_zlabel("Z")
        axes.xaxis.set_major_locator(MaxNLocator(3))
        axes.yaxis.set_major_locator(MaxNLocator(3))
        axes.zaxis.set_major_locator(MaxNLocator(5))
        minimum = max(max(spans), 1e-6) * 0.05
        axes.set_box_aspect([max(spans[0], minimum),
                             max(spans[1], minimum),
                             max(spans[2], minimum)])
    else:
        axes.set_aspect("equal", adjustable="datalim")
    axes.set_title(f"Custom {dimension}D curve | traversal a to b")
    axes.grid(True, alpha=0.3)
    axes.legend(loc="best", fontsize=8)
    fig.tight_layout()
    plt.close(fig)
    return fig

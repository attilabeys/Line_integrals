"""Shiny interface for manually entered 2D and 3D line integrals."""

from shiny import App, reactive, render, ui

from automatic_solver import constant_expression, solve_conditions
from integration import finite_number
from visualization import convergence_plot, custom_curve_plot


app_ui = ui.page_fluid(
    ui.h2("Line Integrals Laboratory"),
    ui.p("Team 6 | Attila Gridasov & Amirdank Nurumbetov"),
    ui.layout_sidebar(
        ui.sidebar(
            ui.input_select("kind", "Integral type", {
                "first": "Line Integral of the First Kind",
                "second": "Line Integral of the Second Kind"}),
            ui.input_radio_buttons("dimension", "Curve dimension", {
                "2": "2D (x, y)", "3": "3D (x, y, z)"}, inline=True),
            ui.input_select("mode", "How is the curve given?", {
                "parametric": "Enter parameterization x(t), y(t), z(t)",
                "segment": "Segment from point A to point B",
                "graph": "Graph y=phi(x), optionally z=psi(x)",
                "circle": "Circle parallel to XY: center and radius"},
                selected="parametric"),
            ui.panel_conditional("input.mode === 'segment'",
                ui.input_text("point_a", "Start point A (comma-separated)",
                              "0,0"),
                ui.input_text("point_b", "End point B (comma-separated)",
                              "1,1")),
            ui.panel_conditional("input.mode === 'graph'",
                ui.input_text("graph_y", "Given y = phi(x)", "x^2"),
                ui.panel_conditional("input.dimension === '3'",
                    ui.input_text("graph_z", "Given z = psi(x)", "0"))),
            ui.panel_conditional("input.mode === 'circle'",
                ui.input_text("center", "Center (comma-separated)", "0,0"),
                ui.input_text("radius", "Radius", "1")),
            ui.panel_conditional("input.mode === 'parametric'",
                ui.input_text("x", "Given x(t)", "t"),
                ui.input_text("y", "Given y(t)", "t"),
                ui.panel_conditional("input.dimension === '3'",
                    ui.input_text("z", "Given z(t)", "t")),
                ui.p("Enter the coordinate formulas from the problem, e.g. "
                     "x(t)=cos(t), y(t)=sin(t). The app computes their "
                     "derivatives automatically.")),
            ui.panel_conditional("input.kind === 'first'",
                ui.input_text("f", "Scalar function f(x,y[,z])", "1")),
            ui.panel_conditional("input.kind === 'second'",
                ui.input_text("p", "P(x,y[,z])", "x"),
                ui.input_text("q", "Q(x,y[,z])", "y"),
                ui.panel_conditional("input.dimension === '3'",
                    ui.input_text("r", "R(x,y,z)", "z"))),
            ui.panel_conditional("input.mode !== 'segment'",
                ui.input_text("a", "Start x or parameter a", "0"),
                ui.input_text("b", "End x or parameter b", "1")),
            ui.input_numeric("n", "Number of intervals n", 1000,
                             min=1, max=100000, step=1),
            ui.input_action_button("calculate", "Calculate and plot",
                                   class_="btn-primary"),
            ui.p("Use *, /, ^ or **, parentheses, pi, e, sin, cos, tan, "
                 "sqrt, exp, log/ln, abs, asin, acos, atan, "
                 "sinh, cosh, tanh, asinh. Example: 2*sin(t)."),
            ui.p("Enter f(x,y[,z]) for the first kind, or P,Q[,R] for the "
                 "second kind, and provide the curve. For direct "
                 "parameterization, enter x(t), y(t)[,z(t)] and the bounds; "
                 "derivatives and substitution are computed automatically. "
                 "Use Calculate after edits."),
            width=390,
        ),
        ui.tags.pre(ui.output_text("result")),
        ui.output_plot("path", height="480px"),
        ui.h4("How this integral is computed"),
        ui.p("Our own differentiation and limited antiderivative rules; "
             "numerical integration uses the trapezoidal rule."),
        ui.tags.pre(ui.output_text("steps"),
                    style="white-space: pre-wrap; overflow-wrap: anywhere;"),
        ui.h4("Accuracy benchmark: integral of t squared"),
        ui.output_plot("convergence", height="300px"),
    ),
    title="Line Integrals | Team 6",
)


def server(input, output, session):
    """Keep result, worked steps and plot tied to one button press."""
    @reactive.effect
    @reactive.event(input.mode)
    def default_interval():
        """Use a full turn for a circle and [0,1] for other path modes."""
        ui.update_text("a", value="0")
        ui.update_text("b", value="2*pi" if input.mode() == "circle" else "1")

    @reactive.effect
    @reactive.event(input.dimension)
    def default_points():
        """Use the correct coordinate count after a dimension change."""
        if input.dimension() == "3":
            ui.update_text("point_a", value="0,0,0")
            ui.update_text("point_b", value="1,1,1")
            ui.update_text("center", value="0,0,0")
        else:
            ui.update_text("point_a", value="0,0")
            ui.update_text("point_b", value="1,1")
            ui.update_text("center", value="0,0")

    @reactive.calc
    @reactive.event(input.calculate)
    def calculation():
        """Read expressions, call the backend and prepare one snapshot."""
        try:
            dimension = int(input.dimension())
            coordinates = [input.x(), input.y()]
            if dimension == 3:
                coordinates.append(input.z())
            kind = input.kind()
            if kind == "first":
                fields = [input.f()]
            else:
                fields = [input.p(), input.q()]
                if dimension == 3:
                    fields.append(input.r())
            raw_n = finite_number(input.n())
            if raw_n != int(raw_n) or not 1 <= raw_n <= 100000:
                raise ValueError("n must be an integer from 1 to 100000.")
            n = int(raw_n)
            summary, steps, curves, tangents, field_functions = (
                solve_conditions(
                    kind, dimension, input.mode(), coordinates, fields, n,
                    input.a(), input.b(), input.point_a(), input.point_b(),
                    input.graph_y(), input.graph_z(), input.center(),
                    input.radius()))
            if input.mode() == "segment":
                a, b = 0.0, 1.0
            else:
                a = constant_expression(input.a())
                b = constant_expression(input.b())
            figure = custom_curve_plot(
                curves, field_functions, kind, a, b, n)
            return summary, steps, figure
        except (ValueError, TypeError, ArithmeticError) as error:
            return "Input/calculation error: " + str(error), "", None

    @render.text
    def result():
        """Show the numerical result or a specific error message."""
        return calculation()[0]

    @render.text
    def steps():
        """Show the actual parameter substitution and trapezoids."""
        return calculation()[1]

    @render.plot
    def path():
        """Show the manually defined curve in its chosen dimension."""
        return calculation()[2]

    @render.plot
    def convergence():
        """Display the independent nonlinear accuracy benchmark."""
        return convergence_plot()


app = App(app_ui, server)

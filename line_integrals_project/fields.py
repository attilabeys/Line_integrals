"""Small scalar functions and vector field components."""


def one(x, y):
    """Return unit density or a constant horizontal component."""
    return 1.0


def sum_xy(x, y):
    """Return x + y."""
    return x + y


def squares(x, y):
    """Return x squared + y squared."""
    return x * x + y * y


def component_x(x, y):
    """Return the x coordinate."""
    return x


def component_y(x, y):
    """Return the y coordinate."""
    return y


def negative_y(x, y):
    """Return minus y."""
    return -y


def zero(x, y):
    """Return a zero vertical component."""
    return 0.0


def get_scalar(name):
    """Select a scalar function."""
    if name == "one":
        return one
    if name == "sum":
        return sum_xy
    if name == "squares":
        return squares
    raise ValueError("Unknown scalar function.")


def get_vector(name):
    """Select P and Q components."""
    if name == "radial":
        return component_x, component_y
    if name == "rotation":
        return negative_y, component_x
    if name == "constant":
        return one, zero
    raise ValueError("Unknown vector field.")

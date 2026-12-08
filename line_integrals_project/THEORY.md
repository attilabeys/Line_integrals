# Mathematical explanation

## Parameterization

A parameterization r(t)=(x(t),y(t)) describes a point moving along a plane
curve. The parameter t need not be physical time: it is a coordinate along
the description of the path. Bounds a and b specify its starting and ending
parameter values. The vector r'(t)=(x'(t),y'(t)) is tangent to the curve.
Differentiate coordinate formulas by ordinary calculus: for (t,t²),
r'(t)=(1,2t); for (cos t,sin t), r'(t)=(-sin t,cos t).

The Pythagorean theorem gives speed |r'(t)|=sqrt(x'(t)²+y'(t)²).
Thus ds=|r'(t)|dt when t increases; generally the nonnegative length element
is ds=|r'(t)| |dt|. This distinction matters when bounds are reversed.

## First kind

I1=∫C f(x,y)ds = ∫a^b f(x(t),y(t))sqrt(x'(t)²+y'(t)²)dt for a≤b.
It is a length-weighted accumulation of a scalar along the path. If f≥0
is a wire's linear mass density, the integral is its mass. For (t,t),
0≤t≤1, and density x+y, speed is sqrt(2), density is 2t, and mass is
sqrt(2)∫0^1 2t dt=sqrt(2). Units are density × length.

More generally f can be negative; I1 is then a signed scalar accumulation.
For f=-1 on this segment, I1=-sqrt(2). Reversing traversal preserves ds
and every scalar value, so I1 is unchanged. The code sorts bounds, not the
sign of the final answer. Repeated traversals are counted with multiplicity.

## Second kind

A vector field F=(P,Q) assigns a vector to every point: P is the horizontal
component and Q the vertical one. Infinitesimal displacement is
dr=(dx,dy)=r'(t)dt. The dot product F·dr is infinitesimal work:

I2=∫C P dx+Q dy = ∫a^b [P(x(t),y(t))x'(t)+Q(x(t),y(t))y'(t)]dt.

The tangential component does work; perpendicular force does none.
Reversing the displacement changes its sign and hence the sign of I2.
For rotation field (-y,x) on the unit circle, the transformed integrand
is sin²t+cos²t=1, giving 2*pi counterclockwise and -2*pi clockwise.

| Property | First kind | Second kind |
|---|---|---|
| Input | Scalar f | Vector (P,Q) |
| Weight | Nonnegative ds | Signed displacement dr |
| Example | Mass with f≥0 | Work or circulation |
| Reverse traversal | Same value | Opposite value |
| Can be negative | Yes | Yes |

## Composite trapezoidal rule

Divide [a,b] into n positive-integer intervals; h=(b-a)/n and ti=a+i*h.
On each small interval replace g by the straight line through its two
endpoint values. The signed area is h*(g(ti)+g(ti+1))/2. Adding these
trapezoids counts each internal value twice with half weight, producing

Tn=h*[g(a)/2+Σ(i=1..n-1)g(a+i*h)+g(b)/2].

The two endpoints occur in only one trapezoid each, explaining their
half weights. The same formula works with negative h for oriented integrals.
For g∈C² on a fixed finite interval, the absolute error is bounded by
|b-a| h² max|g''|/12. Hence it is O(h²); doubling n usually divides the
leading error by four. Each panel has O(|h|³) error and there are n panels.
For g=t² on [0,1], Tn=1/3+1/(6n²): increasing n tenfold divides error
by 100 until rounding dominates. Constant and linear integrands are exact
in exact arithmetic; they cannot demonstrate the general convergence order.

| Mathematical operation | Python in integration.py |
|---|---|
| h=(b-a)/n | `h = (b - a) / n` |
| Endpoint half weights | `total = left_value / 2 + right_value / 2` |
| Interior indices | `for i in range(1, n):` |
| ti=a+ih | `t = a + i * h` |
| Σg(ti) | `value = finite_number(function(t))`, then `total += value` |
| Multiply by h | `return finite_number(h * total)` |
| f(r(t)) | `field_value(fields[0], point)` |
| Speed | Sum `value * value` over the tangent, then `math.sqrt(total)` |
| F(r(t))·r'(t) | Sum `field_value(fields[i], point) * tangent[i]` |

## Hand solutions for every required test group

1. ∫0^1 t²dt=[t³/3]0^1=1/3. With n=1000, error is 1/(6*1000²).
2. Straight segment: speed sqrt(1²+1²)=sqrt(2), so ∫0^1 sqrt(2)dt=sqrt(2).
3. Unit circle: speed sqrt(sin²t+cos²t)=1, so length ∫0^(2*pi)1dt=2*pi.
4. Density x+y=2t on the segment: ∫0^1 2t*sqrt(2)dt=sqrt(2).
5. Radial field on segment: P*x'+Q*y'=t+t=2t, integral 1.
6. Rotation on circle: (-sin t)(-sin t)+(cos t)(cos t)=1, integral 2*pi.
7. Reverse paths: I1 keeps the above value; I2 is its negative. The tests
   compare all three supplied scalar/vector fields on a line and circle.
8. A zero parameter interval has no accumulated length or displacement: 0.
9. n=0 makes h undefined; negative/fractional n do not describe the required
   positive integer partition. Reject before summing; boolean n is rejected too.
10. Tn-1/3=1/(6n²), giving errors about 1.66667e-3, 1.66667e-5,
    1.66667e-7 and 1.66667e-9 at n=10,100,1000,10000.
11. Parabola speed sqrt(1+4t²). An antiderivative is
    A(t)=t*sqrt(1+4t²)/2+asinh(2t)/4. Since asinh(2)=ln(2+sqrt(5)),
    A(1)-A(0)=sqrt(5)/2+ln(2+sqrt(5))/4 ≈1.47894285754.

Additional signed-density tests integrate -sqrt(2). Invalid bounds and
nonfinite callback values must be rejected; 1/t at t=0 raises ZeroDivisionError.
Overflow of a finite-value sum must also be rejected.
For additional second-kind tests on arbitrary bounds:
radial F=∇((x²+y²)/2), so work equals the potential difference;
constant (1,0) gives x(b)-x(a); rotation on a line is zero, on a parabola
its integrand is -t²+2t²=t², giving (b³-a³)/3. These identities supply
the exact_value function independently of the quadrature routine.

Smooth or piecewise-smooth paths and continuous fields are mathematical
assumptions. Piecewise paths would need splitting at their corners, which
the single-expression GUI does not implement. Sampling does not prove continuity
or existence of an integral.

## Spatial curves and manual formulas

In 3D, r(t)=(x(t),y(t),z(t)) and r'(t)=(x'(t),y'(t),z'(t)).
The nonnegative arc element is ds=sqrt(x'²+y'²+z'²)|dt|.
The first kind is ∫C f(x,y,z)ds. The second kind is
∫C P(x,y,z)dx+Q(x,y,z)dy+R(x,y,z)dz, transformed to
∫a^b [P(r(t))*x'(t)+Q(r(t))*y'(t)+R(r(t))*z'(t)]dt.
R is the third field component; z is the third coordinate. A field can
depend on z in all three components. For z=constant, dz=0 and its R*dz
contribution is zero. This explains the earlier 2D formula.

For r(t)=(t,t,t), t∈[0,1], and F=(x,y,z), all three derivatives equal 1.
Substitution gives g(t)=t+t+t=3t and I2=[3t²/2]0^1=3/2.
At n=2 the two trapezoids contribute 0.375 and 1.125; total 1.5.
For the helix r=(cos t,sin t,t), speed is sqrt(2). On [0,2*pi],
its length is 2*pi*sqrt(2). For F=(-y,x,1), g=sin²t+cos²t+1=2,
so work is 4*pi. These are actual additional test cases.

The current UI generates coordinate derivatives automatically using our
own power, sum, product, quotient and chain rules. It shows the actual rules
applied, substitutes the resulting formulas into g(t), and displays real
sample nodes and panel contributions. The earlier manual-derivative backend
remains in tests, but those derivative inputs are not required by the GUI.

## Own automatic calculus rules

The formula parser produces postfix tokens. During differentiation, each
stack entry contains [u,u']. For a product of entries [u,du] and [v,dv],
the new entry is [u*v,du*v+u*dv]. For a function F(u), it is
[F(u),F'(u)*du]. Constants have derivative 0; t has derivative 1.
This derives a formula with no finite-difference approximation or recursion.
For sin(3t), first derive 3t as 3, then use cos(3t)*3.

Structured geometry supplies parameterization rules: a segment is A+t(B-A)
on [0,1], a graph uses x=t, and a circle uses its center and radius.
An arbitrary implicit curve is not automatically converted to a path.

For analytic verification, a recognized polynomial is represented by a list
of coefficients. For g=3t the list is [0,3]. Integrating each power gives
A=1.5t²; substitution gives A(1)-A(0)=1.5. Other explicit rules cover
single sin/cos/exp with a linear argument and sqrt(A+B*t²), A,B>0.
Recognition and simplification are deliberately limited. If no primitive
rule matches, the numerical trapezoidal result is still displayed.
The analytic formula is evaluated with floating-point constants.

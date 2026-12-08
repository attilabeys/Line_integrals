# Presentation speech

Target: about 12–15 minutes including the live demo.
Attila: slides 1–7 and the comparison at the end. Amirdank: slides 8–14. Slide 15: both.

## Slide 1 — Line Integrals (Attila)

We study numerical line integrals of the first and second kind. Our application connects curve parameterization, a transparent Python algorithm, and visual results. We will explain the mathematics and demonstrate the program.

## Slide 2 — Solve from Given Conditions (Attila)

We enter the information given in the problem, rather than derivatives or an exact answer. The program constructs supported paths and applies our own differentiation rules. Numerical integration still uses our trapezoidal loop. A limited analytic check is added when a rule matches.

## Slide 3 — Construct the Parameterization (Attila)

The geometry determines how we parameterize. Endpoints alone describe a segment only when the condition says it is a segment. A circle here is parallel to the XY plane. More general spatial curves use their given parameterization. The derivative formulas are generated, not entered.

## Slide 4 — First Kind: Scalar Accumulation (Attila)

The first kind weights a scalar by nonnegative arc length. In space the speed includes the square of z prime as well. With nonnegative density it gives wire mass. A general scalar may be negative. Reversing traversal does not change the value, so we sort bounds without taking the absolute value of the answer.

## Slide 5 — Second Kind: Work in 2D and 3D (Attila)

The spatial vector field has three components, P, Q and R, all of which may depend on x, y and z. The second kind is its dot product with the curve tangent. If z is constant, its differential is zero. On the spatial line (t,t,t) with field (x,y,z), the integrand is three t and the work on zero to one is one point five.

## Slide 6 — Compare the Two Kinds (Attila)

Both integrals follow a curve, but their weights differ. The first uses scalar values and length. The second uses vectors and direction. This is why their reversal rules differ. We do not assume either integral is always positive.

## Slide 7 — Composite Trapezoidal Rule (Attila)

We replace the integrand on each interval by a straight segment. Its signed area is a trapezoid. Summing the trapezoids gives full weight to internal nodes and half weight to the endpoints. For a twice continuously differentiable integrand, the global error is bounded by interval length times h squared times the maximum second derivative divided by twelve.

## Slide 8 — From Mathematics to Python (Amirdank)

Each line implements one part of the formula. We calculate the step, initialize the endpoint weights, visit every interior node, accumulate values, and multiply by the step. For t squared with two intervals, the result is zero point three seven five. The exact value is one third, so the error is visible.

## Slide 9 — Our Own Calculus Implementation (Amirdank)

Differentiation stores an expression and its derivative for each subexpression on a list stack. A product becomes u prime v plus u v prime; a composition uses the chain rule. Polynomial coefficients are ordinary lists. Only explicitly supported primitives are recognized.

## Slide 10 — Spatial Curve and Vector Field (Amirdank)

This is an actual plot from the new spatial plotting function. The curve rises as it turns. The field has rotational and vertical parts. Both contribute one to the integrand, so total work is four pi on zero to two pi. Field arrows are sampled on the curve and normalized in 3D to make their directions readable.

## Slide 11 — Worked GUI Demonstration (Amirdank)

The screenshot is from the current browser. We enter the parabola as it is stated in the problem. The program generates the parameterization and applies the power rule. It shows the square-root speed and actual trapezoids. A supported arc-length primitive independently checks the result.

## Slide 12 — Verified Automatic Calculations (Amirdank)

All original and new test suites were actually run. Independent formulas test the derivative rules. Numerical central differences are used only in tests to check primitives, not to compute curve derivatives. Browser checks cover all four path-description modes and explicit fallback.

## Slide 13 — Accuracy and Convergence (Amirdank)

A nonlinear benchmark is necessary because trapezoids are exact for constant and linear functions in exact arithmetic. For t squared, the exact trapezoidal error is one divided by six n squared. Our measured errors follow that formula. Increasing n by ten reduces error by about one hundred. Very large n eventually encounters rounding limits.

## Slide 14 — Limits and Debugging (Amirdank)

We retained the teacher's library restrictions. Therefore we state exactly what our rules cover. We do not claim general symbolic integration or branch analysis. When no primitive rule applies, the trapezoidal result remains available and the limitation is displayed.

## Slide 15 — Conclusion (Both)

We implemented both kinds of line integrals with one transparent numerical method. The tests connect the formulas to computed results, while the plots explain direction and the vector field. Our next step in the defense is to answer questions and reproduce a small example by hand. Both of us have practiced the whole algorithm.


# Actual automatic-calculus test run

Python 3.14.0; also executed with python -S.

PASS derivative: 7 -> 0.0
PASS derivative: t -> 1.0
PASS derivative: t^0 -> 0.0
PASS derivative: t^3 -> (3.0)*((t)^(2))
PASS derivative: sin(3*t) -> (cos((3.0)*(t)))*(3.0)
PASS derivative: cos(t^2) -> (-(sin((t)^(2))))*((2.0)*(t))
PASS derivative: t*sin(t) -> (sin(t))+((t)*(cos(t)))
PASS derivative: (t+1)/(t+2) -> (((t)+(2.0))-((t)+(1.0)))/(((t)+(2.0))^(2))
PASS derivative: sqrt(t) -> (1.0)/((2.0)*(sqrt(t)))
PASS derivative: exp(2*t) -> (exp((2.0)*(t)))*(2.0)
PASS derivative: ln(t) -> (1.0)/(t)
PASS derivative: 2^t -> ((2.0)^(t))*(0.6931471805599453)
PASS derivative: t^t -> ((t)^(t))*((ln(t))+((t)*((1.0)/(t))))
PASS derivative: tan(t) -> (1.0)/((cos(t))^(2))
PASS derivative: asin(t) -> (1.0)/(sqrt((1.0)-((t)^(2))))
PASS derivative: acos(t) -> (-1.0)/(sqrt((1.0)-((t)^(2))))
PASS derivative: atan(t) -> (1.0)/((1.0)+((t)^(2)))
PASS derivative: sinh(t) -> cosh(t)
PASS derivative: cosh(t) -> sinh(t)
PASS derivative: tanh(t) -> (1.0)/((cosh(t))^(2))
PASS derivative: asinh(t) -> (1.0)/(sqrt((1.0)+((t)^(2))))
PASS unsupported nonsmooth differentiation is explicit
PASS analytic rule: sin(2*t+1)
PASS analytic rule: cos(3*t)
PASS analytic rule: exp(2*t)
PASS analytic rule: 3*t^2+2*t+4
PASS analytic rule: sqrt(1+4*t^2)

| Case | Reference | Numerical | Status |
|---|---:|---:|---|
| Segment length | 1.4142135623730951 | 1.41421356237 | PASS |
| Segment radial work | 10 | 10 | PASS |
| Reversed segment work | -10 | -10 | PASS |
| Graph parabola length | 1.4789428575445975 | 1.47894300662 | PASS |
| Circle rotation work | 6.283185307179586 | 6.28318530718 | PASS |
| Reverse circle first kind | 6.283185307179586 | 6.28318530718 | PASS |
| Radius-two circumference | 12.566370614359172 | 12.5663706144 | PASS |
| Spatial segment work | 1.5 | 1.5 | PASS |
| Explicit helix work | 12.566370614359172 | 12.5663706144 | PASS |
| Graph numerical fallback | None | 2.33976569436 | PASS |

All automatic calculus and condition-solving assertions passed.

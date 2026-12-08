# Actual browser checks — custom 2D/3D version

Shiny 1.9.0; installed Google Chrome driven by Playwright 1.65.3.

- PASS: endpoints generate segment, derivatives and primitive
- PASS: graph y=x^2, automatic derivative and analytic length
- PASS: center/radius generate circle and simplify circulation
- PASS: reverse second-kind circle sign
- PASS: reverse first-kind circle length
- PASS: spatial endpoints, automatic derivatives, R dz and primitive
- PASS: helix, automatic trigonometric derivatives and work
- PASS: unsupported or invalid curve: sin(
- PASS: unsupported or invalid curve: 1/0
- PASS: unsupported or invalid curve: sqrt(-1)
- PASS: unsupported or invalid curve: abs(t)
- PASS: unsupported or invalid curve: __import__('os')
- PASS: rejects n=0
- PASS: rejects n=-10
- PASS: rejects n=2.5
- PASS: rejects n=100001
- PASS: zero interval with automatic derivatives
- PASS: numerical fallback when no primitive rule applies

No browser page errors were observed. Screenshots are actual browser captures.

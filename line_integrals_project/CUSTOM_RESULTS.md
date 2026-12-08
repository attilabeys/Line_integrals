# Actual custom-expression and 3D test run

Python 3.14.0; backend also tested with python -S.

PASS expression: 2+3*4 = 14
PASS expression: (2+3)*4 = 20
PASS expression: 2^3^2 = 512
PASS expression: -2^2 = -4
PASS expression: (-2)^2 = 4
PASS expression: 2^-2 = 0.25
PASS expression: -2^-2 = -0.25
PASS expression: 2^-2^2 = 0.0625
PASS expression: --2 = 2
PASS expression: 8/4/2 = 1
PASS expression: 2**3 = 8
PASS expression: 1e-3+2E+2 = 200.001
PASS expression: sin(pi/2) = 1
PASS expression: -sin(pi/2)^2 = -1
PASS expression: sqrt(4)+exp(0) = 3
PASS expression: ln(e) = 1
PASS expression: log(e) = 1
PASS expression: abs(-3) = 3
PASS expression: asin(1)+acos(0) = 3.14159265359
PASS expression: atan(1) = 0.785398163397
PASS expression: sinh(0)+tanh(0)+asinh(0) = 0
PASS expression: cosh(0)+tan(0) = 1
PASS rejected formula: ''
PASS rejected formula: '2t'
PASS rejected formula: '2(3)'
PASS rejected formula: 'sin t'
PASS rejected formula: 'sin()'
PASS rejected formula: '(1'
PASS rejected formula: '1)'
PASS rejected formula: 'x'
PASS rejected formula: 'z'
PASS rejected formula: 't'
PASS rejected formula: 'foo(2)'
PASS rejected formula: '1,2'
PASS rejected formula: '1//2'
PASS rejected formula: '1+'
PASS rejected formula: '()'
PASS rejected formula: "__import__('os')"
PASS rejected formula: 'math.sin(1)'
PASS rejected formula: '[1]'
PASS rejected formula: '1e999'
PASS rejected formula: '1/0'
PASS rejected formula: 'sqrt(-1)'
PASS rejected formula: 'log(0)'
PASS rejected formula: '(-1)^0.5'
PASS rejected formula: 'exp(1000)'

| Case | Exact | Numerical | Absolute error | Status |
|---|---:|---:|---:|---|
| Custom parabola length | 1.47894285754 | 1.47894300662 | 1.49071e-07 | PASS |
| Scalar depending on y | 1.41421356237 | 1.41421356237 | 0 | PASS |
| Circle work | 6.28318530718 | 6.28318530718 | 0 | PASS |
| Spatial line length | 1.73205080757 | 1.73205080757 | 2.42029e-14 | PASS |
| Spatial radial work | 1.5 | 1.5 | 2.22045e-16 | PASS |
| R dz only | 0.5 | 0.5000005 | 5e-07 | PASS |
| Helix length | 8.88576587632 | 8.88576587632 | 6.39488e-14 | PASS |
| Helix work with R | 12.5663706144 | 12.5663706144 | 0 | PASS |
| Helix scalar z | 27.9154567986 | 27.9154567986 | 3.55271e-15 | PASS |

All custom-expression and 3D assertions passed.

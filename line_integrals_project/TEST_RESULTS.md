# Actual test run

Python 3.14.0 on Windows; 8 December 2026.

Group 7 compares forward/reverse computations; its reference column is the computed orientation reference, not an independent exact value.
Group 10 checks both the printed tolerance and the analytic error 1/(6*n*n), including the approximately 100-fold error reduction.

| Test name | Exact value | Numerical value | Absolute error | PASS/FAIL |
|---|---:|---:|---:|---|
| 1: integral t^2 | 0.333333333333 | 0.3333335 | 1.66667e-07 | PASS |
| 2: straight length | 1.41421356237 | 1.41421356237 | 9.99201e-15 | PASS |
| 3: circumference | 6.28318530718 | 6.28318530718 | 0 | PASS |
| 4: variable density | 1.41421356237 | 1.41421356237 | 0 | PASS |
| 5: radial straight work | 1 | 1 | 2.22045e-16 | PASS |
| 6: circular work | 6.28318530718 | 6.28318530718 | 0 | PASS |
| 7: reverse first line one | 1.41421356237 | 1.41421356237 | 0 | PASS |
| 7: reverse first line sum | 1.41421356237 | 1.41421356237 | 0 | PASS |
| 7: reverse first line squares | 0.942809512987 | 0.942809512987 | 0 | PASS |
| 7: reverse second line radial | -1 | -1 | 0 | PASS |
| 7: reverse second line rotation | -0 | -0 | 0 | PASS |
| 7: reverse second line constant | -1 | -1 | 0 | PASS |
| 7: reverse first circle one | 6.28318530718 | 6.28318530718 | 0 | PASS |
| 7: reverse first circle sum | 3.13210591121e-16 | 3.13210591121e-16 | 0 | PASS |
| 7: reverse first circle squares | 6.28318530718 | 6.28318530718 | 0 | PASS |
| 7: reverse second circle radial | -0 | -0 | 0 | PASS |
| 7: reverse second circle rotation | -6.28318530718 | -6.28318530718 | 0 | PASS |
| 7: reverse second circle constant | 2.41496744925e-16 | 6.15107408802e-16 | 3.73611e-16 | PASS |
| 8: zero first | 0 | 0 | 0 | PASS |
| 8: zero second | 0 | 0 | 0 | PASS |
| 9: invalid n=0, first | ValueError | ValueError | N/A | PASS |
| 9: invalid n=0, second | ValueError | ValueError | N/A | PASS |
| 9: invalid n=-10, first | ValueError | ValueError | N/A | PASS |
| 9: invalid n=-10, second | ValueError | ValueError | N/A | PASS |
| 9: invalid n=2.5, first | ValueError | ValueError | N/A | PASS |
| 9: invalid n=2.5, second | ValueError | ValueError | N/A | PASS |
| 9: invalid n=True, first | ValueError | ValueError | N/A | PASS |
| 9: invalid n=True, second | ValueError | ValueError | N/A | PASS |
| 9: invalid n=10, first | ValueError | ValueError | N/A | PASS |
| 9: invalid n=10, second | ValueError | ValueError | N/A | PASS |
| 9: invalid n=nan, first | ValueError | ValueError | N/A | PASS |
| 9: invalid n=nan, second | ValueError | ValueError | N/A | PASS |
| 9: invalid n=inf, first | ValueError | ValueError | N/A | PASS |
| 9: invalid n=inf, second | ValueError | ValueError | N/A | PASS |
| 10: convergence n=10 | 0.333333333333 | 0.335 | 0.00166667 | PASS |
| 10: convergence n=100 | 0.333333333333 | 0.33335 | 1.66667e-05 | PASS |
| 10: convergence n=1000 | 0.333333333333 | 0.3333335 | 1.66667e-07 | PASS |
| 10: convergence n=10000 | 0.333333333333 | 0.333333335 | 1.66667e-09 | PASS |
| 11: parabola length | 1.47894285754 | 1.47894300662 | 1.49071e-07 | PASS |
| Signed scalar forward | -1.41421356237 | -1.41421356237 | 4.44089e-16 | PASS |
| Signed scalar reversed | -1.41421356237 | -1.41421356237 | 4.44089e-16 | PASS |
| Invalid bound inf | ValueError | ValueError | N/A | PASS |
| Invalid bound nan | ValueError | ValueError | N/A | PASS |
| Invalid bound 0 | ValueError | ValueError | N/A | PASS |
| Invalid bound True | ValueError | ValueError | N/A | PASS |
| Invalid bound None | ValueError | ValueError | N/A | PASS |
| Callback infinite | Rejected | ValueError | N/A | PASS |
| Callback not_a_number | Rejected | ValueError | N/A | PASS |
| Callback singular | Rejected | ZeroDivisionError | N/A | PASS |
| Callback huge | Rejected | ValueError | N/A | PASS |
| Analytic work line radial | 0.39 | 0.39 | 2.22045e-16 | PASS |
| Analytic work line rotation | 0 | 0 | 0 | PASS |
| Analytic work line constant | 1.3 | 1.3 | 2.22045e-16 | PASS |
| Analytic work parabola radial | 0.36855 | 0.368550003295 | 3.2955e-09 | PASS |
| Analytic work parabola rotation | 0.212333333333 | 0.212333336995 | 3.66167e-09 | PASS |
| Analytic work parabola constant | 1.3 | 1.3 | 2.22045e-16 | PASS |
| Analytic work circle radial | 0 | 0 | 0 | PASS |
| Analytic work circle rotation | 1.3 | 1.3 | 2.22045e-16 | PASS |
| Analytic work circle constant | -0.180875852543 | -0.180875852288 | 2.54734e-10 | PASS |

All assertions passed. Convergence tolerances are stated in test_integrals.py.

# Final verification — 8 December 2026

## Five assessment criteria checked against End Term.pdf

The original two-page **End Term.pdf** has now been read from the supplied
Downloads location. Page 1 specifies five criteria worth 3 points each;
page 2 identifies Team 6 and the line-integrals theme. The deadline is
12 December 2026 and the maximum is 15 points. The document is treated as
assignment evidence; it does not override the user's request.

| Criterion | Evidence | Verification |
|---|---|---|
| Mathematical Understanding — 3 | THEORY.md; slides 3–8; function/formula mapping | Formulas, orientation, sign, assumptions and hand solutions reviewed |
| Converting Math to Coding — 3 | THEORY.md formula/code table; slides 7–8; defense guide | Clear variables, step-by-step trapezoid loop, standard lists in visualization |
| Back End in Python — 3 | integration.py, curves.py, fields.py, app.py | Modular functions and docstrings, shared trapezoids, edge checks, Python Shiny GUI |
| Testing and Debugging — 3 | test_integrals.py, TEST_RESULTS.md, DEBUGGING.md | Eleven required groups plus additional edge cases executed; actual failures documented |
| Questions — 3 | defense_guide.md, speech.md, presentation.pptx | Russian line walkthrough, contracts, 30 bilingual Q&A and practice for each student |

The earlier table incorrectly inferred a separate Presentation criterion.
It is corrected above: the PDF requires a PPTX as a deliverable, while the
separate 3-point criterion is Converting Math to Coding. The requested 15-slide
format and expanded eleven test groups come from the user's detailed brief.

The PDF permits only math, Shiny GUI and visualization plug-ins for the
application. The six application/test modules follow this restriction.
Optional authoring/browser-check tools use other packages solely to prepare
and verify artifacts; they are not imported by the application or its tests.

## Detailed checklist

| Requirement | Evidence and status |
|---|---|
| Team names, topic and deadline | README and title slide; implemented |
| Parameter t, bounds, derivatives, tangent, ds | THEORY.md; implemented |
| First kind, wire mass, signed scalar and reversal | Theory + signed-density/reversal assertions; passed |
| Second kind, P/Q, work and direction | Theory + circle/line/reversal assertions; passed |
| Smoothness and continuity assumptions | THEORY and README; documented, not automatically proved |
| Only composite trapezoids | integration.py, shared by both integral functions |
| Formula-to-code explanation | THEORY table and defense guide |
| Three reference curves and fields | curves.py, fields.py and original assertions retained; latest request replaces GUI presets with editable expressions |
| Manual 2D/3D formulas | expressions.py, custom_problem.py, test_custom.py; expression, line, parabola, circle and helix checks passed |
| Automatic solution from conditions | automatic_solver.py constructs supported paths; differentiation.py applies own derivative rules; analytic_rules.py supplies limited primitive rules |
| Positive integer n, zero/negative/fractional n | Backend and browser tests; passed |
| Bad inputs, NaN and infinity | Backend assertions and missing-bound browser test; passed |
| Callback errors and division by zero | Backend deliberately propagates; GUI catches specific arithmetic errors |
| Zero interval | Both backend kinds and GUI; passed |
| First-kind reversal keeps sign of density | Negative-density and reversal assertions; passed |
| Second-kind reversal changes sign | Backend and browser checks; passed |
| Path axes/title/grid/legend/endpoints/arrows/nodes | Actual PNG and browser screenshot visually reviewed |
| Vector field quiver and equal scales | Custom field samples along the curve; 2D equal aspect and 3D box aspect; actual plots reviewed |
| Convergence graph | Actual t² benchmark for four n values; reviewed |
| English one-page Shiny GUI | Actual Chrome interaction; passed |
| Calculate button and consistent result/plot snapshot | Browser snapshot check; passed |
| Result/formulas/n/h/analytic comparison | Numerical result plus generated derivatives, rules, substitutions and a supported primitive when found |
| Bounds control | Segment: generated [0,1]; circle: default [0,2*pi]; other modes use editable given bounds |
| No mathematical integration algorithm in GUI | GUI calls integration.py; formatting/error difference only |
| Required test result table | TEST_RESULTS.md captured from actual run |
| Actual debugging record | DEBUGGING.md; no invented numerical failures |
| 15-slide presentation | PPTX opened and all 15 slides exported by Microsoft PowerPoint |
| Real graphs and screenshot | assets/ files from Matplotlib and real browser |
| English speech, approximately equal split | speech.md + per-slide notes; 1–7 / 8–14 / joint 15 |
| Russian line-by-line explanation | defense_guide.md regenerated for ten modules, including own differentiation and analytic rules |
| Function purpose/arguments/returns/formula/example | defense_guide.md contracts |
| At least 25 questions | 30 bilingual Q&A; all 20 requested questions included |
| Separate practice for both students | End of defense_guide.md |
| Windows commands and pinned versions | README, requirements; Python 3.14.0, Matplotlib 3.10.8, Shiny 1.9.0 |
| Backend without GUI/plot dependencies | `python -S test_integrals.py` passed with site-packages disabled |
| Files portable and inside project | Runtime uses local imports; paths in optional tooling relative to its own directory |
| Original PDF checked | Both pages read; actual five criteria, Team 6 theme, deliverables, library restriction and deadline checked |

## Execution and artifact evidence

- `python test_integrals.py`: passed after fixing an actual console encoding failure.
- `python -S test_integrals.py`: passed, proving backend tests need no site-packages.
- Browser suite: GUI_RESULTS.md records successful checks in installed Google Chrome,
  driven by Playwright 1.65.3. No browser page errors were observed.
- Actual plots were exported with Matplotlib Agg and visually inspected.
- Microsoft PowerPoint opened the deck and exported all fifteen slides to PNG.
  Representative formula, GUI and convergence slides were visually inspected;
  all slide images are included under assets/slides/.
- Optional authoring scripts use additional packages solely to create artifacts
  and test a browser; they are separate from the restricted student application.
- Follow-up review: End Term.pdf read, actual rubric corrected, trapezoidal
  accumulation made explicit, GUI return values simplified to (text, figure),
  and root-folder launch command tested. START_HERE_RU.md explains launching
  with the existing environment without activating it.
- Manual-entry extension: both kinds now share generic 2D/3D integration;
  user-entered formulas use only math and list-based stacks. Original and
  custom tests passed with site-packages disabled. Current browser evidence
  in GUI_RESULTS.md covers editable formulas, worked steps and R dz.
- Current condition-solving extension: derivative inputs removed; segment,
  graph and circle parameterizations generated from geometric data. Original,
  expression and automatic test suites passed. AUTOMATIC_RESULTS.md records
  derivative checks, primitive checks and solved problems. The current browser
  suite covers all four geometry modes without entering derivatives.

## Practical limits

Neither all possible real input values nor arbitrary user callbacks can be
exhaustively tested. The tested presets have no singularities; sampling cannot
detect every problem in an arbitrary supplied function. Huge values, many
circle turns and very small steps can exceed floating-point/display limits.
Current GUI derivatives are generated automatically. Own derivative and
primitive rules are deliberately limited; no general computer algebra,
branch analysis, removable-singularity treatment or implicit-curve solver
is claimed. Analytic constants are computed in floating point.
No guarantee of a particular grade or of students' understanding is made.

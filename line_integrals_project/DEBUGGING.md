# Debugging record

## Automatic-calculus extension

The user chose to retain the teacher's library restrictions. Differentiation
and supported antiderivatives are implemented with our own lists, loops,
calculus rules and math functions. The GUI no longer asks for derivatives.
Independent analytic derivative formulas, primitive checks and original
integral cases were executed; see AUTOMATIC_RESULTS.md.

During documentation generation, a PowerShell-to-Python text pipeline replaced
Russian characters in one Markdown file with question marks. Inspection of
the written file revealed the loss. Rewrote that file using the UTF-8-safe
patch tool; application source and numerical results were unaffected.

Earlier sections below describe previous iterations. Their statements about
manual derivatives are historical, not descriptions of the current GUI.

## Manual-input and 3D extension

The new parser, worked-solution view and spatial integrals were tested with
plain assert checks and actual Chrome interaction. Both the original and
custom test suites passed. Tests cover precedence (including -2^2 and 2^-2),
invalid syntax, mathematical domain failures, user references, 3D orientation,
helix length/work and a nonzero R dz contribution. Worked-panel values for
g=3t with n=2 are independently asserted as 0.375 and 1.125.

The first attempt to start the new test server on port 8000 failed with
WinError 10048 because that port was already in use. The existing server
was left running; the updated version was tested separately on port 8001.
This was a launch/environment conflict, not a numerical failure. To use new
code in an existing server, stop and restart that server.

The earlier review below describes the preceding 2D-only iteration. The
current calculation snapshot now consistently holds three items:
(summary, worked steps, figure), with (message, empty string, None) on error.

## Review against the newly supplied PDF

The original PDF is now available and both pages were read. The earlier
verification table incorrectly treated Presentation as an inferred separate
3-point criterion. The PDF's actual missing criterion was Converting Math to
Coding. Corrected VERIFICATION.md and removed obsolete missing-PDF statements
from README, the slide deck and speech.

For the defense, the trapezoidal loop now separates evaluating g(t), adding
to total, and checking that total is finite. The formula is easier to trace;
the checks are preserved. The GUI calculation now always returns the same
two items: (text, figure), or (error message, None). This removes tuple-length
tests and seven-value unpacking. Plot creation is also inside the calculation's
specific error handler. Numerical and browser tests were rerun after changes.

## Actual observed failures

1. **Windows terminal encoding.** The first execution of `python test_integrals.py`
   stopped with `UnicodeEncodeError` before printing the first numeric row.
   The test label contained a superscript 2, unsupported by the host's cp1251
   output encoding. Replaced the console label with ASCII `t^2`. The ordinary
   Python command then completed all assertions successfully. Mathematics and
   GUI labels did not need changing. See TEST_RESULTS.md for the captured rerun.

2. **Dependency download blocked in the restricted environment.** The initial
   pip installation could not open a network socket (WinError 10013).
   Retried through the environment's approved network permission mechanism in
   a workspace virtual environment. This is an environment setup issue, not
   a numerical implementation failure. Installation and GUI checks are recorded
   in VERIFICATION.md after completion.

3. **Matplotlib selected a broken desktop Tk backend.** The first image export
   failed with `_tkinter.TclError: Can't find a usable init.tcl`. This machine
   lacks a usable Tcl runtime. Selected the noninteractive `Agg` renderer before
   importing pyplot in visualization.py. This is appropriate for Shiny PNG
   output and file export. The plots were regenerated and checked after the fix.

No numerical implementation failure was observed in the initial successful
test run. Do not describe anticipated mistakes as bugs that actually occurred.

The optional browser-check tool also initially passed the built-in list.append
directly as a Playwright event handler. Playwright tried attaching metadata to
that built-in method and raised AttributeError. A normal record_error function
now calls append; the browser suite was rerun. This affected test tooling only.

Shiny 1.9.0 warned that output_text_verbatim is deprecated. Replaced it with
output_text inside an HTML pre element to preserve readable result lines.

## Preventive checks, not historical bugs

Sorting first-kind bounds preserves a negative density. Taking abs(result)
would be wrong; signed-density tests guard against this hypothetical mistake.
Keeping signed bounds in the second kind preserves orientation.
Input validation rejects invalid n, nonfinite values and accumulation overflow.
The backend deliberately propagates arithmetic exceptions; the GUI catches
specific validation/arithmetic errors and displays their messages. There is no
blanket exception handler that silently replaces a failure with zero.

The convergence test uses a nonlinear integrand; constant circle-speed examples
cannot show the general second-order error. Selected GUI input values and the
path are stored in one reactive calculation to prevent stale result/plot pairs.

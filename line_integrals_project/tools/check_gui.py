"""Verify manual entry, worked solutions and 3D in installed Chrome."""

from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[1]


def run(url="http://127.0.0.1:8000"):
    logs = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1100})
        errors = []

        def record_error(error):
            errors.append(error)

        def fill(values):
            for name, value in values.items():
                page.locator("#" + name).fill(value)

        def calculate(expected):
            page.locator("#calculate").click()
            expect(page.locator("#result")).to_contain_text(expected)

        def screenshot(name):
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_function(
                "!document.querySelector('#path').classList"
                ".contains('recalculating')")
            page.screenshot(path=str(ROOT / "assets" / name))

        page.on("pageerror", record_error)
        page.goto(url, wait_until="networkidle")
        result = page.locator("#result")
        steps = page.locator("#steps")
        calculate("Result: 1.41421356237")
        expect(page.locator("#dx")).to_have_count(0)
        expect(steps).to_contain_text("AUTOMATIC DIFFERENTIATION")
        expect(steps).to_contain_text("GIVEN DATA")
        expect(steps).to_contain_text("Segment rule")
        expect(result).to_contain_text("Analytic result")
        logs.append("PASS: endpoints generate segment, derivatives and primitive")

        page.locator("#mode").select_option("graph")
        calculate("Result: 1.47894300662")
        expect(steps).to_contain_text("Power + chain rule")
        expect(steps).to_contain_text("Arc-length rule")
        expect(steps).to_contain_text("Newton-Leibniz")
        logs.append("PASS: graph y=x^2, automatic derivative and analytic length")
        screenshot("gui.png")
        steps.screenshot(path=str(ROOT / "assets" / "worked_steps.png"))

        page.locator("#mode").select_option("circle")
        expect(page.locator("#b")).to_have_value("2*pi")
        page.locator("#kind").select_option("second")
        fill({"p": "-y", "q": "x"})
        calculate("Result: 6.28318530718")
        expect(steps).to_contain_text("g(t) = 1.0")
        expect(result).to_contain_text("Analytic result (supported rule): 6.28318530718")
        logs.append("PASS: center/radius generate circle and simplify circulation")
        fill({"a": "2*pi", "b": "0"})
        calculate("Result: -6.28318530718")
        logs.append("PASS: reverse second-kind circle sign")
        page.locator("#kind").select_option("first")
        calculate("Result: 6.28318530718")
        logs.append("PASS: reverse first-kind circle length")

        page.locator("input[name='dimension'][value='3']").check()
        page.locator("#mode").select_option("segment")
        expect(page.locator("#point_b")).to_have_value("1,1,1")
        page.locator("#kind").select_option("second")
        fill({"p": "x", "q": "y", "r": "z"})
        calculate("Result: 1.5")
        expect(steps).to_contain_text("R(r(t))")
        expect(steps).to_contain_text("Newton-Leibniz")
        screenshot("gui_3d.png")
        logs.append("PASS: spatial endpoints, automatic derivatives, R dz and primitive")

        page.locator("#mode").select_option("parametric")
        fill({"x": "cos(t)", "y": "sin(t)", "z": "t",
              "p": "-y", "q": "x", "r": "1", "b": "2*pi"})
        calculate("Result: 12.5663706144")
        expect(page.locator("#path img")).to_be_visible()
        logs.append("PASS: helix, automatic trigonometric derivatives and work")
        for formula in ["sin(", "1/0", "sqrt(-1)", "abs(t)",
                        "__import__('os')"]:
            fill({"x": formula})
            calculate("Input/calculation error:")
            expect(steps).to_have_text("")
            logs.append("PASS: unsupported or invalid curve: " + formula)
        fill({"x": "cos(t)"})
        for n in ["0", "-10", "2.5", "100001"]:
            fill({"n": n})
            calculate("Input/calculation error:")
            logs.append("PASS: rejects n=" + n)
        fill({"n": "1000", "b": "0"})
        calculate("Result: 0")
        logs.append("PASS: zero interval with automatic derivatives")

        page.locator("input[name='dimension'][value='2']").check()
        page.locator("#mode").select_option("graph")
        page.locator("#kind").select_option("first")
        fill({"f": "exp(x^2)"})
        calculate("Analytic result: not found by the supported rules.")
        expect(page.locator("#path img")).to_be_visible()
        logs.append("PASS: numerical fallback when no primitive rule applies")
        assert not errors, errors
        browser.close()
    (ROOT / "GUI_RESULTS.md").write_text(
        "# Actual browser checks — custom 2D/3D version\n\n"
        "Shiny 1.9.0; installed Google Chrome driven by Playwright 1.65.3.\n\n"
        + "\n".join("- " + log for log in logs)
        + "\n\nNo browser page errors were observed. "
        "Screenshots are actual browser captures.\n", encoding="utf-8")
    print("\n".join(logs))


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000")

"""Check portable artifacts and restricted application source."""

import ast
from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET

from pptx import Presentation


ROOT = Path(__file__).resolve().parents[1]
CORE = ["integration.py", "curves.py", "fields.py", "visualization.py",
        "expressions.py", "custom_problem.py", "app.py",
        "differentiation.py", "analytic_rules.py", "automatic_solver.py",
        "test_integrals.py", "test_custom.py", "test_automatic.py"]


def verify():
    required = CORE + ["README.md", "requirements.txt", "DEBUGGING.md",
                       "presentation.pptx", "defense_guide.md", "speech.md",
                       "THEORY.md", "TEST_RESULTS.md", "GUI_RESULTS.md",
                       "VERIFICATION.md", "CUSTOM_RESULTS.md",
                       "MANUAL_INPUT_RU.md", "AUTOMATIC_SOLVER_RU.md",
                       "AUTOMATIC_RESULTS.md"]
    for name in required:
        assert (ROOT / name).is_file(), name
    for name in CORE:
        source = (ROOT / name).read_text(encoding="utf-8")
        tree = ast.parse(source)
        for number, line in enumerate(source.splitlines(), 1):
            assert len(line) <= 79, (name, number, "line length")
        for node in ast.walk(tree):
            assert not isinstance(node, (ast.ClassDef, ast.Lambda)), name
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name.split(".")[0] not in (
                        "numpy", "scipy", "sympy", "pandas")
            if isinstance(node, ast.ImportFrom):
                assert node.module.split(".")[0] not in (
                    "numpy", "scipy", "sympy", "pandas")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in ("eval", "exec")
    prs = Presentation(ROOT / "presentation.pptx")
    assert len(prs.slides) == 15
    for slide in prs.slides:
        assert slide.has_notes_slide
        assert slide.notes_slide.notes_text_frame.text.strip()
        for shape in slide.shapes:
            assert shape.left >= 0 and shape.top >= 0
            assert shape.left + shape.width <= prs.slide_width
            assert shape.top + shape.height <= prs.slide_height
    with zipfile.ZipFile(ROOT / "presentation.pptx") as archive:
        assert archive.testzip() is None
        for name in archive.namelist():
            if name.endswith(".xml") or name.endswith(".rels"):
                ET.fromstring(archive.read(name))
    print("PASS: required files, syntax, 79-column source, restricted imports,")
    print("no classes/lambdas/eval/exec, 15 slides with notes, shape bounds,")
    print("PowerPoint ZIP integrity and XML parsing.")


if __name__ == "__main__":
    verify()

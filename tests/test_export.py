# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
import datetime as dt
import os
import subprocess
import sys
from pathlib import Path

from invariant_court.export import export_tests
from invariant_court.hunt import hunt
from invariant_court.store import Court

D = dt.date(2026, 12, 8)
ROOT = Path(__file__).resolve().parent.parent


def run_pytest(path, cwd):
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(path)],
        cwd=cwd,
        env={**os.environ, "PYTHONPATH": os.pathsep.join(str(ROOT / p) for p in ("src", "examples"))},
        capture_output=True,
        text=True,
    )


def setup(tmp_path, verdict):
    court = Court(tmp_path)
    court.record(hunt("shop:average", max_examples=50))
    c = court.cases()[0]
    court.rule(c.fingerprint, verdict, note="n", today=D)
    out = tmp_path / "test_court_regressions.py"
    n = export_tests(court, out)
    return c, out, n


def test_export_counts_and_names(tmp_path):
    c, out, n = setup(tmp_path, "intended")
    assert n == 1
    src = out.read_text()
    assert f"def test_court_{c.fingerprint}(" in src
    compile(src, str(out), "exec")


def test_intended_crash_is_pinned_and_passes(tmp_path):
    _, out, _ = setup(tmp_path, "intended")
    r = run_pytest(out, tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr


def test_bug_crash_fails_until_fixed(tmp_path):
    _, out, _ = setup(tmp_path, "bug")
    r = run_pytest(out, tmp_path)
    assert r.returncode == 1, r.stdout + r.stderr
    assert "1 failed" in r.stdout


def test_unruled_cases_are_not_exported(tmp_path):
    court = Court(tmp_path)
    court.record(hunt("shop:average", max_examples=50))
    out = tmp_path / "t.py"
    assert export_tests(court, out) == 0


def test_quotes_in_note_and_unparsable_inputs(tmp_path):
    from invariant_court.case import Case

    court = Court(tmp_path)
    ok = Case(
        target="shop:average",
        kind="crash",
        detail="ZeroDivisionError",
        inputs={"values": "[]"},
        message="m",
    )
    odd = Case(
        target="shop:average",
        kind="crash",
        detail="ValueError",
        inputs={"values": "<object at 0x1>"},
        message='say "hi"',
    )
    court.record([ok, odd])
    court.rule(ok.fingerprint, "intended", note='empty list is "undefined"', today=D)
    court.rule(odd.fingerprint, "bug", note="it's odd", today=D)
    out = tmp_path / "t.py"
    assert export_tests(court, out) == 2
    src = out.read_text()
    compile(src, str(out), "exec")
    assert src.count(f"def test_court_{odd.fingerprint}(") == 1
    r = run_pytest(out, tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "1 passed, 1 skipped" in r.stdout


def _layout_problems(src: str) -> list[str]:
    lines = src.split("\n")
    problems = []
    if not src.endswith("\n") or src.endswith("\n\n"):
        problems.append("file must end with exactly one newline")
    for i, line in enumerate(lines):
        if line.startswith("def ") and i + 1 < len(lines) and not lines[i + 1].strip():
            problems.append(f"blank line right after {line!r}")
        two_blank = not lines[i - 1].strip() and not lines[i - 2].strip() and lines[i - 3].strip()
        if line.startswith("def ") and not two_blank:
            problems.append(f"{line!r} must be preceded by exactly two blank lines")
    return problems


def test_generated_file_is_clean(tmp_path):
    _, out, _ = setup(tmp_path, "bug")  # a bug + crash case: pytest is not needed
    src = out.read_text()
    assert _layout_problems(src) == []
    assert "import pytest" not in src
    lint = subprocess.run(
        [sys.executable, "-m", "ruff", "check", "--isolated", "--select", "F,W", str(out)],
        capture_output=True,
        text=True,
    )
    assert lint.returncode == 0, lint.stdout + lint.stderr


def test_generated_file_imports_pytest_when_used(tmp_path):
    _, out, _ = setup(tmp_path, "intended")  # uses pytest.raises
    src = out.read_text()
    assert _layout_problems(src) == []
    assert "\nimport pytest\n" in src


def test_generated_strings_use_double_quotes_when_possible():
    from invariant_court.export import _lit

    assert _lit("plain text") == '"plain text"'
    assert _lit("it's odd") == '"it\'s odd"'
    assert eval(_lit('say "hi"')) == 'say "hi"'
    assert eval(_lit("both ' and \"")) == "both ' and \""

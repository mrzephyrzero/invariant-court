# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECTIONS = [
    "Why",
    "How it works",
    "Install",
    "Quick start",
    "Rulings",
    "GitHub Action",
    "Design notes",
    "License",
]


def test_readme_sections_in_order():
    text = (ROOT / "README.md").read_text()
    heads = [line[3:].strip() for line in text.splitlines() if line.startswith("## ")]
    assert [h for h in heads if h in SECTIONS] == SECTIONS


def test_readme_quick_start_commands():
    text = (ROOT / "README.md").read_text()
    for cmd in ("court hunt shop:average", "court docket", "court rule", "court export"):
        assert cmd in text


def test_action_writes_step_summary():
    text = (ROOT / "action.yml").read_text()
    assert "composite" in text and "court docket --format markdown" in text and "GITHUB_STEP_SUMMARY" in text


def test_ci_runs_lint_and_tests():
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    for s in ("ruff check", "ruff format --check", "pytest"):
        assert s in text

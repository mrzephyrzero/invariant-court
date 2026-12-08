# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
import datetime as dt

from invariant_court.case import Case
from invariant_court.render import docket_markdown, docket_text

D = dt.date(2026, 12, 8)
C = Case(
    target="shop:average",
    kind="crash",
    detail="ZeroDivisionError",
    inputs={"values": "[]"},
    message="division by zero",
)


def test_markdown_has_header_scenario_and_commands():
    md = docket_markdown([C], D)
    assert md.startswith("## Invariant Court docket, 2026-12-08")
    assert C.scenario() in md
    assert f"court rule {C.fingerprint} bug" in md
    assert f"court rule {C.fingerprint} intended" in md


def test_markdown_empty():
    assert "Nothing to rule on today." in docket_markdown([], D)


def test_text_numbers_cases():
    txt = docket_text([C, C], D)
    assert "1." in txt and "2." in txt
    assert C.fingerprint in txt

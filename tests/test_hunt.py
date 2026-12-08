# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
from invariant_court.hunt import hunt


def test_finds_crash_with_small_input():
    cases = hunt("shop:average", max_examples=100)
    crash = [c for c in cases if c.kind == "crash"]
    assert len(crash) == 1
    assert crash[0].detail == "ZeroDivisionError"
    assert crash[0].inputs == {"values": "[]"}
    assert crash[0].target == "shop:average"


def test_finds_invariant_violation():
    cases = hunt("shop:cart_total", max_examples=300)
    inv = [c for c in cases if c.kind == "invariant"]
    assert [c.detail for c in inv] == ["total is never negative"]
    assert inv[0].message.startswith("returned ")
    assert set(inv[0].inputs) == {"prices", "discount_percent"}


def test_clean_target_has_no_cases():
    assert hunt("shop:greet", max_examples=50) == []


def test_one_case_per_fingerprint():
    cases = hunt("shop:cart_total", max_examples=300)
    fps = [c.fingerprint for c in cases]
    assert len(fps) == len(set(fps))


def test_deterministic_with_same_seed():
    a = hunt("shop:cart_total", max_examples=100, seed=7)
    b = hunt("shop:cart_total", max_examples=100, seed=7)
    assert a == b


def test_ignore_expected_exceptions():
    assert [
        c for c in hunt("shop:average", max_examples=100, ignore=(ZeroDivisionError,)) if c.kind == "crash"
    ] == []


def test_raising_check_counts_as_violation(tmp_path, monkeypatch):
    (tmp_path / "badcheck.py").write_text(
        "from invariant_court import invariant\n"
        "@invariant('explodes', lambda result, **kw: 1 / 0)\n"
        "def f(x: int) -> int:\n"
        "    return x\n"
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    cases = hunt("badcheck:f", max_examples=10)
    assert [(c.kind, c.detail) for c in cases] == [("invariant", "explodes")]
    assert "ZeroDivisionError" in cases[0].message

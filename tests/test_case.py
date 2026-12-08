# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
from invariant_court.case import Case


def make(**kw):
    base = dict(
        target="shop:average",
        kind="crash",
        detail="ZeroDivisionError",
        inputs={"values": "[]"},
        message="division by zero",
    )
    base.update(kw)
    return Case(**base)


def test_fingerprint_is_short_hex_and_stable():
    c = make()
    assert len(c.fingerprint) == 12
    int(c.fingerprint, 16)
    assert c.fingerprint == make().fingerprint


def test_fingerprint_ignores_inputs_and_message():
    # one case per distinct failure, not per generated example
    assert make().fingerprint == make(inputs={"values": "[0, 0]"}, message="other").fingerprint


def test_fingerprint_depends_on_target_kind_detail():
    fps = {
        make().fingerprint,
        make(target="shop:cart_total").fingerprint,
        make(kind="invariant").fingerprint,
        make(detail="ValueError").fingerprint,
    }
    assert len(fps) == 4


def test_dict_roundtrip():
    c = make()
    d = c.to_dict()
    assert d["fingerprint"] == c.fingerprint
    assert Case.from_dict(d) == c


def test_case_is_frozen():
    import dataclasses

    import pytest

    with pytest.raises(dataclasses.FrozenInstanceError):
        make().kind = "x"


def test_crash_scenario_reads_like_a_sentence():
    s = make().scenario()
    assert s == "Calling average(values=[]) raised ZeroDivisionError: division by zero."


def test_invariant_scenario():
    c = make(
        target="shop:cart_total",
        kind="invariant",
        detail="total is never negative",
        inputs={"prices": "[1]", "discount_percent": "200"},
        message="returned -1.0",
    )
    assert c.scenario() == (
        "Calling cart_total(prices=[1], discount_percent=200) broke the rule "
        "'total is never negative': returned -1.0."
    )

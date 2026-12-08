# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
import datetime as dt

import pytest

from invariant_court.case import Case
from invariant_court.store import Court, CourtError

D1 = dt.date(2026, 12, 8)
D2 = dt.date(2026, 12, 9)


def case(detail, target="shop:average"):
    return Case(target=target, kind="crash", detail=detail, inputs={"values": "[]"}, message="m")


@pytest.fixture
def court(tmp_path):
    return Court(tmp_path)


def test_record_returns_only_new(court):
    assert court.record([case("A"), case("B")]) == [case("A"), case("B")]
    assert court.record([case("A"), case("C")]) == [case("C")]
    assert [c.detail for c in court.cases()] == ["A", "B", "C"]


def test_persists_in_dot_court(tmp_path):
    Court(tmp_path).record([case("A")])
    assert (tmp_path / ".court" / "cases.json").exists()
    assert [c.detail for c in Court(tmp_path).cases()] == ["A"]


def test_rule_by_prefix(court):
    c = case("A")
    court.record([c])
    court.rule(c.fingerprint[:6], "bug", note="must not crash", today=D1)
    r = court.rulings()[c.fingerprint]
    assert r == {"verdict": "bug", "note": "must not crash", "date": "2026-12-08"}
    assert court.pending() == []


@pytest.mark.parametrize("prefix", ["", "abc", "zzzzzz"])
def test_rule_rejects_short_or_unknown_prefix(court, prefix):
    court.record([case("A")])
    with pytest.raises(CourtError):
        court.rule(prefix, "bug", today=D1)


def test_rule_rejects_bad_verdict(court):
    c = case("A")
    court.record([c])
    with pytest.raises(CourtError):
        court.rule(c.fingerprint, "maybe", today=D1)


def test_ambiguous_prefix(court, monkeypatch):
    a, b = case("A"), case("B")
    court.record([a, b])
    common = 0
    while a.fingerprint[common] == b.fingerprint[common]:
        common += 1
    if common >= 4:
        with pytest.raises(CourtError):
            court.rule(a.fingerprint[:common], "bug", today=D1)


def test_docket_is_throttled_per_day(court):
    cs = [case(x) for x in "ABCDE"]
    court.record(cs)
    assert court.docket(size=3, today=D1) == cs[:3]
    court.rule(cs[0].fingerprint, "intended", today=D1)
    court.rule(cs[1].fingerprint, "bug", today=D1)
    # two ruled today: only one more seat on today's docket
    assert court.docket(size=3, today=D1) == [cs[2]]
    # a new day resets the budget
    assert court.docket(size=3, today=D2) == cs[2:5]


def test_rulings_persist(tmp_path):
    c = case("A")
    Court(tmp_path).record([c])
    Court(tmp_path).rule(c.fingerprint, "intended", today=D1)
    assert Court(tmp_path).rulings()[c.fingerprint]["verdict"] == "intended"


def test_record_dedupes_within_one_batch(court):
    assert court.record([case("A"), case("A")]) == [case("A")]
    assert len(court.cases()) == 1


def test_root_may_be_a_string(tmp_path):
    Court(str(tmp_path)).record([case("A")])
    assert (tmp_path / ".court" / "cases.json").exists()

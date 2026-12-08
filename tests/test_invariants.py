# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
from invariant_court.invariants import invariant, invariants_of


def test_decorator_keeps_function_working():
    @invariant("positive", lambda result, **kw: result > 0)
    def f(x: int) -> int:
        return x + 1

    assert f(1) == 2


def test_stacked_invariants_in_source_order():
    @invariant("a", lambda result, **kw: True)
    @invariant("b", lambda result, **kw: True)
    def f(x: int) -> int:
        return x

    assert [name for name, _ in invariants_of(f)] == ["a", "b"]


def test_check_receives_result_and_arguments():
    seen = {}

    def check(result, **kw):
        seen.update(kw, result=result)
        return True

    @invariant("spy", check)
    def f(x: int, y: int) -> int:
        return x * y

    name, fn = invariants_of(f)[0]
    assert fn(6, x=2, y=3) is True
    assert seen == {"x": 2, "y": 3, "result": 6}


def test_plain_function_has_none():
    def g(x: int) -> int:
        return x

    assert invariants_of(g) == []


def test_exported_from_package():
    import invariant_court

    assert invariant_court.invariant is invariant

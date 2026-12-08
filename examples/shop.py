# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
"""A tiny module with the kind of bugs AI-written code often has."""

from invariant_court import invariant


@invariant("total is never negative", lambda result, **kw: result >= 0)
def cart_total(prices: list[int], discount_percent: int) -> float:
    """Sum the prices and apply a percentage discount."""
    subtotal = sum(prices)
    return subtotal - subtotal * discount_percent / 100


def average(values: list[int]) -> float:
    """Arithmetic mean. Forgets the empty list."""
    return sum(values) / len(values)


def greet(name: str) -> str:
    """Never fails: used to check that clean targets produce no cases."""
    return f"Hello, {name}"


def untyped(x):  # no annotation: discovery must refuse it
    return x

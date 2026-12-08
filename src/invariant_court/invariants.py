# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero

from collections.abc import Callable

# Type alias for better readability
InvariantCheck = Callable[..., bool]


def invariant(name: str, check: InvariantCheck) -> Callable[[Callable], Callable]:
    """
    Decorator that adds an invariant to a function.

    Args:
        name: Name of the invariant
        check: Function that checks the invariant, called as check(result, **arguments)

    Returns:
        A decorator that modifies the function in-place
    """

    def decorator(func: Callable) -> Callable:
        # Ensure the function has the __court_invariants__ attribute
        if not hasattr(func, "__court_invariants__"):
            func.__court_invariants__ = []

        # Prepend the new invariant (to maintain source order)
        old = func.__court_invariants__
        func.__court_invariants__ = [(name, check), *old]

        return func

    return decorator


def invariants_of(func: Callable) -> list[tuple[str, InvariantCheck]]:
    """
    Get all invariants of a function.

    Args:
        func: Function to get invariants from

    Returns:
        List of (name, check) tuples, or empty list if none
    """
    if hasattr(func, "__court_invariants__"):
        return func.__court_invariants__.copy()
    return []

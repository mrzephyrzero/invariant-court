# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero

from __future__ import annotations

from typing import Any

from hypothesis import HealthCheck, Phase, given, settings
from hypothesis import seed as hypothesis_seed

from invariant_court.case import Case
from invariant_court.discover import load_target, strategies_for
from invariant_court.invariants import invariants_of


def hunt(
    spec: str,
    max_examples: int = 200,
    seed: int = 0,
    ignore: tuple[type[BaseException], ...] = (),
) -> list[Case]:
    """
    Run generated inputs and collect distinct failures.

    :param spec: Target specification in "module:function" format
    :param max_examples: Maximum number of examples to generate
    :param seed: Random seed for reproducibility
    :param ignore: Exception types to ignore during execution
    :return: List of distinct failure cases, sorted by kind and detail
    """
    func = load_target(spec)
    strats = strategies_for(func)
    invs = invariants_of(func)

    cases: list[Case] = []

    def run() -> None:
        @hypothesis_seed(seed)
        @settings(
            max_examples=max_examples,
            database=None,
            deadline=None,
            phases=[Phase.generate],
            suppress_health_check=list(HealthCheck),
        )
        @given(**strats)
        def inner_run(**kw: Any) -> None:
            inputs = {name: repr(value) for name, value in kw.items()}
            try:
                result = func(**kw)
            except ignore:
                # Skip examples that raise ignored exceptions
                return
            except Exception as e:
                # Record crash case
                cases.append(
                    Case(
                        spec,
                        "crash",
                        type(e).__name__,
                        inputs,
                        str(e),
                    )
                )
                return

            # Check invariants
            for name, check in invs:
                try:
                    ok = check(result, **kw)
                except Exception as e:
                    # Check itself raised an exception
                    message = f"check raised {type(e).__name__}: {e}"
                    cases.append(
                        Case(
                            spec,
                            "invariant",
                            name,
                            inputs,
                            message,
                        )
                    )
                    continue

                if not ok:
                    message = f"returned {result!r}"
                    cases.append(
                        Case(
                            spec,
                            "invariant",
                            name,
                            inputs,
                            message,
                        )
                    )

        inner_run()

    run()

    # Remove duplicates by fingerprint, keeping the one with smallest total input length
    seen: dict[str, Case] = {}
    for case in cases:
        fp = case.fingerprint
        if fp not in seen:
            seen[fp] = case
        else:
            existing = seen[fp]
            # Keep the case with smaller total input repr length
            current_len = sum(len(s) for s in case.inputs.values())
            existing_len = sum(len(s) for s in existing.inputs.values())
            if current_len < existing_len:
                seen[fp] = case

    result = list(seen.values())
    # Sort by (kind, detail)
    result.sort(key=lambda c: (c.kind, c.detail))
    return result

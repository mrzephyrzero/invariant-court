# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero

from datetime import date

from invariant_court.case import Case


def docket_markdown(cases: list[Case], day: date) -> str:
    lines = [f"## Invariant Court docket, {day.isoformat()}", ""]

    if not cases:
        lines.append("Nothing to rule on today.")
    else:
        for i, case in enumerate(cases, 1):
            lines.append(f"{i}. {case.scenario()}")
            rule_line = (
                f"   Rule it: `court rule {case.fingerprint} bug` or `court rule {case.fingerprint} intended`"
            )
            lines.append(rule_line)

    lines.append("")
    lines.append("_One small docket a day. Each ruling becomes a regression test via `court export`._")

    return "\n".join(lines)


def docket_text(cases: list[Case], day: date) -> str:
    lines = [f"Invariant Court docket, {day.isoformat()}", ""]

    if not cases:
        lines.append("Nothing to rule on today.")
    else:
        for i, case in enumerate(cases, 1):
            lines.append(f"{i}. {case.scenario()}")
            fingerprint_line = f"   [{case.fingerprint}] court rule {case.fingerprint} bug | intended"
            lines.append(fingerprint_line)

    return "\n".join(lines)

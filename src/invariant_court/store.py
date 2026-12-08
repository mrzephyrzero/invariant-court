# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from invariant_court.case import Case


class CourtError(Exception):
    pass


@dataclass
class Court:
    root: Path | str

    def __post_init__(self):
        self.root = Path(self.root)

    def cases(self) -> list[Case]:
        cases_file = self.root / ".court" / "cases.json"
        if not cases_file.exists():
            return []

        with open(cases_file) as f:
            return [Case.from_dict(c) for c in json.load(f)]

    def record(self, cases: list[Case]) -> list[Case]:
        seen_fingerprints = set()
        new_cases = []
        all_cases = self.cases()

        for case in cases:
            if case.fingerprint in seen_fingerprints:
                continue
            seen_fingerprints.add(case.fingerprint)

            if any(c.fingerprint == case.fingerprint for c in all_cases):
                continue

            new_cases.append(case)

        if not new_cases:
            return []

        all_cases.extend(new_cases)
        self._persist_cases(all_cases)
        return new_cases

    def rulings(self) -> dict:
        rulings_file = self.root / ".court" / "rulings.json"
        if not rulings_file.exists():
            return {}

        with open(rulings_file) as f:
            return json.load(f)

    def rule(self, prefix: str, verdict: str, note: str = "", today: date | None = None) -> None:
        if len(prefix) < 4:
            raise CourtError("Prefix must be at least 4 characters long.")

        all_cases = self.cases()
        matching_fingerprints = [c.fingerprint for c in all_cases if c.fingerprint.startswith(prefix)]

        if not matching_fingerprints:
            raise CourtError("No case found with the given prefix.")

        if len(matching_fingerprints) > 1:
            raise CourtError("Prefix is ambiguous.")

        fingerprint = matching_fingerprints[0]

        if verdict not in ("bug", "intended"):
            raise CourtError("Verdict must be 'bug' or 'intended'.")

        if today is None:
            today = date.today()

        rulings = self.rulings()
        rulings[fingerprint] = {
            "verdict": verdict,
            "note": note,
            "date": today.isoformat(),
        }
        self._persist_rulings(rulings)

    def pending(self) -> list[Case]:
        rulings = self.rulings()
        all_cases = self.cases()
        return [c for c in all_cases if c.fingerprint not in rulings]

    def docket(self, size: int = 3, today: date | None = None) -> list[Case]:
        if today is None:
            today = date.today()

        pending_cases = self.pending()
        ruled_today_count = sum(1 for r in self.rulings().values() if r["date"] == today.isoformat())
        available_seats = max(0, size - ruled_today_count)
        return pending_cases[:available_seats]

    def _persist_cases(self, cases: list[Case]) -> None:
        os.makedirs(self.root / ".court", exist_ok=True)
        cases_file = self.root / ".court" / "cases.json"
        with open(cases_file, "w") as f:
            json.dump([c.to_dict() for c in cases], f, indent=2)

    def _persist_rulings(self, rulings: dict) -> None:
        os.makedirs(self.root / ".court", exist_ok=True)
        rulings_file = self.root / ".court" / "rulings.json"
        with open(rulings_file, "w") as f:
            json.dump(rulings, f, indent=2)

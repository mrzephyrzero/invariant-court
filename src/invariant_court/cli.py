# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero

import argparse
import sys
from datetime import date
from pathlib import Path

from invariant_court.discover import TargetError
from invariant_court.export import export_tests
from invariant_court.hunt import hunt
from invariant_court.render import docket_markdown, docket_text
from invariant_court.store import Court, CourtError


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    parser = argparse.ArgumentParser(prog="court")
    parser.add_argument("--dir", default=".", help="project root holding .court/")

    subparsers = parser.add_subparsers(dest="command", required=True)

    hunt_parser = subparsers.add_parser("hunt")
    hunt_parser.add_argument("targets", nargs="+")
    hunt_parser.add_argument("--max-examples", type=int, default=200)
    hunt_parser.add_argument("--seed", type=int, default=0)

    docket_parser = subparsers.add_parser("docket")
    docket_parser.add_argument("--size", type=int, default=3)
    docket_parser.add_argument("--format", choices=["text", "markdown"], default="text")

    rule_parser = subparsers.add_parser("rule")
    rule_parser.add_argument("fingerprint")
    rule_parser.add_argument("verdict", choices=["bug", "intended"])
    rule_parser.add_argument("--note", default="")

    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("--out", default="tests/test_court_regressions.py")

    args = parser.parse_args(argv)

    court = Court(Path(args.dir))

    try:
        if args.command == "hunt":
            total_new = 0
            for target in args.targets:
                cases = hunt(target, max_examples=args.max_examples, seed=args.seed)
                new_cases = court.record(cases)
                total_new += len(new_cases)
            print(f"{total_new} new case{'s' if total_new != 1 else ''}")
        elif args.command == "docket":
            cases = court.docket(size=args.size)
            today = date.today()
            if args.format == "markdown":
                print(docket_markdown(cases, today))
            else:
                print(docket_text(cases, today))
        elif args.command == "rule":
            court.rule(args.fingerprint, args.verdict, args.note)
            # Find the full fingerprint
            all_cases = court.cases()
            full_fingerprint = [
                c.fingerprint for c in all_cases if c.fingerprint.startswith(args.fingerprint)
            ][0]
            print(f"Ruled {full_fingerprint}: {args.verdict}")
        elif args.command == "export":
            count = export_tests(court, Path(args.out))
            print(f"Wrote {count} regression test{'s' if count != 1 else ''} to {args.out}")
    except (TargetError, CourtError) as e:
        print(f"court: {e}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

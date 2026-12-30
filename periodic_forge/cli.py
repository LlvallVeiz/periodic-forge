"""Command-line interface: element, search, table, molar, config,
compare, quiz, stats.  ``--json`` is available where it makes sense."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter

from .electron import electron_configuration, is_exception, oxidation_states, valence_electrons
from .elements import ELEMENTS, Element, get_element, search_elements
from .formula import FormulaError, analyse
from .quiz import generate_quiz, score_quiz
from .table import compare, render_table


def _element_dict(e: Element) -> dict:
    d = e.to_dict()
    d["electron_configuration"] = electron_configuration(e)
    d["configuration_exception"] = is_exception(e)
    d["valence_electrons"] = valence_electrons(e)
    d["oxidation_states"] = list(oxidation_states(e))
    return d


def _print_element(e: Element) -> None:
    d = _element_dict(e)
    en = d["electronegativity"]
    ox = ", ".join(f"{s:+d}" for s in d["oxidation_states"]) or "not listed"
    weight = f"{d['atomic_weight']}" + (" (bracket mass number, synthetic)" if d["synthetic"] else "")
    print(f"{e.symbol} — {e.name_en} / {e.name_id} (Z={e.z})")
    print(f"  atomic weight      : {weight}")
    print(f"  group / period     : {e.group if e.group is not None else '— (f-block)'} / {e.period}")
    print(f"  block / category   : {e.block} / {e.category}")
    print(f"  phase at STP       : {e.phase}")
    print(f"  electronegativity  : {en if en is not None else 'not established'} (Pauling)")
    print(f"  electron config    : {d['electron_configuration']}"
          + ("  [Aufbau exception]" if d["configuration_exception"] else ""))
    print(f"  valence electrons  : {d['valence_electrons']} (estimate)")
    print(f"  oxidation states   : {ox} (common only)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="periodic-forge",
        description="Periodic table toolkit: elements, configurations, molar mass, quiz.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("element", help="show one element by symbol, name (EN/ID) or Z")
    p.add_argument("query")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("search", help="search/filter elements")
    p.add_argument("text", nargs="?", default=None, help="symbol or name substring (EN/ID)")
    p.add_argument("--group", type=int)
    p.add_argument("--period", type=int)
    p.add_argument("--block", choices=list("spdf"))
    p.add_argument("--category")
    p.add_argument("--phase", choices=["solid", "liquid", "gas", "unknown"])
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("table", help="print the ASCII periodic table")

    p = sub.add_parser("molar", help="molar mass + composition of a formula, e.g. Ca(OH)2")
    p.add_argument("formula")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("config", help="electron configuration of an element")
    p.add_argument("query")
    p.add_argument("--full", action="store_true", help="full configuration, no noble-gas shorthand")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("compare", help="compare two elements")
    p.add_argument("a")
    p.add_argument("b")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("quiz", help="seeded quiz; answers are read line-by-line from stdin")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--count", type=int, default=5)
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("stats", help="dataset statistics")
    p.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "element":
            element = get_element(args.query)
            if args.json:
                print(json.dumps(_element_dict(element), indent=2))
            else:
                _print_element(element)
        elif args.command == "search":
            results = search_elements(
                args.text, group=args.group, period=args.period,
                block=args.block, category=args.category, phase=args.phase,
            )
            if args.json:
                print(json.dumps([e.to_dict() for e in results], indent=2))
            else:
                for e in results:
                    print(f"{e.z:>3}  {e.symbol:<3} {e.name_en:<14} {e.name_id:<14} "
                          f"{e.category:<24} {e.phase}")
                print(f"{len(results)} element(s)")
        elif args.command == "table":
            print(render_table())
        elif args.command == "molar":
            result = analyse(args.formula)
            if args.json:
                print(json.dumps(result, indent=2))
            else:
                print(f"{result['formula']}: {result['molar_mass_g_per_mol']:.3f} g/mol "
                      f"({result['total_atoms']} atoms)")
                for row in result["composition"]:
                    print(f"  {row['symbol']:<3} x{row['count']:<3} "
                          f"{row['mass']:>9.3f} g/mol  {row['mass_fraction'] * 100:6.2f}%  "
                          f"({row['name_en']} / {row['name_id']})")
        elif args.command == "config":
            element = get_element(args.query)
            config = electron_configuration(element, shorthand=not args.full)
            if args.json:
                print(json.dumps({
                    "symbol": element.symbol,
                    "z": element.z,
                    "configuration": config,
                    "exception": is_exception(element),
                    "valence_electrons": valence_electrons(element),
                    "oxidation_states": list(oxidation_states(element)),
                }, indent=2))
            else:
                print(f"{element.symbol} (Z={element.z}): {config}"
                      + ("  [Aufbau exception]" if is_exception(element) else ""))
                print(f"valence electrons (estimate): {valence_electrons(element)}")
        elif args.command == "compare":
            result = compare(args.a, args.b)
            if args.json:
                print(json.dumps(result, indent=2))
            else:
                _print_element(get_element(args.a))
                print()
                _print_element(get_element(args.b))
                print()
                for note in result["notes"]:
                    print(f"- {note}")
        elif args.command == "quiz":
            questions = generate_quiz(seed=args.seed, count=args.count)
            answers = []
            for i, question in enumerate(questions, start=1):
                if not args.json:
                    print(f"Q{i}. {question.prompt}", flush=True)
                line = sys.stdin.readline()
                answers.append(line.strip() if line else "")
            result = score_quiz(questions, answers)
            if args.json:
                print(json.dumps(result, indent=2))
            else:
                for row in result["results"]:
                    mark = "OK " if row["correct"] else "X  "
                    print(f"{mark} {row['prompt']} -> {row['given'] or '(blank)'}"
                          + ("" if row["correct"] else f"  (expected: {row['expected']})"))
                print(f"Score: {result['correct']}/{result['total']} ({result['percent']}%)")
        elif args.command == "stats":
            stats = {
                "elements": len(ELEMENTS),
                "by_block": dict(sorted(Counter(e.block for e in ELEMENTS).items())),
                "by_category": dict(sorted(Counter(e.category for e in ELEMENTS).items())),
                "by_phase": dict(sorted(Counter(e.phase for e in ELEMENTS).items())),
                "synthetic": sum(1 for e in ELEMENTS if e.synthetic),
                "with_electronegativity": sum(1 for e in ELEMENTS if e.electronegativity is not None),
            }
            if args.json:
                print(json.dumps(stats, indent=2))
            else:
                print(f"elements: {stats['elements']}")
                for key in ("by_block", "by_category", "by_phase"):
                    print(key + ": " + ", ".join(f"{k}={v}" for k, v in stats[key].items()))
                print(f"synthetic (bracket mass): {stats['synthetic']}")
                print(f"with Pauling electronegativity: {stats['with_electronegativity']}")
    except (KeyError, FormulaError, ValueError) as exc:
        print(f"error: {exc.args[0] if exc.args else exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

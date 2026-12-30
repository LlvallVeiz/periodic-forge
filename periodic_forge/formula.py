"""Chemical formula parsing and molar-mass calculation.

Grammar (recursive descent, no eval)::

    formula := term+
    term    := element [count] | '(' formula ')' [count]
    element := [A-Z] [a-z]?        (must be a real element symbol)
    count   := [0-9]+              (must be >= 1)

Nested parentheses are supported, e.g. ``Al2(SO4)3`` and
``K4(ON(SO3)2)2``.  Charges, hydrates (``CuSO4.5H2O``), brackets and
isotope labels are intentionally *not* supported and raise
:class:`FormulaError` with a clear message, as do unknown symbols and
unbalanced parentheses.  Molar masses use the dataset's standard atomic
weights, so H2O = 2*1.008 + 15.999 = 18.015 g/mol.
"""

from __future__ import annotations

from collections import Counter

from .elements import BY_SYMBOL


class FormulaError(ValueError):
    """Raised for unknown symbols or malformed formulas."""


class _Parser:
    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0

    def _peek(self) -> str:
        return self.text[self.pos] if self.pos < len(self.text) else ""

    def _count(self) -> int:
        start = self.pos
        while self._peek().isdigit():
            self.pos += 1
        if start == self.pos:
            return 1
        value = int(self.text[start:self.pos])
        if value < 1:
            raise FormulaError(f"count must be >= 1 in formula {self.text!r}")
        return value

    def parse_formula(self, nested: bool = False) -> Counter:
        counts: Counter = Counter()
        terms = 0
        while self.pos < len(self.text):
            ch = self._peek()
            if ch == ")":
                if not nested:
                    raise FormulaError(f"unbalanced ')' in formula {self.text!r}")
                break
            if ch == "(":
                self.pos += 1
                inner = self.parse_formula(nested=True)
                if self._peek() != ")":
                    raise FormulaError(f"unbalanced '(' in formula {self.text!r}")
                self.pos += 1
                multiplier = self._count()
                for symbol, n in inner.items():
                    counts[symbol] += n * multiplier
            elif ch.isupper():
                symbol = ch
                self.pos += 1
                if self._peek().islower():
                    symbol += self._peek()
                    self.pos += 1
                if symbol not in BY_SYMBOL:
                    raise FormulaError(f"unknown element symbol {symbol!r} in formula {self.text!r}")
                counts[symbol] += self._count()
            elif ch.isspace():
                raise FormulaError(f"whitespace is not allowed in formula {self.text!r}")
            else:
                raise FormulaError(
                    f"unexpected character {ch!r} at position {self.pos} in formula {self.text!r}"
                )
            terms += 1
        if terms == 0:
            raise FormulaError(f"empty formula {self.text!r}")
        return counts


def parse_formula(formula: str) -> dict[str, int]:
    """Element -> atom count for a formula, e.g. Ca(OH)2 -> {'Ca':1,'O':2,'H':2}."""
    if not isinstance(formula, str) or not formula.strip():
        raise FormulaError("formula must be a non-empty string")
    parser = _Parser(formula.strip())
    counts = parser.parse_formula()
    if parser.pos != len(parser.text):
        raise FormulaError(f"trailing characters in formula {formula!r}")
    # Order by atomic number for stable, readable output.
    return dict(sorted(counts.items(), key=lambda kv: BY_SYMBOL[kv[0]].z))


def molar_mass(formula: str) -> float:
    """Molar mass in g/mol using standard atomic weights."""
    return sum(BY_SYMBOL[s].atomic_weight * n for s, n in parse_formula(formula).items())


def composition(formula: str) -> list[dict]:
    """Per-element breakdown: count, mass contribution, mass fraction."""
    counts = parse_formula(formula)
    total = sum(BY_SYMBOL[s].atomic_weight * n for s, n in counts.items())
    rows = []
    for symbol, n in counts.items():
        element = BY_SYMBOL[symbol]
        mass = element.atomic_weight * n
        rows.append({
            "symbol": symbol,
            "name_en": element.name_en,
            "name_id": element.name_id,
            "count": n,
            "atomic_weight": element.atomic_weight,
            "mass": mass,
            "mass_fraction": mass / total,
        })
    return rows


def analyse(formula: str) -> dict:
    """Full analysis dict (JSON-ready) for a formula."""
    rows = composition(formula)
    return {
        "formula": formula.strip(),
        "molar_mass_g_per_mol": sum(r["mass"] for r in rows),
        "total_atoms": sum(r["count"] for r in rows),
        "composition": rows,
    }

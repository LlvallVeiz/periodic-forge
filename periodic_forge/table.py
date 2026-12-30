"""ASCII periodic table rendering (18 columns, f-block rows below)."""

from __future__ import annotations

from .elements import BY_Z, ELEMENTS

_CELL = 4  # width per column, e.g. " Fe " / "    "


def _cell(symbol: str | None) -> str:
    return f"{symbol:^4}" if symbol else " " * _CELL


def render_table() -> str:
    """Render the periodic table as aligned ASCII text.

    Main body: periods 1-7 x groups 1-18.  The f-block placeholder cells
    in periods 6/7 show ``La*`` / ``Ac*``; the lanthanide (57-71) and
    actinide (89-103) rows are printed below, offset to start under
    group 3, matching the conventional layout.
    """
    lines: list[str] = []
    header = "    " + "".join(f"{g:^4}" for g in range(1, 19))
    lines.append(header.rstrip())
    by_pos = {(e.period, e.group): e for e in ELEMENTS if e.group is not None}
    for period in range(1, 8):
        cells = []
        for group in range(1, 19):
            if group == 3 and period == 6:
                cells.append(_cell("La*"))
            elif group == 3 and period == 7:
                cells.append(_cell("Ac*"))
            else:
                element = by_pos.get((period, group))
                cells.append(_cell(element.symbol if element else None))
        lines.append((f"{period:<4}" + "".join(cells)).rstrip())
    lines.append("")
    for label, lo, hi in (("La*", 57, 71), ("Ac*", 89, 103)):
        symbols = [BY_Z[z].symbol for z in range(lo, hi + 1)]
        # Offset so the row starts under group 3 (label + 2 empty columns).
        lines.append((f"{label:<4}" + " " * (_CELL * 2) + "".join(_cell(s) for s in symbols)).rstrip())
    return "\n".join(lines)


def compare(a_query: str | int, b_query: str | int) -> dict:
    """Side-by-side comparison of two elements (JSON-ready dict)."""
    from .electron import electron_configuration, oxidation_states, valence_electrons
    from .elements import get_element

    def describe(query: str | int) -> dict:
        e = get_element(query)
        d = e.to_dict()
        d["electron_configuration"] = electron_configuration(e)
        d["valence_electrons"] = valence_electrons(e)
        d["oxidation_states"] = list(oxidation_states(e))
        return d

    a, b = describe(a_query), describe(b_query)
    notes = []
    heavier = a if a["atomic_weight"] > b["atomic_weight"] else b
    notes.append(f"{heavier['symbol']} is heavier ({heavier['atomic_weight']} vs "
                 f"{min(a['atomic_weight'], b['atomic_weight'])})")
    ea, eb = a["electronegativity"], b["electronegativity"]
    if ea is not None and eb is not None and ea != eb:
        more = a if ea > eb else b
        notes.append(f"{more['symbol']} is more electronegative (Pauling {max(ea, eb)} vs {min(ea, eb)})")
    if a["category"] == b["category"]:
        notes.append(f"both are {a['category']}s" if not a["category"].endswith("s")
                     else f"both are {a['category']}")
    if a["group"] is not None and a["group"] == b["group"]:
        notes.append(f"same group ({a['group']})")
    if a["period"] == b["period"]:
        notes.append(f"same period ({a['period']})")
    return {"a": a, "b": b, "notes": notes}

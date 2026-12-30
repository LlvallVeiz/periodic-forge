"""Electron configurations via the Madelung (Aufbau / n+l) rule.

Configurations are *generated* by filling orbitals in Madelung order
(1s 2s 2p 3s 3p 4s 3d 4p 5s 4d 5p 6s 4f 5d 6p 7s 5f 6d 7p), then applying
the well-known ground-state exceptions listed in ``EXCEPTIONS`` (Cr, Cu,
Nb, Mo, Ru, Rh, Pd, Ag, La, Ce, Gd, Pt, Au, Ac, Th, Pa, U, Np, Cm, Lr).
These anomalies arise because half-filled/filled d and f subshells and
near-degenerate (n-1)d / ns / (n-2)f levels shift the true ground state
away from the simple filling order.  For the heaviest elements the
configuration is predicted rather than spectroscopically established;
treat Z >= 104 results as predictions.

Display order: orbitals are written sorted by principal quantum number n,
then s < p < d < f -- the conventional written form, e.g. iron is
``[Ar] 3d6 4s2`` (not filling order ``4s2 3d6``).  The filling order is
available separately via :func:`filling_order`.

Valence estimate: for s/p-block elements, electrons in the highest-n
shell; for d-block, ns + (n-1)d; for f-block, ns + (n-1)d only (the (n-2)f electrons are largely
core-like, consistent with the common +3 state of lanthanides).
This is a group-like electron count, *not* a claim about how many
electrons actually participate in bonding for transition metals.

Oxidation states: only common, well-established states are listed --
main-group elements plus a few familiar transition metals (Fe +2/+3,
Cu +1/+2, Zn +2, Ag +1, ...).  An empty tuple means "not listed here",
never "no oxidation states exist"; nothing is invented to fill gaps.
"""

from __future__ import annotations

from .elements import Element, get_element

# Madelung filling order with subshell capacities.
_FILLING: list[tuple[str, int]] = [
    ("1s", 2), ("2s", 2), ("2p", 6), ("3s", 2), ("3p", 6),
    ("4s", 2), ("3d", 10), ("4p", 6), ("5s", 2), ("4d", 10),
    ("5p", 6), ("6s", 2), ("4f", 14), ("5d", 10), ("6p", 6),
    ("7s", 2), ("5f", 14), ("6d", 10), ("7p", 6),
]
_CAPACITY = dict(_FILLING)
_NOBLE_GASES = [(2, "He"), (10, "Ne"), (18, "Ar"), (36, "Kr"), (54, "Xe"), (86, "Rn")]

# Ground-state exceptions: Z -> {orbital: electron count} overriding the
# Aufbau result for those orbitals (total electron count is preserved).
EXCEPTIONS: dict[int, dict[str, int]] = {
    24: {"3d": 5, "4s": 1},                    # Cr: half-filled 3d
    29: {"3d": 10, "4s": 1},                   # Cu: filled 3d
    41: {"4d": 4, "5s": 1},                    # Nb
    42: {"4d": 5, "5s": 1},                    # Mo
    44: {"4d": 7, "5s": 1},                    # Ru
    45: {"4d": 8, "5s": 1},                    # Rh
    46: {"4d": 10, "5s": 0},                   # Pd
    47: {"4d": 10, "5s": 1},                   # Ag
    57: {"4f": 0, "5d": 1, "6s": 2},           # La
    58: {"4f": 1, "5d": 1, "6s": 2},           # Ce
    64: {"4f": 7, "5d": 1, "6s": 2},           # Gd: half-filled 4f
    78: {"5d": 9, "6s": 1},                    # Pt
    79: {"5d": 10, "6s": 1},                   # Au
    89: {"5f": 0, "6d": 1, "7s": 2},           # Ac
    90: {"5f": 0, "6d": 2, "7s": 2},           # Th
    91: {"5f": 2, "6d": 1, "7s": 2},           # Pa
    92: {"5f": 3, "6d": 1, "7s": 2},           # U
    93: {"5f": 4, "6d": 1, "7s": 2},           # Np
    96: {"5f": 7, "6d": 1, "7s": 2},           # Cm: half-filled 5f
    103: {"5f": 14, "6d": 0, "7s": 2, "7p": 1},  # Lr: predicted 7p1
}

# Common oxidation states only; empty = not listed (see module docstring).
OXIDATION_STATES: dict[str, tuple[int, ...]] = {
    "H": (-1, 1), "Li": (1,), "Be": (2,), "B": (3,),
    "C": (-4, -2, 2, 4), "N": (-3, -2, -1, 1, 2, 3, 4, 5),
    "O": (-2, -1), "F": (-1,),
    "Na": (1,), "Mg": (2,), "Al": (3,), "Si": (-4, 4),
    "P": (-3, 3, 5), "S": (-2, 2, 4, 6), "Cl": (-1, 1, 3, 5, 7),
    "K": (1,), "Ca": (2,), "Sc": (3,), "Ti": (2, 3, 4),
    "V": (2, 3, 4, 5), "Cr": (2, 3, 6), "Mn": (2, 3, 4, 6, 7),
    "Fe": (2, 3), "Co": (2, 3), "Ni": (2,), "Cu": (1, 2), "Zn": (2,),
    "Ga": (3,), "Ge": (2, 4), "As": (-3, 3, 5), "Se": (-2, 4, 6),
    "Br": (-1, 1, 3, 5, 7), "Rb": (1,), "Sr": (2,), "Y": (3,),
    "Zr": (4,), "Nb": (5,), "Mo": (6,), "Ag": (1,), "Cd": (2,),
    "In": (3,), "Sn": (2, 4), "Sb": (-3, 3, 5), "Te": (-2, 4, 6),
    "I": (-1, 1, 3, 5, 7), "Cs": (1,), "Ba": (2,),
    "La": (3,), "Ce": (3, 4), "Eu": (2, 3), "Gd": (3,), "Lu": (3,),
    "Hf": (4,), "Ta": (5,), "W": (6,), "Pt": (2, 4), "Au": (1, 3),
    "Hg": (1, 2), "Tl": (1, 3), "Pb": (2, 4), "Bi": (3, 5),
    "Fr": (1,), "Ra": (2,), "Ac": (3,), "Th": (4,), "U": (4, 6),
}


def filling_order() -> list[str]:
    """Orbital names in Madelung filling order."""
    return [name for name, _ in _FILLING]


def _aufbau(z: int) -> dict[str, int]:
    remaining = z
    config: dict[str, int] = {}
    for name, capacity in _FILLING:
        if remaining <= 0:
            break
        take = min(capacity, remaining)
        config[name] = take
        remaining -= take
    if remaining:
        raise ValueError(f"atomic number {z} exceeds known orbitals")
    return config


def orbital_occupancy(query: str | int | Element) -> dict[str, int]:
    """Ground-state orbital occupancy, e.g. Fe -> {..., '3d': 6, '4s': 2}."""
    element = query if isinstance(query, Element) else get_element(query)
    config = _aufbau(element.z)
    for orbital, count in EXCEPTIONS.get(element.z, {}).items():
        if count:
            config[orbital] = count
        else:
            config.pop(orbital, None)
    assert sum(config.values()) == element.z
    return config


def _sort_key(orbital: str) -> tuple[int, int]:
    return int(orbital[0]), "spdf".index(orbital[1])


def _format(config: dict[str, int]) -> str:
    parts = [f"{name}{config[name]}" for name in sorted(config, key=_sort_key)]
    return " ".join(parts)


def electron_configuration(query: str | int | Element, *, shorthand: bool = True) -> str:
    """Written configuration, noble-gas shorthand by default.

    >>> electron_configuration("Fe")
    '[Ar] 3d6 4s2'
    >>> electron_configuration("H")
    '1s1'
    """
    element = query if isinstance(query, Element) else get_element(query)
    config = orbital_occupancy(element)
    if shorthand:
        core_z, core_symbol = 0, None
        for z, symbol in _NOBLE_GASES:
            if z < element.z:
                core_z, core_symbol = z, symbol
        if core_symbol is not None:
            core = _aufbau(core_z)
            rest = {k: v for k, v in config.items() if core.get(k, 0) != v}
            # Orbitals shared with the core keep only the excess (none in
            # practice for ground states here, but stay correct anyway).
            rest = {k: v - core.get(k, 0) for k, v in rest.items() if v - core.get(k, 0) > 0}
            return f"[{core_symbol}] {_format(rest)}" if rest else f"[{core_symbol}]"
    return _format(config)


def valence_electrons(query: str | int | Element) -> int:
    """Valence-electron estimate (method and limits in module docstring)."""
    element = query if isinstance(query, Element) else get_element(query)
    config = orbital_occupancy(element)
    n = element.period  # outer shell; Pd has no 5s electron, so use period
    if element.block in ("s", "p"):
        return sum(c for name, c in config.items() if int(name[0]) == n)
    if element.block == "d":
        return sum(
            c for name, c in config.items()
            if int(name[0]) == n or (int(name[0]) == n - 1 and name[1] == "d")
        )
    return sum(  # f-block: ns + (n-1)d, f electrons treated as core-like
        c for name, c in config.items()
        if int(name[0]) == n or (int(name[0]) == n - 1 and name[1] == "d")
    )


def oxidation_states(query: str | int | Element) -> tuple[int, ...]:
    """Common oxidation states, or () if not listed for this element."""
    element = query if isinstance(query, Element) else get_element(query)
    return OXIDATION_STATES.get(element.symbol, ())


def is_exception(query: str | int | Element) -> bool:
    element = query if isinstance(query, Element) else get_element(query)
    return element.z in EXCEPTIONS

"""Dataset of the 118 chemical elements.

Data conventions (see README for sources and limitations)
---------------------------------------------------------
* Standard atomic weights follow the CIAAW conventional values (abridged,
  rounded as commonly tabulated, e.g. H 1.008, Fe 55.845).  Elements without
  a standard atomic weight (Tc, Pm and the synthetic/heavy elements) carry
  the bracketed mass number of a well-known long-lived isotope instead and
  are flagged ``synthetic=True`` where they do not occur naturally in
  appreciable amounts; such masses are *not* standard atomic weights.
* Group: IUPAC 1-18.  The lanthanides (Z 57-71) and actinides (Z 89-103)
  are given ``group=None`` (the common 18-column table convention in which
  La/Ac head the f-block rows; Sc and Y are then the only group-3 members
  shown in the main body).  This is a display convention, not a claim that
  the group-3 membership question (La/Ac vs Lu/Lr) is settled.
* Block: s / p / d / f by the differentiating electron (He is s-block
  although displayed in group 18).
* Phase at STP is approximate: gas / liquid / solid, or ``unknown`` for
  elements only made atom-by-atom (Z >= 104).
* Electronegativity is the Pauling value where one is commonly tabulated;
  ``None`` where none is established (noble gases, most synthetic elements).
  Values are never invented to fill a gap.
* Indonesian names use common Indonesian usage (Besi, Emas, Perak, ...);
  where Indonesian usage is essentially the international name with local
  spelling, that spelling is given (Hidrogen, Oksigen, ...).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Element:
    z: int                      # atomic number
    symbol: str
    name_en: str
    name_id: str                # Indonesian name
    atomic_weight: float        # CIAAW conventional value, or bracket mass number
    group: int | None           # 1-18, None for lanthanides/actinides
    period: int                 # 1-7
    block: str                  # 's' | 'p' | 'd' | 'f'
    category: str
    phase: str                  # 'solid' | 'liquid' | 'gas' | 'unknown' (at STP, approx.)
    electronegativity: float | None  # Pauling, None if not established
    synthetic: bool = False     # no standard atomic weight / not naturally occurring

    def to_dict(self) -> dict:
        return {
            "z": self.z,
            "symbol": self.symbol,
            "name_en": self.name_en,
            "name_id": self.name_id,
            "atomic_weight": self.atomic_weight,
            "group": self.group,
            "period": self.period,
            "block": self.block,
            "category": self.category,
            "phase": self.phase,
            "electronegativity": self.electronegativity,
            "synthetic": self.synthetic,
        }


# Raw rows: symbol, English name, Indonesian name, atomic weight,
# Pauling electronegativity (None = not established), synthetic flag.
# Z is the 1-based position in this list; group/period/block/category/phase
# are derived by the documented rules below so the table stays consistent.
_RAW: list[tuple[str, str, str, float, float | None, bool]] = [
    ("H", "Hydrogen", "Hidrogen", 1.008, 2.20, False),
    ("He", "Helium", "Helium", 4.0026, None, False),
    ("Li", "Lithium", "Litium", 6.94, 0.98, False),
    ("Be", "Beryllium", "Berilium", 9.0122, 1.57, False),
    ("B", "Boron", "Boron", 10.81, 2.04, False),
    ("C", "Carbon", "Karbon", 12.011, 2.55, False),
    ("N", "Nitrogen", "Nitrogen", 14.007, 3.04, False),
    ("O", "Oxygen", "Oksigen", 15.999, 3.44, False),
    ("F", "Fluorine", "Fluor", 18.998, 3.98, False),
    ("Ne", "Neon", "Neon", 20.180, None, False),
    ("Na", "Sodium", "Natrium", 22.990, 0.93, False),
    ("Mg", "Magnesium", "Magnesium", 24.305, 1.31, False),
    ("Al", "Aluminium", "Aluminium", 26.982, 1.61, False),
    ("Si", "Silicon", "Silikon", 28.085, 1.90, False),
    ("P", "Phosphorus", "Fosfor", 30.974, 2.19, False),
    ("S", "Sulfur", "Belerang", 32.06, 2.58, False),
    ("Cl", "Chlorine", "Klor", 35.45, 3.16, False),
    ("Ar", "Argon", "Argon", 39.948, None, False),
    ("K", "Potassium", "Kalium", 39.098, 0.82, False),
    ("Ca", "Calcium", "Kalsium", 40.078, 1.00, False),
    ("Sc", "Scandium", "Skandium", 44.956, 1.36, False),
    ("Ti", "Titanium", "Titanium", 47.867, 1.54, False),
    ("V", "Vanadium", "Vanadium", 50.942, 1.63, False),
    ("Cr", "Chromium", "Krom", 51.996, 1.66, False),
    ("Mn", "Manganese", "Mangan", 54.938, 1.55, False),
    ("Fe", "Iron", "Besi", 55.845, 1.83, False),
    ("Co", "Cobalt", "Kobalt", 58.933, 1.88, False),
    ("Ni", "Nickel", "Nikel", 58.693, 1.91, False),
    ("Cu", "Copper", "Tembaga", 63.546, 1.90, False),
    ("Zn", "Zinc", "Seng", 65.38, 1.65, False),
    ("Ga", "Gallium", "Galium", 69.723, 1.81, False),
    ("Ge", "Germanium", "Germanium", 72.630, 2.01, False),
    ("As", "Arsenic", "Arsen", 74.922, 2.18, False),
    ("Se", "Selenium", "Selenium", 78.971, 2.55, False),
    ("Br", "Bromine", "Brom", 79.904, 2.96, False),
    ("Kr", "Krypton", "Kripton", 83.798, None, False),
    ("Rb", "Rubidium", "Rubidium", 85.468, 0.82, False),
    ("Sr", "Strontium", "Stronsium", 87.62, 0.95, False),
    ("Y", "Yttrium", "Itrium", 88.906, 1.22, False),
    ("Zr", "Zirconium", "Zirkonium", 91.224, 1.33, False),
    ("Nb", "Niobium", "Niobium", 92.906, 1.60, False),
    ("Mo", "Molybdenum", "Molibdenum", 95.95, 2.16, False),
    ("Tc", "Technetium", "Teknesium", 98, 1.90, True),
    ("Ru", "Ruthenium", "Rutenium", 101.07, 2.20, False),
    ("Rh", "Rhodium", "Rodium", 102.91, 2.28, False),
    ("Pd", "Palladium", "Paladium", 106.42, 2.20, False),
    ("Ag", "Silver", "Perak", 107.87, 1.93, False),
    ("Cd", "Cadmium", "Kadmium", 112.41, 1.69, False),
    ("In", "Indium", "Indium", 114.82, 1.78, False),
    ("Sn", "Tin", "Timah", 118.71, 1.96, False),
    ("Sb", "Antimony", "Antimon", 121.76, 2.05, False),
    ("Te", "Tellurium", "Telurium", 127.60, 2.10, False),
    ("I", "Iodine", "Iodium", 126.90, 2.66, False),
    ("Xe", "Xenon", "Xenon", 131.29, None, False),
    ("Cs", "Caesium", "Sesium", 132.91, 0.79, False),
    ("Ba", "Barium", "Barium", 137.33, 0.89, False),
    ("La", "Lanthanum", "Lantanum", 138.91, 1.10, False),
    ("Ce", "Cerium", "Serium", 140.12, 1.12, False),
    ("Pr", "Praseodymium", "Praseodimium", 140.91, 1.13, False),
    ("Nd", "Neodymium", "Neodimium", 144.24, 1.14, False),
    ("Pm", "Promethium", "Prometium", 145, None, True),
    ("Sm", "Samarium", "Samarium", 150.36, 1.17, False),
    ("Eu", "Europium", "Europium", 151.96, None, False),
    ("Gd", "Gadolinium", "Gadolinium", 157.25, 1.20, False),
    ("Tb", "Terbium", "Terbium", 158.93, 1.20, False),
    ("Dy", "Dysprosium", "Disprosium", 162.50, 1.22, False),
    ("Ho", "Holmium", "Holmium", 164.93, 1.23, False),
    ("Er", "Erbium", "Erbium", 167.26, 1.24, False),
    ("Tm", "Thulium", "Tulium", 168.93, 1.25, False),
    ("Yb", "Ytterbium", "Iterbium", 173.05, None, False),
    ("Lu", "Lutetium", "Lutesium", 174.97, 1.27, False),
    ("Hf", "Hafnium", "Hafnium", 178.49, 1.30, False),
    ("Ta", "Tantalum", "Tantalum", 180.95, 1.50, False),
    ("W", "Tungsten", "Wolfram", 183.84, 2.36, False),
    ("Re", "Rhenium", "Renium", 186.21, 1.90, False),
    ("Os", "Osmium", "Osmium", 190.23, 2.20, False),
    ("Ir", "Iridium", "Iridium", 192.22, 2.20, False),
    ("Pt", "Platinum", "Platina", 195.08, 2.28, False),
    ("Au", "Gold", "Emas", 196.97, 2.54, False),
    ("Hg", "Mercury", "Raksa", 200.59, 2.00, False),
    ("Tl", "Thallium", "Talium", 204.38, 1.62, False),
    ("Pb", "Lead", "Timbal", 207.2, 2.33, False),
    ("Bi", "Bismuth", "Bismut", 208.98, 2.02, False),
    ("Po", "Polonium", "Polonium", 209, 2.00, False),
    ("At", "Astatine", "Astatin", 210, 2.20, False),
    ("Rn", "Radon", "Radon", 222, None, False),
    ("Fr", "Francium", "Fransium", 223, 0.70, False),
    ("Ra", "Radium", "Radium", 226, 0.90, False),
    ("Ac", "Actinium", "Aktinium", 227, 1.10, False),
    ("Th", "Thorium", "Torium", 232.04, 1.30, False),
    ("Pa", "Protactinium", "Protaktinium", 231.04, 1.50, False),
    ("U", "Uranium", "Uranium", 238.03, 1.38, False),
    ("Np", "Neptunium", "Neptunium", 237, 1.36, True),
    ("Pu", "Plutonium", "Plutonium", 244, 1.28, True),
    ("Am", "Americium", "Amerisium", 243, None, True),
    ("Cm", "Curium", "Kurium", 247, None, True),
    ("Bk", "Berkelium", "Berkelium", 247, None, True),
    ("Cf", "Californium", "Kalifornium", 251, None, True),
    ("Es", "Einsteinium", "Einsteinium", 252, None, True),
    ("Fm", "Fermium", "Fermium", 257, None, True),
    ("Md", "Mendelevium", "Mendelevium", 258, None, True),
    ("No", "Nobelium", "Nobelium", 259, None, True),
    ("Lr", "Lawrencium", "Lawrensium", 262, None, True),
    ("Rf", "Rutherfordium", "Rutherfordium", 267, None, True),
    ("Db", "Dubnium", "Dubnium", 268, None, True),
    ("Sg", "Seaborgium", "Seaborgium", 269, None, True),
    ("Bh", "Bohrium", "Bohrium", 270, None, True),
    ("Hs", "Hassium", "Hassium", 277, None, True),
    ("Mt", "Meitnerium", "Meitnerium", 278, None, True),
    ("Ds", "Darmstadtium", "Darmstadtium", 281, None, True),
    ("Rg", "Roentgenium", "Roentgenium", 282, None, True),
    ("Cn", "Copernicium", "Kopernisium", 285, None, True),
    ("Nh", "Nihonium", "Nihonium", 286, None, True),
    ("Fl", "Flerovium", "Flerovium", 289, None, True),
    ("Mc", "Moscovium", "Moskovium", 290, None, True),
    ("Lv", "Livermorium", "Livermorium", 293, None, True),
    ("Ts", "Tennessine", "Tenesin", 294, None, True),
    ("Og", "Oganesson", "Oganeson", 294, None, True),
]

_GASES = {"H", "N", "O", "F", "Cl", "He", "Ne", "Ar", "Kr", "Xe", "Rn"}
_LIQUIDS = {"Br", "Hg"}  # the two elements liquid at/near room temperature & STP
_METALLOIDS = {"B", "Si", "Ge", "As", "Sb", "Te"}
_POST_TRANSITION = {"Al", "Ga", "In", "Sn", "Tl", "Pb", "Bi", "Po"}
_REACTIVE_NONMETALS = {"H", "C", "N", "O", "P", "S", "Se"}
_HALOGENS = {"F", "Cl", "Br", "I", "At"}


def _period(z: int) -> int:
    for period, hi in ((1, 2), (2, 10), (3, 18), (4, 36), (5, 54), (6, 86), (7, 118)):
        if z <= hi:
            return period
    raise ValueError(z)


def _group(z: int) -> int | None:
    if 57 <= z <= 71 or 89 <= z <= 103:
        return None  # lanthanides / actinides, see module docstring
    if z == 1:
        return 1
    if z == 2:
        return 18
    p = _period(z)
    if p in (2, 3):
        start = 3 if p == 2 else 11
        offset = z - start  # 0..7
        return offset + 1 if offset < 2 else offset + 11  # 1,2,13..18
    if p in (4, 5):
        start = 19 if p == 4 else 37
        return z - start + 1  # 1..18
    # periods 6 and 7, f-block already excluded above
    start = 55 if p == 6 else 87
    offset = z - start
    return offset + 1 if offset < 2 else offset - 13  # Cs/Ba=1/2, Hf/Rf=4 .. Rn/Og=18


def _block(z: int, group: int | None) -> str:
    if z == 2:
        return "s"  # helium: 1s2, displayed in group 18
    if group is None:
        return "f"
    if group <= 2:
        return "s"
    if group <= 12:
        return "d"
    return "p"


def _category(z: int, symbol: str, group: int | None) -> str:
    if 57 <= z <= 71:
        return "lanthanide"
    if 89 <= z <= 103:
        return "actinide"
    if z >= 104:
        return "unknown"  # properties predicted, not established
    if symbol in _METALLOIDS:
        return "metalloid"
    if symbol in _POST_TRANSITION:
        return "post-transition metal"
    if symbol in _REACTIVE_NONMETALS:
        return "reactive nonmetal"
    if symbol in _HALOGENS:
        return "halogen"
    if group == 18:
        return "noble gas"
    if group == 1:
        return "alkali metal"
    if group == 2:
        return "alkaline earth metal"
    return "transition metal"


def _phase(z: int, symbol: str) -> str:
    if symbol in _GASES:
        return "gas"
    if symbol in _LIQUIDS:
        return "liquid"
    if z >= 104:
        return "unknown"
    return "solid"


def _build() -> tuple[Element, ...]:
    elements = []
    for i, (symbol, name_en, name_id, weight, en, synthetic) in enumerate(_RAW, start=1):
        group = _group(i)
        elements.append(
            Element(
                z=i,
                symbol=symbol,
                name_en=name_en,
                name_id=name_id,
                atomic_weight=float(weight),
                group=group,
                period=_period(i),
                block=_block(i, group),
                category=_category(i, symbol, group),
                phase=_phase(i, symbol),
                electronegativity=en,
                synthetic=synthetic,
            )
        )
    return tuple(elements)


ELEMENTS: tuple[Element, ...] = _build()
BY_SYMBOL: dict[str, Element] = {e.symbol: e for e in ELEMENTS}
BY_Z: dict[int, Element] = {e.z: e for e in ELEMENTS}


def get_element(query: str | int) -> Element:
    """Look up by atomic number, symbol, or English/Indonesian name.

    Case-insensitive for names; symbols match case-insensitively too
    (``fe``, ``FE`` and ``Fe`` all find iron).  Raises ``KeyError`` if
    nothing matches.
    """
    if isinstance(query, int):
        try:
            return BY_Z[query]
        except KeyError:
            raise KeyError(f"no element with atomic number {query}") from None
    q = str(query).strip()
    if q.isdigit():
        return get_element(int(q))
    for e in ELEMENTS:
        if q.lower() in (e.symbol.lower(), e.name_en.lower(), e.name_id.lower()):
            return e
    raise KeyError(f"unknown element: {query!r}")


def search_elements(
    text: str | None = None,
    *,
    group: int | None = None,
    period: int | None = None,
    block: str | None = None,
    category: str | None = None,
    phase: str | None = None,
) -> list[Element]:
    """Filter elements.  ``text`` matches symbol or EN/ID name (substring,
    case-insensitive); the keyword filters match exactly (case-insensitive
    for strings).  All supplied criteria must hold."""
    out = []
    for e in ELEMENTS:
        if text:
            t = text.strip().lower()
            if t not in e.symbol.lower() and t not in e.name_en.lower() and t not in e.name_id.lower():
                continue
        if group is not None and e.group != group:
            continue
        if period is not None and e.period != period:
            continue
        if block is not None and e.block != block.lower():
            continue
        if category is not None and e.category.lower() != category.strip().lower():
            continue
        if phase is not None and e.phase != phase.strip().lower():
            continue
        out.append(e)
    return out

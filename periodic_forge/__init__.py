"""periodic-forge: a periodic table toolkit (stdlib only)."""

from .electron import electron_configuration, oxidation_states, valence_electrons
from .elements import ELEMENTS, Element, get_element, search_elements
from .formula import FormulaError, analyse, composition, molar_mass, parse_formula
from .quiz import generate_quiz, score_quiz
from .table import compare, render_table

__version__ = "1.0.0"
__all__ = [
    "ELEMENTS", "Element", "FormulaError", "analyse", "compare", "composition",
    "electron_configuration", "generate_quiz", "get_element", "molar_mass",
    "oxidation_states", "parse_formula", "render_table", "score_quiz",
    "search_elements", "valence_electrons",
]

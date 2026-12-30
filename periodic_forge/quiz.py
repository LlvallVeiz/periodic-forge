"""Seeded periodic-table quiz: deterministic questions, pure scoring.

Question kinds:
* ``symbol_to_name`` -- "What is the name of Fe?" (English or Indonesian
  name accepted, case-insensitive)
* ``name_to_symbol`` -- "What is the symbol for Gold / Emas?"
* ``atomic_number``  -- "What is the atomic number of Fe (Iron)?"

Generation uses ``random.Random(seed)`` so a given seed always produces
the same quiz -- handy for tests, worksheets and repeatable practice.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from .elements import ELEMENTS, Element

KINDS = ("symbol_to_name", "name_to_symbol", "atomic_number")


@dataclass(frozen=True)
class Question:
    kind: str
    element: Element
    prompt: str

    def check(self, answer: str) -> bool:
        return check_answer(self, answer)

    @property
    def expected(self) -> str:
        if self.kind == "symbol_to_name":
            return f"{self.element.name_en} / {self.element.name_id}"
        if self.kind == "name_to_symbol":
            return self.element.symbol
        return str(self.element.z)


def _make_question(kind: str, element: Element) -> Question:
    if kind == "symbol_to_name":
        prompt = f"What is the name of the element with symbol {element.symbol}?"
    elif kind == "name_to_symbol":
        prompt = f"What is the symbol for {element.name_en} ({element.name_id})?"
    else:
        prompt = f"What is the atomic number of {element.symbol} ({element.name_en})?"
    return Question(kind=kind, element=element, prompt=prompt)


def generate_quiz(seed: int = 42, count: int = 10) -> list[Question]:
    """Deterministic quiz for ``seed``; elements are not repeated."""
    if count < 1:
        raise ValueError("count must be >= 1")
    if count > len(ELEMENTS):
        raise ValueError(f"count must be <= {len(ELEMENTS)}")
    rng = random.Random(seed)
    elements = rng.sample(list(ELEMENTS), count)
    return [_make_question(rng.choice(KINDS), element) for element in elements]


def check_answer(question: Question, answer: str) -> bool:
    """Case-insensitive answer checking; EN and ID names both accepted."""
    given = str(answer).strip().lower()
    if not given:
        return False
    element = question.element
    if question.kind == "symbol_to_name":
        return given in (element.name_en.lower(), element.name_id.lower())
    if question.kind == "name_to_symbol":
        return given == element.symbol.lower()
    return given == str(element.z)


def score_quiz(questions: list[Question], answers: list[str]) -> dict:
    """Score answers against questions; missing answers count as wrong."""
    results = []
    correct = 0
    for i, question in enumerate(questions):
        given = answers[i] if i < len(answers) else ""
        ok = check_answer(question, given)
        correct += int(ok)
        results.append({
            "prompt": question.prompt,
            "given": given,
            "expected": question.expected,
            "correct": ok,
        })
    total = len(questions)
    return {
        "correct": correct,
        "total": total,
        "percent": round(100.0 * correct / total, 1) if total else 0.0,
        "results": results,
    }

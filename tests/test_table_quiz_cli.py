import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from periodic_forge.cli import main
from periodic_forge.quiz import check_answer, generate_quiz, score_quiz
from periodic_forge.table import compare, render_table


class TestTable(unittest.TestCase):
    def test_table_contains_key_symbols(self):
        table = render_table()
        for symbol in ("H", "He", "Fe", "Au", "Og", "U"):
            self.assertIn(symbol, table)

    def test_table_has_f_block_rows(self):
        lines = render_table().splitlines()
        self.assertTrue(any(line.startswith("La*") and "Lu" in line for line in lines))
        self.assertTrue(any(line.startswith("Ac*") and "Lr" in line for line in lines))

    def test_table_main_body_seven_periods(self):
        lines = render_table().splitlines()
        period_lines = [ln for ln in lines if ln[:1].isdigit()]
        self.assertEqual(len(period_lines), 7)
        self.assertIn("Fe", period_lines[3])  # period 4

    def test_compare_iron_gold(self):
        result = compare("Fe", "Au")
        self.assertEqual(result["a"]["symbol"], "Fe")
        self.assertEqual(result["b"]["name_id"], "Emas")
        self.assertTrue(any("Au is heavier" in note for note in result["notes"]))

    def test_compare_same_group(self):
        result = compare("Na", "K")
        self.assertTrue(any("same group (1)" in note for note in result["notes"]))


class TestQuiz(unittest.TestCase):
    def test_seeded_determinism(self):
        first = [(q.kind, q.element.symbol) for q in generate_quiz(seed=7, count=10)]
        second = [(q.kind, q.element.symbol) for q in generate_quiz(seed=7, count=10)]
        self.assertEqual(first, second)

    def test_different_seed_usually_differs(self):
        a = [(q.kind, q.element.symbol) for q in generate_quiz(seed=1, count=10)]
        b = [(q.kind, q.element.symbol) for q in generate_quiz(seed=2, count=10)]
        self.assertNotEqual(a, b)

    def test_no_repeated_elements(self):
        symbols = [q.element.symbol for q in generate_quiz(seed=3, count=20)]
        self.assertEqual(len(symbols), len(set(symbols)))

    def test_check_answer_accepts_indonesian_name(self):
        questions = generate_quiz(seed=42, count=118)
        name_questions = [q for q in questions if q.kind == "symbol_to_name"]
        self.assertTrue(name_questions)
        for q in name_questions:
            self.assertTrue(check_answer(q, q.element.name_id.lower()))
            self.assertTrue(check_answer(q, q.element.name_en.upper()))
            self.assertFalse(check_answer(q, "definitely wrong"))

    def test_scoring(self):
        questions = generate_quiz(seed=42, count=5)
        perfect = [q.expected.split(" / ")[0] for q in questions]
        result = score_quiz(questions, perfect)
        self.assertEqual(result["correct"], 5)
        self.assertEqual(result["percent"], 100.0)
        result = score_quiz(questions, ["wrong"] * 5)
        self.assertEqual(result["correct"], 0)

    def test_missing_answers_count_wrong(self):
        questions = generate_quiz(seed=42, count=4)
        self.assertEqual(score_quiz(questions, [])["correct"], 0)

    def test_invalid_count(self):
        with self.assertRaises(ValueError):
            generate_quiz(seed=1, count=0)
        with self.assertRaises(ValueError):
            generate_quiz(seed=1, count=119)


def run_cli(argv, stdin=""):
    out, err = io.StringIO(), io.StringIO()
    with patch("sys.stdin", io.StringIO(stdin)), redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class TestCli(unittest.TestCase):
    def test_cli_element(self):
        code, out, _ = run_cli(["element", "Fe"])
        self.assertEqual(code, 0)
        self.assertIn("Besi", out)
        self.assertIn("[Ar] 3d6 4s2", out)

    def test_cli_element_json(self):
        code, out, _ = run_cli(["element", "emas", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["symbol"], "Au")
        self.assertEqual(data["z"], 79)

    def test_cli_molar(self):
        code, out, _ = run_cli(["molar", "H2O"])
        self.assertEqual(code, 0)
        self.assertIn("18.015 g/mol", out)

    def test_cli_molar_bad_formula_exit_code(self):
        code, _, err = run_cli(["molar", "Xx2"])
        self.assertEqual(code, 1)
        self.assertIn("unknown element symbol", err)

    def test_cli_search_category(self):
        code, out, _ = run_cli(["search", "--category", "noble gas"])
        self.assertEqual(code, 0)
        self.assertIn("6 element(s)", out)

    def test_cli_table_and_stats(self):
        code, out, _ = run_cli(["table"])
        self.assertEqual(code, 0)
        self.assertIn("Fe", out)
        code, out, _ = run_cli(["stats", "--json"])
        self.assertEqual(json.loads(out)["elements"], 118)

    def test_cli_config_exception(self):
        code, out, _ = run_cli(["config", "Cr"])
        self.assertEqual(code, 0)
        self.assertIn("[Ar] 3d5 4s1", out)
        self.assertIn("exception", out)

    def test_cli_compare_json(self):
        code, out, _ = run_cli(["compare", "Fe", "Cu", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["b"]["symbol"], "Cu")

    def test_cli_quiz_seeded_via_stdin(self):
        questions = generate_quiz(seed=42, count=3)
        answers = "\n".join(q.expected.split(" / ")[0] for q in questions) + "\n"
        code, out, _ = run_cli(["quiz", "--seed", "42", "--count", "3"], stdin=answers)
        self.assertEqual(code, 0)
        self.assertIn("Score: 3/3 (100.0%)", out)


if __name__ == "__main__":
    unittest.main()

import unittest

from periodic_forge.electron import (
    electron_configuration,
    is_exception,
    orbital_occupancy,
    oxidation_states,
    valence_electrons,
)
from periodic_forge.formula import FormulaError, analyse, composition, molar_mass, parse_formula


class TestConfigurations(unittest.TestCase):
    def test_hydrogen(self):
        self.assertEqual(electron_configuration("H"), "1s1")

    def test_helium_and_neon(self):
        self.assertEqual(electron_configuration("He"), "1s2")
        self.assertEqual(electron_configuration("Ne"), "[He] 2s2 2p6")

    def test_iron(self):
        self.assertEqual(electron_configuration("Fe"), "[Ar] 3d6 4s2")

    def test_chromium_exception(self):
        self.assertEqual(electron_configuration("Cr"), "[Ar] 3d5 4s1")
        self.assertTrue(is_exception("Cr"))

    def test_copper_exception(self):
        self.assertEqual(electron_configuration("Cu"), "[Ar] 3d10 4s1")

    def test_palladium_exception(self):
        self.assertEqual(electron_configuration("Pd"), "[Kr] 4d10")

    def test_gold_exception(self):
        self.assertEqual(electron_configuration("Au"), "[Xe] 4f14 5d10 6s1")

    def test_lanthanum_exception(self):
        self.assertEqual(electron_configuration("La"), "[Xe] 5d1 6s2")

    def test_uranium_exception(self):
        self.assertEqual(electron_configuration("U"), "[Rn] 5f3 6d1 7s2")

    def test_full_configuration(self):
        self.assertEqual(
            electron_configuration("Fe", shorthand=False),
            "1s2 2s2 2p6 3s2 3p6 3d6 4s2",
        )

    def test_electron_count_matches_z_for_all(self):
        for z in range(1, 119):
            self.assertEqual(sum(orbital_occupancy(z).values()), z, f"Z={z}")

    def test_valence_estimates(self):
        self.assertEqual(valence_electrons("H"), 1)
        self.assertEqual(valence_electrons("C"), 4)
        self.assertEqual(valence_electrons("O"), 6)
        self.assertEqual(valence_electrons("Na"), 1)
        self.assertEqual(valence_electrons("Cl"), 7)
        self.assertEqual(valence_electrons("Fe"), 8)
        self.assertEqual(valence_electrons("Zn"), 12)
        self.assertEqual(valence_electrons("La"), 3)

    def test_oxidation_states(self):
        self.assertEqual(oxidation_states("Fe"), (2, 3))
        self.assertEqual(oxidation_states("Cu"), (1, 2))
        self.assertEqual(oxidation_states("Zn"), (2,))
        self.assertEqual(oxidation_states("Ag"), (1,))
        self.assertEqual(oxidation_states("Na"), (1,))
        self.assertEqual(oxidation_states("Og"), ())  # not listed, not invented


class TestFormulaParser(unittest.TestCase):
    def test_simple_formula(self):
        self.assertEqual(parse_formula("H2O"), {"H": 2, "O": 1})

    def test_parentheses(self):
        self.assertEqual(parse_formula("Ca(OH)2"), {"H": 2, "O": 2, "Ca": 1})

    def test_nested_parentheses(self):
        self.assertEqual(
            parse_formula("Al2(SO4)3"), {"O": 12, "Al": 2, "S": 3}
        )
        self.assertEqual(
            parse_formula("K4(ON(SO3)2)2"),
            {"N": 2, "O": 14, "S": 4, "K": 4},
        )

    def test_repeated_elements_merge(self):
        self.assertEqual(parse_formula("CH3COOH"), {"H": 4, "C": 2, "O": 2})

    def test_unknown_symbol_error(self):
        with self.assertRaises(FormulaError):
            parse_formula("Xx2O")

    def test_unbalanced_parentheses_error(self):
        with self.assertRaises(FormulaError):
            parse_formula("Ca(OH2")
        with self.assertRaises(FormulaError):
            parse_formula("CaOH)2")

    def test_bad_syntax_errors(self):
        for bad in ("", "2H2O", "h2o", "H0", "H2 O", "()", "CuSO4.5H2O"):
            with self.assertRaises(FormulaError, msg=bad):
                parse_formula(bad)


class TestMolarMass(unittest.TestCase):
    def test_water(self):
        self.assertAlmostEqual(molar_mass("H2O"), 18.015, places=3)

    def test_calcium_hydroxide(self):
        # 40.078 + 2*(15.999 + 1.008) = 74.092
        self.assertAlmostEqual(molar_mass("Ca(OH)2"), 74.092, places=3)

    def test_glucose(self):
        # 6*12.011 + 12*1.008 + 6*15.999 = 180.156
        self.assertAlmostEqual(molar_mass("C6H12O6"), 180.156, places=3)

    def test_aluminium_sulfate(self):
        # 2*26.982 + 3*32.06 + 12*15.999 = 342.132
        self.assertAlmostEqual(molar_mass("Al2(SO4)3"), 342.132, places=3)

    def test_composition_fractions_sum_to_one(self):
        rows = composition("C6H12O6")
        self.assertAlmostEqual(sum(r["mass_fraction"] for r in rows), 1.0, places=9)
        carbon = next(r for r in rows if r["symbol"] == "C")
        self.assertEqual(carbon["count"], 6)
        self.assertAlmostEqual(carbon["mass"], 72.066, places=3)

    def test_analyse_dict(self):
        result = analyse("H2O")
        self.assertEqual(result["total_atoms"], 3)
        self.assertAlmostEqual(result["molar_mass_g_per_mol"], 18.015, places=3)


if __name__ == "__main__":
    unittest.main()

import unittest

from periodic_forge.elements import ELEMENTS, get_element, search_elements


class TestDatasetIntegrity(unittest.TestCase):
    def test_118_elements(self):
        self.assertEqual(len(ELEMENTS), 118)

    def test_z_1_to_118_in_order(self):
        self.assertEqual([e.z for e in ELEMENTS], list(range(1, 119)))

    def test_unique_symbols(self):
        self.assertEqual(len({e.symbol for e in ELEMENTS}), 118)

    def test_unique_names(self):
        self.assertEqual(len({e.name_en for e in ELEMENTS}), 118)
        self.assertEqual(len({e.name_id for e in ELEMENTS}), 118)

    def test_periods_and_groups_in_range(self):
        for e in ELEMENTS:
            self.assertIn(e.period, range(1, 8))
            if e.group is not None:
                self.assertIn(e.group, range(1, 19))
            self.assertIn(e.block, "spdf")

    def test_f_block_has_no_group(self):
        for e in ELEMENTS:
            if e.block == "f":
                self.assertIsNone(e.group)
        self.assertEqual(sum(1 for e in ELEMENTS if e.block == "f"), 30)

    def test_positive_weights(self):
        self.assertTrue(all(e.atomic_weight > 0 for e in ELEMENTS))


class TestKnownValues(unittest.TestCase):
    def test_iron(self):
        fe = get_element("Fe")
        self.assertEqual(fe.z, 26)
        self.assertAlmostEqual(fe.atomic_weight, 55.845, places=3)
        self.assertEqual(fe.name_id, "Besi")
        self.assertEqual(fe.category, "transition metal")

    def test_gold_indonesian_name(self):
        au = get_element("Au")
        self.assertEqual(au.name_en, "Gold")
        self.assertEqual(au.name_id, "Emas")
        self.assertEqual(au.z, 79)

    def test_indonesian_names(self):
        expected = {"Ag": "Perak", "Cu": "Tembaga", "Pb": "Timbal", "Sn": "Timah",
                    "Hg": "Raksa", "Na": "Natrium", "K": "Kalium", "S": "Belerang",
                    "Zn": "Seng", "W": "Wolfram"}
        for symbol, name_id in expected.items():
            self.assertEqual(get_element(symbol).name_id, name_id, symbol)

    def test_liquid_elements(self):
        liquids = {e.symbol for e in ELEMENTS if e.phase == "liquid"}
        self.assertEqual(liquids, {"Br", "Hg"})

    def test_noble_gases(self):
        noble = [e.symbol for e in ELEMENTS if e.category == "noble gas"]
        self.assertEqual(noble, ["He", "Ne", "Ar", "Kr", "Xe", "Rn"])
        for symbol in noble:
            self.assertEqual(get_element(symbol).group, 18)
            self.assertEqual(get_element(symbol).phase, "gas")

    def test_hydrogen_and_helium_placement(self):
        self.assertEqual((get_element("H").group, get_element("H").period), (1, 1))
        he = get_element("He")
        self.assertEqual((he.group, he.block), (18, "s"))

    def test_alkali_metals(self):
        alkali = [e.symbol for e in ELEMENTS if e.category == "alkali metal"]
        self.assertEqual(alkali, ["Li", "Na", "K", "Rb", "Cs", "Fr"])

    def test_synthetic_flagged(self):
        self.assertTrue(get_element("Og").synthetic)
        self.assertTrue(get_element("Tc").synthetic)
        self.assertFalse(get_element("Fe").synthetic)
        self.assertIsNone(get_element("Og").electronegativity)

    def test_fluorine_most_electronegative(self):
        known = [e for e in ELEMENTS if e.electronegativity is not None]
        self.assertEqual(max(known, key=lambda e: e.electronegativity).symbol, "F")


class TestLookupAndSearch(unittest.TestCase):
    def test_lookup_by_z_symbol_name(self):
        self.assertEqual(get_element(26).symbol, "Fe")
        self.assertEqual(get_element("26").symbol, "Fe")
        self.assertEqual(get_element("fe").symbol, "Fe")
        self.assertEqual(get_element("Iron").symbol, "Fe")
        self.assertEqual(get_element("besi").symbol, "Fe")

    def test_lookup_unknown_raises(self):
        with self.assertRaises(KeyError):
            get_element("Xx")
        with self.assertRaises(KeyError):
            get_element(119)

    def test_search_indonesian_name(self):
        self.assertEqual([e.symbol for e in search_elements("emas")], ["Au"])
        self.assertEqual([e.symbol for e in search_elements("BESI")], ["Fe"])

    def test_search_by_group(self):
        group1 = [e.symbol for e in search_elements(group=1)]
        self.assertEqual(group1, ["H", "Li", "Na", "K", "Rb", "Cs", "Fr"])

    def test_search_by_period(self):
        self.assertEqual(len(search_elements(period=1)), 2)
        self.assertEqual(len(search_elements(period=4)), 18)

    def test_search_by_block_and_category(self):
        self.assertEqual(len(search_elements(block="f")), 30)
        halogens = [e.symbol for e in search_elements(category="halogen")]
        self.assertEqual(halogens, ["F", "Cl", "Br", "I", "At"])

    def test_search_combined_filters(self):
        result = search_elements(period=2, phase="gas")
        self.assertEqual({e.symbol for e in result}, {"N", "O", "F", "Ne"})

    def test_search_no_match(self):
        self.assertEqual(search_elements("zzzz"), [])


if __name__ == "__main__":
    unittest.main()

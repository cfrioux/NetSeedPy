import os
import unittest

from netseedpy.seeds import seeds_from_sbml

DATA = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
ECOLI = os.path.join(DATA, "e_coli_core.xml")


class TestEColiCore(unittest.TestCase):
    def test_ecoli_core_seeds_basic(self):
        seeds = seeds_from_sbml(ECOLI)
        # Non-empty
        self.assertGreater(len(seeds), 0)
        # All weights in (0,1]
        for _sid, _name, w, _g in seeds:
            self.assertGreater(w, 0.0)
            self.assertLessEqual(w, 1.0)
        # Group ids are positive integers
        groups = [g for _sid, _name, _w, g in seeds]
        self.assertTrue(all(isinstance(g, int) and g >= 1 for g in groups))
        # Groups are contiguous starting at 1
        uniq = sorted(set(groups))
        self.assertEqual(uniq, list(range(1, len(uniq) + 1)))

    def test_ecoli_core_includes_common_externals(self):
        seeds = seeds_from_sbml(ECOLI)
        ids = {sid for sid, _name, _w, _g in seeds}
        # Typical extracellular sources in core model
        expected_any = {
            "M_glc__D_e",  # D-glucose external
            "M_o2_e",      # oxygen
            "M_nh4_e",     # ammonium
            "M_pi_e",      # phosphate
            "M_so4_e",     # sulfate
            "M_h2o_e",     # water
        }
        # Require at least two expected typical externals to be detected as seeds
        self.assertGreaterEqual(len(ids & expected_any), 2)


if __name__ == "__main__":
    unittest.main()

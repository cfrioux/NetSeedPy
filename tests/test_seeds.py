import os
import unittest

from netseedpy.seeds import seeds_from_sbml

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


class TestSeeds(unittest.TestCase):
    def test_linear_chain(self):
        # A -> B -> C ; seeds = {A} weight 1
        path = os.path.join(FIXTURES, "model1.xml")
        seeds = seeds_from_sbml(path)
        # Convert to dict for assertions
        weights = {sid: w for sid, name, w, g in seeds}
        self.assertEqual(set(weights.keys()), {"A"})
        self.assertAlmostEqual(weights["A"], 1.0, places=6)

    def test_reversible_pair(self):
        # A -> B ; B <-> C ; seeds = {A} weight 1
        path = os.path.join(FIXTURES, "model2.xml")
        seeds = seeds_from_sbml(path)
        weights = {sid: w for sid, name, w, g in seeds}
        self.assertEqual(set(weights.keys()), {"A"})
        self.assertAlmostEqual(weights["A"], 1.0, places=6)

    def test_two_zero_indegree_sccs(self):
        # A <-> B (SCC size 2, indegree 0). D is unused in reactions and therefore ignored.
        # seeds = {A: 1/2, B: 1/2}
        path = os.path.join(FIXTURES, "model3.xml")
        seeds = seeds_from_sbml(path)
        weights = {sid: w for sid, name, w, g in seeds}
        groups = {sid: g for sid, name, w, g in seeds}
        self.assertEqual(set(weights.keys()), {"A", "B"})
        self.assertAlmostEqual(weights["A"], 0.5, places=6)
        self.assertAlmostEqual(weights["B"], 0.5, places=6)
        self.assertEqual(groups["A"], groups["B"])


if __name__ == "__main__":
    unittest.main()

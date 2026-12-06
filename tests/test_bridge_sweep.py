import unittest
from src.bridge_sweep import base_graph, sweep, summarize
import networkx as nx

class BridgeSweepTests(unittest.TestCase):
    def test_base(self):
        graph = base_graph(8, 2)
        self.assertEqual(len(graph), 16)
        self.assertEqual(nx.number_connected_components(graph), 2)

    def test_repeatability_and_counts(self):
        rows = sweep(n=8, max_bridges=3, trials=4)
        self.assertEqual(rows, sweep(n=8, max_bridges=3, trials=4))
        self.assertEqual(len(rows), 20)
        summary = summarize(rows)
        self.assertEqual(len(summary), 8)
        self.assertAlmostEqual(summary[0]['max_bc'], summary[4]['max_bc'])
        for row in rows:
            self.assertTrue(0 <= row['max_bc'] <= 1)
            self.assertTrue(-1e-12 <= row['bc_gini'] <= 1)

if __name__ == '__main__':
    unittest.main()

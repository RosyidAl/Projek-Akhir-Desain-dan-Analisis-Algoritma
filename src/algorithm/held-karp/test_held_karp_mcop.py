import itertools
import os
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from held_karp_mcop import Problem, Label, add_label, load_problem, solve


def exhaustive(p):
    best = None
    for k in range(1, len(p.ids)):
        for sequence in itertools.permutations(range(1, len(p.ids)), k):
            route = (0,) + sequence + (0,)
            cost = sum(p.costs[i][j] for i, j in zip(route, route[1:]))
            time = sum(p.times[i][j] for i, j in zip(route, route[1:])) + sum(p.visits[i] for i in sequence)
            if cost <= p.budget and time <= p.time_limit:
                key = (-sum(p.scores[i] for i in sequence), cost, time)
                if best is None or key < best:
                    best = key
    return best


class SolverTests(unittest.TestCase):
    def assert_matches(self, p):
        expected = exhaustive(p)
        actual = solve(p)
        if expected is None:
            self.assertEqual(actual['status'], 'infeasible')
        else:
            self.assertEqual((-actual['total_score'], actual['total_cost_idr'], actual['total_duration_min']), expected)
            route = actual['route_ids']
            self.assertEqual(route[0], 0)
            self.assertEqual(route[-1], 0)
            self.assertEqual(len(set(route[1:-1])), len(route) - 2)

    def test_pareto_tradeoffs(self):
        frontier = []
        for cost, time in [(40, 180), (45, 160), (50, 190), (40, 185), (45, 160)]:
            add_label(frontier, Label(cost, time, ()))
        self.assertEqual([(x.cost, x.time) for x in frontier], [(40, 180), (45, 160)])
        add_label(frontier, Label(40, 150, ()))
        self.assertEqual([(x.cost, x.time) for x in frontier], [(40, 150)])

    def test_random_directed_nonmetric_instances_against_enumeration(self):
        rng = random.Random(20261129)
        for trial in range(90):
            n = 1 + trial % 6
            size = n + 1
            costs = [[0 if i == j else rng.randrange(0, 35) for j in range(size)] for i in range(size)]
            times = [[0 if i == j else rng.randrange(0, 30) for j in range(size)] for i in range(size)]
            p = Problem(list(range(size)), [str(i) for i in range(size)],
                        [0] + [rng.randrange(0, 15) for _ in range(n)],
                        [0] + [rng.randrange(0, 15) for _ in range(n)], [0] * size,
                        costs, times, 1, 1, rng.randrange(0, 130), rng.randrange(0, 130))
            with self.subTest(trial=trial):
                self.assert_matches(p)

    def test_return_included_and_exact_boundary(self):
        p = Problem([0, 7], ['depot', 'free POI'], [0, 90], [0, 60], [0, 0],
                    [[0, 11000], [12000, 0]], [[0, 3], [5, 0]], 1, 1, 23000, 68)
        self.assert_matches(p)
        self.assertEqual(solve(p)['total_cost_idr'], 23000)
        p.budget -= 1
        self.assert_matches(p)
        self.assertEqual(solve(p)['status'], 'infeasible')

    def test_supplied_csv_subset(self):
        folder = Path(os.environ.get('TTDP_DATA_DIR', str(Path(__file__).resolve().parents[3] / 'data')))
        p = load_problem(folder, 100000, '360', [1, 2, 3, 4, 5, 6])
        result = solve(p)
        expected = exhaustive(p)
        self.assertIsNotNone(expected)
        self.assertEqual(round(result['total_score'] * p.score_scale), -expected[0])
        self.assertEqual(result['total_cost_idr'], expected[1])
        self.assertEqual(round(result['total_duration_min'] * p.time_scale), expected[2])
        self.assertEqual(sum(x['visit_cost_idr'] for x in result['legs']), result['total_cost_idr'])


if __name__ == '__main__':
    unittest.main(verbosity=2)


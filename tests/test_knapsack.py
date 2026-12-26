import csv
import itertools
import json
import random
import unittest
from pathlib import Path

from src.knapsack import (
    calculate_value, calculate_weight, dp_knapsack, generate_initial_solution,
    generate_neighbor, greedy_knapsack, simulated_annealing,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "recorded"


class KnapsackTests(unittest.TestCase):
    def setUp(self):
        with (DATA / "items.csv").open(newline="", encoding="utf-8") as file:
            self.items = [{key: int(value) for key, value in row.items()}
                          for row in csv.DictReader(file)]

    def test_base_optimum(self):
        for solver in (greedy_knapsack, dp_knapsack):
            selected, weight, value = solver(self.items, 100)
            self.assertEqual((weight, value), (100, 1182))
            self.assertEqual(sum(item["value"] for item in selected), value)

    def test_dp_matches_brute_force(self):
        items = self.items[:10]
        capacity = 40
        optimal = max(sum(i["value"] for i, b in zip(items, bits) if b)
                      for bits in itertools.product((0, 1), repeat=len(items))
                      if sum(i["weight"] for i, b in zip(items, bits) if b) <= capacity)
        self.assertEqual(dp_knapsack(items, capacity)[2], optimal)

    def test_greedy_counterexample(self):
        items = [{"id": i, "weight": w, "value": v}
                 for i, (w, v) in enumerate([(10, 60), (20, 100), (30, 120)])]
        self.assertEqual(greedy_knapsack(items, 50)[2], 160)
        self.assertEqual(dp_knapsack(items, 50)[2], 220)

    def test_neighbors_remain_feasible(self):
        rng = random.Random(42)
        solution = generate_initial_solution(self.items, 100, rng)
        for _ in range(500):
            solution = generate_neighbor(solution, self.items, 100, rng)
            self.assertLessEqual(calculate_weight(solution, self.items), 100)

    def test_sa_short_run_repeatable_and_feasible(self):
        kwargs = dict(initial_temperature=10, cooling_rate=.8,
                      min_temperature=1, iterations_per_temperature=25, seed=42)
        result = simulated_annealing(self.items, 100, **kwargs)
        self.assertEqual(result, simulated_annealing(self.items, 100, **kwargs))
        best, weight, value, convergence = result
        self.assertEqual(weight, calculate_weight(best, self.items))
        self.assertEqual(value, calculate_value(best, self.items))
        self.assertLessEqual(weight, 100)
        self.assertLessEqual(value, 1182)
        self.assertEqual(convergence, sorted(convergence))

    def test_recorded_animation_replay(self):
        data = json.loads((DATA / "sa_animation_data.json").read_text())
        self.assertEqual(data["items"], self.items)
        events = data["history"]
        self.assertEqual(len(events), 110851)
        state = events[0]["initial_solution"].copy()
        best = calculate_value(state, self.items)
        levels = 0
        for event in events[1:-1]:
            if event["type"] == "move":
                for change in event["changes"]:
                    state[change["index"]] = change["selected"]
                value = calculate_value(state, self.items)
                weight = calculate_weight(state, self.items)
                self.assertEqual((weight, value), (event["current_weight"], event["current_value"]))
                self.assertLessEqual(weight, data["capacity"])
                best = max(best, value)
                self.assertEqual(best, event["best_value"])
            elif event["type"] == "temperature_end":
                levels += 1
                self.assertEqual(best, event["best_value"])
        finish = events[-1]
        self.assertEqual(levels, 1379)
        self.assertEqual(finish["step"], 689500)
        self.assertEqual(finish["total_accepted"] + finish["total_rejected"], finish["step"])
        self.assertEqual(best, data["final_value"])
        self.assertEqual(calculate_value(finish["best_solution"], self.items), 1182)
        self.assertEqual(calculate_weight(finish["best_solution"], self.items), 100)


if __name__ == "__main__":
    unittest.main()

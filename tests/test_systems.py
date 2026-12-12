"""Checks for the eight ITCS440 systems. Run from the project folder."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.bayesian_disease import (  # noqa: E402
    baseline_risk,
    enumerate_query,
    p_disease_yes,
    p_high_bp_yes,
    probability_of_disease,
    variable_elimination,
    P_AGE,
)
from src.expert_system import ExpertSystem, load_knowledge, scripted_ask  # noqa: E402
from src.faq_chatbot import load_rules, reply  # noqa: E402
from src.ml_comparison import evaluate  # noqa: E402
from src.pathfinding import astar, bfs, dfs, path_is_valid, sample_grid, solvable_random_grid  # noqa: E402
from src.pathfinding import Grid  # noqa: E402
from src.recommender import MOVIES, RULES, recommend  # noqa: E402
from src.scheduler import COURSE_BY_CODE, assignment_is_valid, solve  # noqa: E402
from src.tictactoe import best_move, play_game, tournament  # noqa: E402


class BayesianTests(unittest.TestCase):
    def test_full_evidence_matches_the_conditional_table(self):
        evidence = {"age": "young", "smoking": "no", "exercise": "yes", "high_bp": "no"}
        expected = p_disease_yes("young", "no", "yes", "no")
        self.assertAlmostEqual(probability_of_disease(evidence), expected)

    def test_enumeration_matches_variable_elimination(self):
        cases = [
            {},
            {"smoking": "yes", "exercise": "no"},
            {"age": "senior", "high_bp": "yes"},
            {"exercise": "yes"},
        ]
        for evidence in cases:
            self.assertAlmostEqual(enumerate_query(evidence), variable_elimination(evidence), places=9)

    def test_partial_evidence_matches_hand_marginalization(self):
        total = 0.0
        for age, prior in P_AGE.items():
            p_bp = p_high_bp_yes(age, "yes", "no")
            yes_bp = p_disease_yes(age, "yes", "no", "yes")
            no_bp = p_disease_yes(age, "yes", "no", "no")
            total += prior * (p_bp * yes_bp + (1.0 - p_bp) * no_bp)
        self.assertAlmostEqual(probability_of_disease({"smoking": "yes", "exercise": "no"}), total)

    def test_risk_increases_as_more_risk_factors_are_added(self):
        healthy = probability_of_disease(
            {"age": "young", "smoking": "no", "exercise": "yes", "high_bp": "no"}
        )
        smoking_only = probability_of_disease({"smoking": "yes", "exercise": "no"})
        worst = probability_of_disease(
            {"age": "senior", "smoking": "yes", "exercise": "no", "high_bp": "yes"}
        )
        self.assertLess(healthy, baseline_risk())
        self.assertLess(baseline_risk(), smoking_only)
        self.assertLess(smoking_only, worst)
        self.assertTrue(0.0 < healthy < worst < 1.0)


class ChatbotTests(unittest.TestCase):
    def test_rule_base_is_large_enough(self):
        self.assertGreaterEqual(len(load_rules()["rules"]), 25)

    def test_registration_variations(self):
        self.assertEqual(reply("When can I register for courses?")["response"], "Registration opens on 5th January.")
        self.assertEqual(reply("When is registration?")["response"], "Registration opens on 5th January.")
        how = reply("How can I register?")["response"]
        self.assertIn("Registration opens on 5th January.", how)
        self.assertNotEqual(reply("How can I register?")["rule_id"], "registration_when")

    def test_credit_hours_and_fallback(self):
        self.assertEqual(reply("How many credit hours is a course?")["response"], "Each course is 3 credit hours.")
        self.assertEqual(reply("What is the weather on Mars?")["rule_id"], "fallback")


class PathfindingTests(unittest.TestCase):
    def test_optimal_algorithms_agree_and_dfs_is_not_shorter(self):
        grid = sample_grid()
        breadth = bfs(grid)
        depth = dfs(grid)
        guided = astar(grid)
        for result in (breadth, depth, guided):
            self.assertTrue(result.found)
            self.assertTrue(path_is_valid(grid, result.path))
        self.assertEqual(breadth.steps, guided.steps)
        self.assertGreaterEqual(depth.steps, breadth.steps)
        self.assertLessEqual(guided.nodes_explored, breadth.nodes_explored)

    def test_astar_expands_fewer_nodes_than_bfs_on_a_larger_grid(self):
        grid = solvable_random_grid()
        breadth = bfs(grid)
        depth = dfs(grid)
        guided = astar(grid)
        self.assertTrue(path_is_valid(grid, guided.path))
        self.assertEqual(breadth.steps, guided.steps)
        self.assertGreaterEqual(depth.steps, breadth.steps)
        self.assertLess(guided.nodes_explored, breadth.nodes_explored)

    def test_blocked_grid_has_no_path(self):
        grid = Grid([[0, 1], [1, 0]], (0, 0), (1, 1))
        self.assertFalse(bfs(grid).found)
        self.assertFalse(dfs(grid).found)
        self.assertFalse(astar(grid).found)


class ExpertTests(unittest.TestCase):
    def test_rule_base_size(self):
        self.assertGreaterEqual(len(load_knowledge()["rules"]), 18)

    def test_forward_chaining_cases(self):
        expected = {
            "will_not_start-dim": "battery is weak",
            "corroded": "corroded terminals",
            "fuel": "out of fuel",
            "spark": "Ignition system",
            "brakes": "Do not drive",
        }
        cases = {
            "will_not_start-dim": {
                "complaint": "will_not_start",
                "key_turns": "yes",
                "fuel_smell": "no",
                "engine_cranks": "no",
                "headlights": "dim",
            },
            "corroded": {
                "complaint": "will_not_start",
                "key_turns": "yes",
                "fuel_smell": "no",
                "engine_cranks": "no",
                "headlights": "off",
                "terminals_corroded": "yes",
            },
            "fuel": {
                "complaint": "will_not_start",
                "key_turns": "yes",
                "fuel_smell": "no",
                "engine_cranks": "yes",
                "fuel_gauge": "empty",
            },
            "spark": {
                "complaint": "will_not_start",
                "key_turns": "yes",
                "fuel_smell": "no",
                "engine_cranks": "yes",
                "fuel_gauge": "not_empty",
                "spark_present": "no",
            },
            "brakes": {"complaint": "brakes", "brake_noise": "yes", "brake_pedal": "soft"},
        }
        for name, answers in cases.items():
            system = ExpertSystem()
            system.diagnose(scripted_ask(answers))
            self.assertIn(expected[name].lower(), system.facts["diagnosis"].lower())
        corroded = ExpertSystem()
        corroded.diagnose(scripted_ask(cases["corroded"]))
        self.assertNotIn("spark_present", corroded.asked)
        self.assertIn("R3", [rule["id"] for rule in corroded.fired])
        self.assertIn("R4", [rule["id"] for rule in corroded.fired])


class TicTacToeTests(unittest.TestCase):
    def test_takes_a_win_and_blocks_a_loss(self):
        win_board = ["X", "X", "", "O", "O", "", "", "", ""]
        move, _, _ = best_move(win_board, "X")
        self.assertEqual(move, 2)
        block_board = ["X", "X", "", "", "", "", "", "", ""]
        move, _, _ = best_move(block_board, "O")
        self.assertEqual(move, 2)

    def test_alpha_beta_matches_minimax_and_visits_fewer_nodes(self):
        board = ["X", "O", "X", "", "", "", "O", "", ""]
        plain_move, plain_value, plain_nodes = best_move(board, "X", prune=False)
        pruned_move, pruned_value, pruned_nodes = best_move(board[:], "X", prune=True)
        self.assertEqual(plain_move, pruned_move)
        self.assertEqual(plain_value, pruned_value)
        self.assertLess(pruned_nodes, plain_nodes)

    def test_perfect_play_draws_and_never_loses_to_random(self):
        _, value, _ = best_move([""] * 9, "X", prune=True)
        self.assertEqual(value, 0)
        results = tournament(8)
        self.assertEqual(results["X"]["loss"], 0)
        self.assertEqual(results["O"]["loss"], 0)
        result, _ = play_game(ai_player="O", opponent="weak", seed=1)
        self.assertNotEqual(result, "X")


class SchedulerTests(unittest.TestCase):
    def test_backtracking_finds_a_valid_timetable(self):
        assignment = solve()
        self.assertIsNotNone(assignment)
        self.assertTrue(assignment_is_valid(assignment))
        for code, slot in assignment.items():
            course = COURSE_BY_CODE[code]
            if course.instructor == "Dr. Ali":
                self.assertNotEqual(slot.day, "Monday")
            if course.instructor == "Dr. Omar":
                self.assertIn(slot.time, {"08:00", "10:00"})
            if course.instructor == "Dr. Sara":
                self.assertNotEqual(slot.day, "Thursday")
            if course.instructor == "Dr. Noor":
                self.assertNotEqual(slot.day, "Wednesday")
            if course.kind == "lab":
                self.assertEqual(slot.room, "LAB-1")


class RecommenderTests(unittest.TestCase):
    def test_rule_count_and_flagship_recommendations(self):
        self.assertGreaterEqual(len(RULES), 15)
        self.assertGreaterEqual(len(MOVIES), 15)
        action = recommend({"genres": ("action",), "duration": "short", "mood": "any", "avoid": ()})
        self.assertEqual(action["ranked"][0]["title"], "John Wick (2014)")
        science = recommend(
            {"genres": ("sci-fi",), "duration": "long", "mood": "thoughtful", "avoid": ()}
        )
        self.assertEqual(science["ranked"][0]["title"], "Blade Runner 2049 (2017)")
        horror = recommend({"genres": ("horror",), "duration": "short", "mood": "any", "avoid": ()})
        self.assertEqual(horror["ranked"][0]["title"], "A Quiet Place (2018)")

    def test_avoid_removes_genre(self):
        result = recommend({"genres": ("horror",), "duration": "any", "mood": "any", "avoid": ("horror",)})
        self.assertTrue(all("horror" not in movie["genres"] for movie in result["ranked"]))


class MachineLearningTests(unittest.TestCase):
    def test_models_beat_a_weak_baseline(self):
        result = evaluate()
        self.assertEqual(result["dataset"]["missing"], 0)
        self.assertGreaterEqual(len(result["table"]), 6)
        for row in result["table"].itertuples(index=False):
            self.assertGreaterEqual(row.accuracy, 0.85)
            self.assertGreaterEqual(row.f1, 0.85)
            self.assertGreaterEqual(row.mse, 0.0)
        self.assertGreaterEqual(float(result["table"].iloc[0]["f1"]), 0.90)


if __name__ == "__main__":
    unittest.main()

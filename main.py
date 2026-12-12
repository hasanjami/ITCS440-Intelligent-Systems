"""
ITCS440 Intelligent Systems — course project menu.

Run one system, or run every non-interactive demo and save the results:

    python main.py
    python main.py --demo
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import (  # noqa: E402
    bayesian_disease,
    expert_system,
    faq_chatbot,
    ml_comparison,
    pathfinding,
    recommender,
    scheduler,
    tictactoe,
)
from src.textimg import save_text_image  # noqa: E402

OUTPUT = ROOT / "outputs"

MENU = """
University of Bahrain
College of Information Technology
ITCS440 Intelligent Systems — Semester 1, 2026/2027

1  Bayesian network for heart-disease risk
2  Rule-based university FAQ chatbot
3  Pathfinding agent (BFS, DFS, A*)
4  Expert system for car-fault diagnosis
5  Tic-Tac-Toe with minimax and alpha-beta
6  Constraint-satisfaction scheduler
7  Knowledge-based movie recommender
8  Machine-learning model comparison
9  Run every demo and save results
0  Exit
"""


def run_all_demos() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    jobs = [
        ("project1_bayesian.txt", "Project 1 — Bayesian network", bayesian_disease.run_demo, False),
        ("project2_chatbot.txt", "Project 2 — FAQ chatbot", faq_chatbot.run_demo, False),
        ("project3_pathfinding.txt", "Project 3 — Pathfinding", lambda: pathfinding.run_demo(OUTPUT), False),
        ("project4_expert.txt", "Project 4 — Expert system", expert_system.run_demo, False),
        ("project5_tictactoe.txt", "Project 5 — Tic-Tac-Toe", tictactoe.run_demo, False),
        ("project6_scheduler.txt", "Project 6 — Scheduler", scheduler.run_demo, False),
        ("project7_recommender.txt", "Project 7 — Recommender", recommender.run_demo, False),
        ("project8_ml.txt", "Project 8 — Machine learning", lambda: ml_comparison.run_demo(OUTPUT), True),
    ]
    for filename, title, producer, slow in jobs:
        print(f"Running {title}...")
        if slow:
            print("  Training the six models. This can take a minute.")
        text = producer()
        path = OUTPUT / filename
        path.write_text(text, encoding="utf-8")
        save_text_image(text, OUTPUT / (path.stem + ".png"), title)
        print(text)
        print(f"Saved {path}")
        print("-" * 60)
    print(f"All demo results are in {OUTPUT}")


def main() -> None:
    if "--demo" in sys.argv:
        run_all_demos()
        return

    actions = {
        "1": bayesian_disease.interactive,
        "2": faq_chatbot.interactive,
        "3": lambda: print(pathfinding.run_demo(OUTPUT)),
        "4": expert_system.interactive,
        "5": tictactoe.interactive,
        "6": scheduler.interactive,
        "7": recommender.interactive,
        "8": lambda: print(ml_comparison.run_demo(OUTPUT)),
        "9": run_all_demos,
    }
    while True:
        print(MENU)
        choice = input("Choose a project: ").strip()
        if choice == "0":
            print("Goodbye.")
            return
        action = actions.get(choice)
        if action is None:
            print("Choose a number from the menu.")
            continue
        print()
        action()
        print()


if __name__ == "__main__":
    main()

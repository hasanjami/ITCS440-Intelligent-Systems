# ITCS440 Intelligent Systems

University of Bahrain, College of Information Technology, Department of Computer Science.
Semester 1, 2026/2027. Submission date: 15 December 2026.

Student: Hasan Jawad Ali Abbas
ID: 202203753

## For the instructor

Double-click `OPEN_SYSTEM.bat`. The first run installs the Python libraries, then the menu opens in PowerShell. Type a number from 1 to 8. Type 0 to exit. Short instructions are in `OPEN_ME.txt`.

The written report is `report/ITCS440_Report.pdf`. Saved example runs are in `outputs`.

The course brief lists eight project options. This folder completes every option as a PowerShell program. There is no separate graphical design. Run `main.py` in PowerShell, type a number, and the system answers in the same window.

If the instructor wants only one project, submit that project's code together with its section of the report and the matching files in `outputs`.

## Run it

From this folder, in PowerShell:

```powershell
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe main.py --demo
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

`main.py` opens a menu. `--demo` runs every system without asking questions and saves transcripts and figures in `outputs`. The virtual environment and packages are already installed.

## What each project does

| Menu | System | AI method | Main files |
| --- | --- | --- | --- |
| 1 | Heart-disease risk | Bayesian network, exact inference | `src/bayesian_disease.py` |
| 2 | University FAQ bot | Rule matching | `src/faq_chatbot.py`, `src/faq_rules.json` |
| 3 | Maze pathfinding | BFS, DFS, A* | `src/pathfinding.py` |
| 4 | Car-fault diagnosis | Forward chaining | `src/expert_system.py`, `src/expert_rules.json` |
| 5 | Tic-Tac-Toe | Minimax and alpha-beta | `src/tictactoe.py` |
| 6 | Course timetable | Constraint satisfaction, backtracking | `src/scheduler.py` |
| 7 | Movie recommender | Weighted IF-THEN rules | `src/recommender.py` |
| 8 | Tumor classification | Six machine-learning models | `src/ml_comparison.py` |

## Sample data

The heart-disease probabilities are a teaching model, not a medical diagnosis. The FAQ answers use the registration date and credit-hour sentence from the project brief; they are not an official University of Bahrain calendar. The car expert system is not a substitute for a mechanic. The film rules are a small hand-built catalogue. The machine-learning figures describe one train/test split of the Breast Cancer Wisconsin data and must not be used to diagnose a person.

## Report and results

- `report/ITCS440_Report.pdf` is the written report. The numbers in it come from the saved runs.
- `report/ITCS440_Report.md` is the same text.
- `outputs` holds the transcripts, path figures, and model charts.

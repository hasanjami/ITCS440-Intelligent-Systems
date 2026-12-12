"""Build the course report as Markdown and PDF from one source."""

from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = Path(__file__).resolve().parent
OUTPUT = ROOT / "outputs"

BLOCKS = [
    ("title", "ITCS440 Intelligent Systems"),
    ("center", "Course project report"),
    ("center", "University of Bahrain"),
    ("center", "College of Information Technology"),
    ("center", "Department of Computer Science"),
    ("center", "Semester 1, 2026/2027"),
    ("center", "Submission date: 15 December 2026"),
    ("p", "Student: Hasan Jawad Ali Abbas"),
    ("p", "ID: 202203753"),
    ("p", "Submitted individually."),
    ("h1", "1. What this submission contains"),
    (
        "p",
        "The brief asks each group to choose one project, implement it in Python, test it on examples, and submit about four pages describing the work and the results. This folder completes all eight options. Each program is separate, has automated tests, and saves a demonstration in the outputs folder. If only one option is being handed in, use that section below with its source file and its saved output.",
    ),
    (
        "p",
        "The heart-disease probabilities, the university answers, the car diagnoses, and the film scores are sample data built for the assignment. They are not a medical diagnosis, not official university policy, and not a product catalogue. The registration sentence and the three-credit sentence are the examples given in the brief.",
    ),
    ("h1", "2. Project 1 - Bayesian network for heart-disease risk"),
    ("h2", "Design"),
    (
        "p",
        "The network has five discrete variables. Age (young, middle, senior), smoking (yes or no), and exercise (yes or no) are causes with no parents. All three affect high blood pressure, and all three affect heart disease. High blood pressure also affects heart disease. That is the usual cause-and-effect shape: habits and age raise blood pressure, and blood pressure plus those habits raise disease risk.",
    ),
    (
        "p",
        "The conditional tables are written as additions so each number can be explained. P(high blood pressure = yes) starts at 0.10, 0.25, or 0.45 by age, then adds 0.20 for smoking and 0.15 for no exercise. P(disease = yes) starts at 0.06, 0.14, or 0.28 by age, then adds 0.22 for smoking, 0.12 for no exercise, and 0.26 for high blood pressure. Every entry stays strictly between 0 and 1, so no probability is clipped.",
    ),
    ("h2", "Inference"),
    (
        "p",
        "Two exact methods are used, and the tests require them to agree. Enumeration sums the joint distribution over the 48 possible worlds and divides the worlds where disease is yes by the worlds that match the evidence. Variable elimination multiplies the same conditional tables and sums out the hidden variables. When every parent is observed, the answer is exactly the table entry, which is the check that the query is not inventing a number.",
    ),
    ("h2", "Results"),
    (
        "code",
        "No evidence                              P(disease=yes) = 0.3430\n"
        "Smoking=yes, exercise=no                 P(disease=yes) = 0.6209\n"
        "Young, no smoking, exercise, normal BP  P(disease=yes) = 0.0600\n"
        "Senior, smoking, no exercise, high BP   P(disease=yes) = 0.8800\n"
        "Middle age, high blood pressure known   P(disease=yes) = 0.5563\n"
        "No smoking, regular exercise            P(disease=yes) = 0.1899",
    ),
    (
        "p",
        "Given smoking and no exercise, with age and blood pressure unknown, the probability is 0.62. That is 0.2779 above the 0.3430 baseline. The brief prints 0.78 as an example of the output format. This network does not copy that figure. 0.6209 is the sum over age and blood pressure using the tables above. Smoking contributes its direct 0.22 and also makes high blood pressure more likely, and that hidden blood-pressure state is included rather than assumed.",
    ),
    (
        "p",
        "The ordering is the important check. The low-risk case (0.06) is below the baseline, the smoking and inactivity case (0.62) is above it, and the case with every risk factor observed (0.88) is higher still. Unknown variables are marginalized. They are not filled in with the most worrying value.",
    ),
    ("h1", "3. Project 2 - rule-based university FAQ chatbot"),
    ("h2", "Design"),
    (
        "p",
        "The knowledge base is src/faq_rules.json and contains 32 rules plus a fallback. A question is lower-cased, punctuation is removed, and a few synonyms are rewritten (enroll becomes register, credits becomes credit hours, Blackboard becomes elearning). Each rule has regular expressions and keywords. A matched pattern scores 10 plus a bonus for a longer, more specific pattern. A whole-word keyword adds 1.5. The highest score wins. A score below 2 uses the fallback.",
    ),
    ("h2", "Results"),
    (
        "code",
        "User: When can I register for courses?\n"
        "Bot:  Registration opens on 5th January.\n"
        "\n"
        "User: How can I register?\n"
        "Bot:  Registration opens on 5th January. Use the student\n"
        "      information system, check for time conflicts, then confirm.\n"
        "\n"
        "User: When is registration?\n"
        "Bot:  Registration opens on 5th January.\n"
        "\n"
        "User: How many credit hours is each course?\n"
        "Bot:  Each course is 3 credit hours.\n"
        "\n"
        "User: What happens if my GPA is low?\n"
        "Bot:  A GPA below 2.0 leads to academic probation.\n"
        "\n"
        "User: What is the weather on Mars?\n"
        "Bot:  I'm not sure about that. Please contact the college office.",
    ),
    (
        "p",
        "The two registration wordings from the brief reach the registration rules, and both replies contain the required sentence. They do not collapse into one rule: \"when\" returns the date, and \"how\" returns the date plus the steps. \"My GPA is low\" reaches the probation rule rather than the generic grade-point scale, because the longer pattern outranks a short keyword hit. The Mars question matches nothing and falls back. The date is the sample date from the brief, not a checked registrar announcement.",
    ),
    ("h1", "4. Project 3 - pathfinding with BFS, DFS, and A*"),
    ("h2", "Design"),
    (
        "p",
        "A cell is 0 if it is free and 1 if it is blocked. Movement is one step east, south, west, or north. BFS expands cells in the order they are discovered, so the first time it reaches the goal the path is shortest. DFS follows one branch and returns the first path it finds, which need not be short. A* orders cells by steps already taken plus Manhattan distance. Manhattan distance never exceeds the true remaining steps on this grid, so A* is also optimal.",
    ),
    ("h2", "Sample grid"),
    (
        "p",
        "The small grid follows the brief: the start is the top-left cell and the goal is the bottom-right cell, with obstacles in between. All three algorithms return the same 6-step path: (0,0), (0,1), (0,2), (1,2), (1,3), (1,4), (2,4). BFS and A* each expand 10 nodes. DFS expands 7. Average times on this grid are about 0.01 to 0.02 milliseconds. The coordinate list in the brief skips cells and includes a diagonal. This program prints every legal step, which is why the list is longer and stays on adjacent cells.",
    ),
    ("image", "project3_sample_paths.png", "Figure 1. Sample grid. Yellow cells were expanded, blue cells are the path, green is the start, and red is the goal."),
    ("h2", "20 by 20 obstacle grid"),
    (
        "code",
        "Algorithm   Steps   Nodes expanded   Average time\n"
        "BFS         38      273              0.478 ms\n"
        "DFS         46      57               0.100 ms\n"
        "A*          38      167              0.383 ms",
    ),
    (
        "p",
        "BFS and A* both take 38 steps, which is the optimality check: the heuristic did not pull A* onto a longer route. A* expands 167 nodes instead of 273 because it can ignore some cells that lead away from the goal. DFS expands only 57 nodes and is the fastest of the three, but its path is 46 steps. Stopping early is not the same as finding a better path. On the tiny sample, A* could not save work, because almost every free cell was relevant, so it expanded the same 10 nodes as BFS.",
    ),
    ("image", "project3_large_paths.png", "Figure 2. The same three searches on the 20 by 20 grid."),
    ("image", "project3_comparison.png", "Figure 3. Nodes expanded and average time on the 20 by 20 grid."),
    ("h1", "5. Project 4 - expert system for car faults"),
    ("h2", "Design"),
    (
        "p",
        "src/expert_rules.json holds 25 IF-THEN rules. Forward chaining fires a rule only when every condition is already a known fact, then adds the conclusion as a new fact. If nothing can fire, the engine asks the unknown question on the rule that is closest to firing. The first question is the complaint, so a brake problem is not asked about spark plugs. Some conclusions are intermediate. \"No electrical power\" is not a question for the user; later rules use it.",
    ),
    ("h2", "Results"),
    (
        "p",
        "Dim headlights and an engine that does not crank produce a weak-battery diagnosis. Dead headlights first conclude that there is no electrical power (rule R3). If the terminals are then corroded, rule R4 concludes that the connection should be cleaned before the battery is replaced. The trace shows R3 and then R4, and the system does not ask about spark. An engine that cranks with an empty gauge is diagnosed as out of fuel. An engine that cranks, has fuel indicated, and has no spark is diagnosed as an ignition fault. Brake noise with a soft pedal stops at the safety rule: do not drive the car. Each saved case lists the facts, the rules that fired, and the reason attached to the rule.",
    ),
    ("h1", "6. Project 5 - Tic-Tac-Toe with minimax and alpha-beta"),
    ("h2", "Design"),
    (
        "p",
        "The board is nine cells. X is the maximizer and O is the minimizer. A win for X scores 10 minus the depth, and a win for O scores depth minus 10, so a faster win is better than a slower one. A draw scores 0. Alpha-beta uses the same scoring and the same move order, and it cuts a branch only when the branch cannot change the decision already available.",
    ),
    ("h2", "Results"),
    (
        "p",
        "On a board where X already has two marks on the top row, both minimax and alpha-beta choose cell 3 and return the value 9. Minimax visits 827 nodes and alpha-beta visits 97. The move does not change. The pruning only removes work.",
    ),
    (
        "p",
        "From an empty board, alpha-beta gives X the value 0 after 20,865 nodes. The value 0 means perfect play draws. In a sample game, a weak user always takes the lowest-numbered free cell and the AI plays O. The AI wins. Across 20 games against a random opponent, the AI as X won 19, drew 1, and lost 0. As O it won 14, drew 6, and lost 0. The draws are cases where the random opponent happened to play a line that perfect play can only hold to a draw. A loss would have meant a bug in the search.",
    ),
    ("h1", "7. Project 6 - constraint-satisfaction scheduler"),
    ("h2", "Design"),
    (
        "p",
        "Each course is a variable. A value is a day, a time, and a room. Days are Monday to Thursday and times are 08:00, 10:00, 12:00, and 14:00. Lectures use LH-101 or LH-102. Labs use LAB-1. Backtracking assigns one course at a time and undoes the assignment when a later course has no legal slot. The next course is the one with the fewest remaining legal slots.",
    ),
    (
        "p",
        "Two courses conflict when they share a time and they also share a student group, an instructor, or a room. Dr. Ali is unavailable on Monday, Dr. Sara on Thursday, and Dr. Noor on Wednesday. Dr. Omar teaches only at 08:00 or 10:00. Group A contains ITCS440, ITCS333, MATH101, ENGL219, and ITCS301. Group B contains ITCS214, ITCS333, ITCS254, and PHYS101. ITCS333 belongs to both groups, so it blocks that time for every other course.",
    ),
    ("h2", "Result"),
    (
        "code",
        "ITCS254  Monday   08:00  LH-102  Dr. Sara   group B\n"
        "MATH101  Monday   08:00  LH-101  Dr. Omar   group A\n"
        "ITCS333  Monday   10:00  LH-101  Dr. Sara   groups A and B\n"
        "ENGL219  Monday   12:00  LH-101  Dr. Noor   group A\n"
        "PHYS101  Monday   12:00  LH-102  Dr. Huda   group B\n"
        "ITCS301  Monday   14:00  LH-101  Dr. Huda   group A\n"
        "ITCS214  Tuesday  08:00  LAB-1   Dr. Ali    group B\n"
        "ITCS440  Tuesday  10:00  LAB-1   Dr. Ali    group A\n"
        "\n"
        "No conflicts detected.",
    ),
    (
        "p",
        "MATH101 and ITCS254 both meet at Monday 08:00. That is allowed: they are different groups, different instructors, and different rooms. ITCS333 is the shared course, and nothing else is placed at Monday 10:00. Dr. Ali's two labs are on Tuesday, which respects the Monday ban and the single lab room. Dr. Huda teaches PHYS101 at 12:00 and ITCS301 at 14:00, so she is not double-booked. The same checker that the search uses is run again on the finished timetable.",
    ),
    ("h1", "8. Project 7 - knowledge-based movie recommender"),
    ("h2", "Design"),
    (
        "p",
        "There are 20 films and 18 rules. A rule fires only when the user's genres, duration, and mood satisfy its condition. It then adds its weight to every film that satisfies the film condition. Films in an avoided genre are removed first. The highest score is recommended. If two scores are equal, the shorter film wins. This is explicit scoring, not a trained model.",
    ),
    ("h2", "Results"),
    (
        "p",
        "Action and a short runtime recommend John Wick (2014) with score 9. The general action rule, the short-film rule, and the combined short-action rule all fire. Toy Story and A Quiet Place score only 2, because they are short but not action. Science fiction, a long runtime, and a thoughtful mood recommend Blade Runner 2049 (2017) with score 13. Arrival scores 7 because it is thoughtful science fiction but not long. Inception scores 4 because it is long science fiction but it is tagged intense rather than thoughtful.",
    ),
    (
        "p",
        "Comedy and a light mood give several comedies the same score of 8. Toy Story is recommended because it is the shortest of that tie. Horror and a short runtime give A Quiet Place and Get Out the same score of 9; A Quiet Place wins the tie on runtime. The saved transcript lists the rules that produced each score, so the recommendation can be checked by hand.",
    ),
    ("h1", "9. Project 8 - machine-learning comparison"),
    ("h2", "Data and preprocessing"),
    (
        "p",
        "The dataset is Breast Cancer Wisconsin (Diagnostic), from the UCI repository and loaded through scikit-learn. It has 569 samples, 30 numeric features, and no missing values. The classes are malignant (212) and benign (357). The split is 455 training rows and 114 test rows, stratified so both classes keep their proportion, with random_state 42.",
    ),
    (
        "p",
        "StandardScaler is fitted on the training fold only and is applied to linear regression, logistic regression, the neural network, and the support-vector machine. Those models are sensitive to the size of a measurement. The decision tree and the random forest use the raw measurements, because a threshold split does not change when a feature is rescaled. Scaling them would hide that distinction.",
    ),
    ("h2", "Results"),
    (
        "code",
        "Model                  Accuracy   Macro F1    MSE     Train accuracy\n"
        "Logistic regression      0.9825     0.9812   0.0215      0.9890\n"
        "SVM                      0.9825     0.9812   0.0231      0.9824\n"
        "Neural network           0.9561     0.9535   0.0349      1.0000\n"
        "Random forest            0.9561     0.9526   0.0330      1.0000\n"
        "Linear regression        0.9561     0.9521   0.0651      0.9692\n"
        "Decision tree            0.9123     0.9075   0.0877      1.0000",
    ),
    (
        "p",
        "Logistic regression has the best test macro F1. Its confusion matrix on the 114 test rows is [41, 1] for malignant and [1, 71] for benign: one malignant case is called benign, and one benign case is called malignant. Macro F1 is used so the larger benign class cannot hide errors on malignant cases. MSE is the mean squared error of the predicted probability, or of the raw score for linear regression.",
    ),
    ("image", "project8_accuracy_f1.png", "Figure 4. Test accuracy and macro F1."),
    ("image", "project8_mse.png", "Figure 5. Test mean squared error of the predicted scores."),
    ("h2", "What the comparison shows"),
    (
        "p",
        "Logistic regression is the classification form of regression, and it is the most stable model here. Training accuracy is 0.9890 and test accuracy is 0.9825, so it is not memorizing the training fold. The SVM matches it on accuracy and F1, with a slightly higher probability error (0.0231 against 0.0215).",
    ),
    (
        "p",
        "The decision tree reaches training accuracy 1.0000 and falls to 0.9123 on the test. That gap is overfitting: an unrestricted tree can cut the training rows until every training label is fit. The random forest also fits the training set perfectly, but the test accuracy stays at 0.9561. Averaging many trees removes part of the damage done by one deep tree. The neural network shows the same pattern, with training accuracy 1.0000 and test accuracy 0.9561.",
    ),
    (
        "p",
        "Linear regression is included because the brief asks for a regression model and for MSE. It is not a classifier. Thresholding its score at 0.5 still reaches 0.9561 accuracy, but the MSE is 0.0651, worse than the probabilistic models, because the score is not forced to stay between 0 and 1. These numbers describe this split only. They are not a medical device.",
    ),
    ("h1", "10. Testing"),
    (
        "p",
        "Nineteen automated tests pass. They check that enumeration and variable elimination agree, that a fully observed disease query equals the conditional table, and that added risk factors raise the probability. They check the registration and credit-hour sentences and the unknown-question fallback. They check that BFS and A* return equal path lengths, that A* expands fewer nodes than BFS on the large grid, and that a walled-off grid has no path. They check the forward-chaining diagnoses and the R3-then-R4 chain. They check that alpha-beta matches minimax, visits fewer nodes, draws from an empty board, and does not lose to a random opponent. They check that the timetable satisfies every constraint, that the film examples return John Wick, Blade Runner 2049, and A Quiet Place, and that every learning model reaches at least 0.85 accuracy and macro F1 on the held-out fold.",
    ),
    ("h1", "11. How to reproduce the results"),
    (
        "code",
        "cd the project folder\n"
        ".\\.venv\\Scripts\\python.exe main.py\n"
        ".\\.venv\\Scripts\\python.exe main.py --demo\n"
        ".\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v",
    ),
    (
        "p",
        "The menu runs one system interactively. The demo writes the transcripts and figures used in this report. The figures for search and for the model comparison are in the outputs folder, together with a text image of each transcript.",
    ),
    ("h1", "12. Conclusion"),
    (
        "p",
        "The eight programs cover the reasoning methods named in the brief: probabilistic inference, pattern-matching rules, uninformed and heuristic search, forward chaining, adversarial search, constraint satisfaction, and a knowledge-based recommender, plus a measured comparison of learning models. In each case the result is checked against the definition of the method. Equal BFS and A* lengths support optimality. Matching minimax and alpha-beta values support the pruning. A second inference algorithm supports the disease probabilities. A second pass of the constraint checker supports the timetable. The train-versus-test gap supports the claim about overfitting. The numbers in this report are the numbers saved from those runs.",
    ),
]


class Report(FPDF):
    def footer(self):
        self.set_y(-14)
        self.set_font("Times", "I", 9)
        self.cell(0, 8, f"ITCS440 Intelligent Systems  |  Page {self.page_no()}", align="C")


def write_markdown() -> None:
    lines = []
    for kind, *payload in BLOCKS:
        if kind == "title":
            lines.append(f"# {payload[0]}")
            lines.append("")
        elif kind == "center":
            lines.append(payload[0])
            lines.append("")
        elif kind == "h1":
            lines.append(f"## {payload[0]}")
            lines.append("")
        elif kind == "h2":
            lines.append(f"### {payload[0]}")
            lines.append("")
        elif kind == "p":
            lines.append(payload[0])
            lines.append("")
        elif kind == "code":
            lines.append("```")
            lines.append(payload[0])
            lines.append("```")
            lines.append("")
        elif kind == "image":
            filename, caption = payload
            lines.append(f"![{caption}](../outputs/{filename})")
            lines.append("")
            lines.append(caption)
            lines.append("")
    (REPORT_DIR / "ITCS440_Report.md").write_text("\n".join(lines), encoding="utf-8")


def _block(pdf: FPDF, height: float, text: str, align: str = "L") -> None:
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(0, height, text, align=align, new_x="LMARGIN", new_y="NEXT")


def write_pdf() -> None:
    pdf = Report()
    pdf.set_margins(18, 16, 18)
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()
    for kind, *payload in BLOCKS:
        if kind == "title":
            pdf.set_font("Times", "B", 18)
            _block(pdf, 9, payload[0], "C")
            pdf.ln(1)
        elif kind == "center":
            pdf.set_font("Times", "", 12)
            _block(pdf, 6, payload[0], "C")
        elif kind == "h1":
            pdf.ln(2)
            pdf.set_font("Times", "B", 13)
            _block(pdf, 7, payload[0])
            pdf.ln(1)
        elif kind == "h2":
            pdf.ln(1)
            pdf.set_font("Times", "B", 12)
            _block(pdf, 6, payload[0])
        elif kind == "p":
            pdf.set_font("Times", "", 11)
            _block(pdf, 5.4, payload[0])
            pdf.ln(1)
        elif kind == "code":
            pdf.set_font("Courier", "", 8)
            _block(pdf, 4.2, payload[0])
            pdf.ln(1)
        elif kind == "image":
            filename, caption = payload
            path = OUTPUT / filename
            pdf.ln(1)
            pdf.set_x(pdf.l_margin)
            pdf.image(str(path), w=pdf.epw)
            pdf.ln(1)
            pdf.set_font("Times", "I", 10)
            _block(pdf, 5, caption)
            pdf.ln(1)
    destination = REPORT_DIR / "ITCS440_Report.pdf"
    pdf.output(str(destination))
    print(f"Wrote {destination} ({pdf.page_no()} pages)")


if __name__ == "__main__":
    write_markdown()
    write_pdf()

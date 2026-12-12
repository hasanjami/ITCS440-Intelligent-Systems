"""
Project 1 — Bayesian network for heart-disease risk.

The network models how age, smoking, exercise, and blood pressure relate to
heart disease. Exact inference is done in two ways that must agree:

1. Enumeration of the joint distribution (48 possible worlds).
2. Variable elimination on the conditional probability tables.

Probabilities are illustrative teaching values, not clinical estimates.
They are not a medical diagnosis.
"""

from __future__ import annotations

from itertools import product

AGES = ("young", "middle", "senior")
YN = ("no", "yes")

# Root priors. These three causes have no parents in the graph.
P_AGE = {"young": 0.45, "middle": 0.35, "senior": 0.20}
P_SMOKING = {"no": 0.70, "yes": 0.30}
P_EXERCISE = {"no": 0.45, "yes": 0.55}

# P(high_bp = yes | age). Smoking and no exercise are added below.
_BP_AGE = {"young": 0.10, "middle": 0.25, "senior": 0.45}
_BP_SMOKING = 0.20
_BP_NO_EXERCISE = 0.15

# P(heart_disease = yes | parents). Every combination stays inside (0, 1)
# without clipping, so each table entry is directly explainable.
_DIS_AGE = {"young": 0.06, "middle": 0.14, "senior": 0.28}
_DIS_SMOKING = 0.22
_DIS_NO_EXERCISE = 0.12
_DIS_HIGH_BP = 0.26

VARIABLES = ("age", "smoking", "exercise", "high_bp", "heart_disease")
EDGES = (
    ("age", "high_bp"),
    ("smoking", "high_bp"),
    ("exercise", "high_bp"),
    ("age", "heart_disease"),
    ("smoking", "heart_disease"),
    ("exercise", "heart_disease"),
    ("high_bp", "heart_disease"),
)


def p_high_bp_yes(age: str, smoking: str, exercise: str) -> float:
    probability = _BP_AGE[age]
    if smoking == "yes":
        probability += _BP_SMOKING
    if exercise == "no":
        probability += _BP_NO_EXERCISE
    return probability


def p_disease_yes(age: str, smoking: str, exercise: str, high_bp: str) -> float:
    probability = _DIS_AGE[age]
    if smoking == "yes":
        probability += _DIS_SMOKING
    if exercise == "no":
        probability += _DIS_NO_EXERCISE
    if high_bp == "yes":
        probability += _DIS_HIGH_BP
    return probability


def high_bp_table() -> dict[tuple[str, str, str], float]:
    """P(high_bp=yes | age, smoking, exercise) for every parent combination."""
    return {
        (age, smoking, exercise): p_high_bp_yes(age, smoking, exercise)
        for age, smoking, exercise in product(AGES, YN, YN)
    }


def disease_table() -> dict[tuple[str, str, str, str], float]:
    """P(heart_disease=yes | age, smoking, exercise, high_bp)."""
    return {
        (age, smoking, exercise, high_bp): p_disease_yes(age, smoking, exercise, high_bp)
        for age, smoking, exercise, high_bp in product(AGES, YN, YN, YN)
    }


def joint(age: str, smoking: str, exercise: str, high_bp: str, disease: str) -> float:
    """Factorized joint probability of one complete assignment."""
    bp_yes = p_high_bp_yes(age, smoking, exercise)
    dis_yes = p_disease_yes(age, smoking, exercise, high_bp)
    return (
        P_AGE[age]
        * P_SMOKING[smoking]
        * P_EXERCISE[exercise]
        * (bp_yes if high_bp == "yes" else 1.0 - bp_yes)
        * (dis_yes if disease == "yes" else 1.0 - dis_yes)
    )


def _matches(assignment: dict[str, str], evidence: dict[str, str]) -> bool:
    return all(assignment[name] == value for name, value in evidence.items())


def enumerate_query(evidence: dict[str, str] | None = None) -> float:
    """P(heart_disease=yes | evidence) by summing the 48-world joint distribution."""
    evidence = evidence or {}
    unknown = [name for name in evidence if name not in VARIABLES]
    if unknown:
        raise KeyError(f"Unknown variables: {', '.join(unknown)}")

    numerator = 0.0
    denominator = 0.0
    for age, smoking, exercise, high_bp, disease in product(AGES, YN, YN, YN, YN):
        assignment = {
            "age": age,
            "smoking": smoking,
            "exercise": exercise,
            "high_bp": high_bp,
            "heart_disease": disease,
        }
        if not _matches(assignment, evidence):
            continue
        probability = joint(age, smoking, exercise, high_bp, disease)
        denominator += probability
        if disease == "yes":
            numerator += probability
    if denominator == 0.0:
        raise ValueError(f"Evidence is impossible: {evidence}")
    return numerator / denominator


class Factor:
    """A discrete potential: a probability for every assignment of its variables."""

    def __init__(self, variables: list[str], table: dict[tuple, float]):
        self.variables = variables
        self.table = table

    def restrict(self, evidence: dict[str, str]) -> "Factor":
        kept = [name for name in self.variables if name not in evidence]
        table: dict[tuple, float] = {}
        for key, probability in self.table.items():
            assignment = dict(zip(self.variables, key))
            if any(assignment[name] != value for name, value in evidence.items() if name in assignment):
                continue
            new_key = tuple(assignment[name] for name in kept)
            table[new_key] = table.get(new_key, 0.0) + probability
        return Factor(kept, table)


def _multiply(left: Factor, right: Factor) -> Factor:
    shared = [name for name in left.variables if name in right.variables]
    variables = left.variables + [name for name in right.variables if name not in left.variables]
    table: dict[tuple, float] = {}
    for left_key, left_p in left.table.items():
        left_assignment = dict(zip(left.variables, left_key))
        for right_key, right_p in right.table.items():
            right_assignment = dict(zip(right.variables, right_key))
            if any(left_assignment[name] != right_assignment[name] for name in shared):
                continue
            merged = {**left_assignment, **right_assignment}
            key = tuple(merged[name] for name in variables)
            table[key] = table.get(key, 0.0) + left_p * right_p
    return Factor(variables, table)


def _sum_out(factor: Factor, variable: str) -> Factor:
    if variable not in factor.variables:
        return factor
    index = factor.variables.index(variable)
    variables = [name for name in factor.variables if name != variable]
    table: dict[tuple, float] = {}
    for key, probability in factor.table.items():
        new_key = tuple(value for i, value in enumerate(key) if i != index)
        table[new_key] = table.get(new_key, 0.0) + probability
    return Factor(variables, table)


def _root_factor(variable: str, distribution: dict[str, float]) -> Factor:
    return Factor([variable], {(state,): probability for state, probability in distribution.items()})


def _binary_child_factor(variable: str, parents: list[str], yes_probability) -> Factor:
    """Build P(variable | parents) where yes_probability(parent assignment) returns P(yes)."""
    parent_domains = {"age": AGES, "smoking": YN, "exercise": YN, "high_bp": YN}
    table: dict[tuple, float] = {}
    domains = [parent_domains[parent] for parent in parents]
    for parent_values in product(*domains):
        p_yes = float(yes_probability(*parent_values))
        for state, probability in (("yes", p_yes), ("no", 1.0 - p_yes)):
            table[parent_values + (state,)] = probability
    return Factor(parents + [variable], table)


def network_factors() -> list[Factor]:
    return [
        _root_factor("age", P_AGE),
        _root_factor("smoking", P_SMOKING),
        _root_factor("exercise", P_EXERCISE),
        _binary_child_factor("high_bp", ["age", "smoking", "exercise"], p_high_bp_yes),
        _binary_child_factor(
            "heart_disease",
            ["age", "smoking", "exercise", "high_bp"],
            p_disease_yes,
        ),
    ]


def variable_elimination(evidence: dict[str, str] | None = None) -> float:
    """P(heart_disease=yes | evidence) by multiplying factors and summing out hidden variables."""
    evidence = dict(evidence or {})
    factors = [factor.restrict(evidence) for factor in network_factors()]
    hidden = [
        name
        for name in ("high_bp", "age", "smoking", "exercise")
        if name not in evidence
    ]
    for variable in hidden:
        involved = [factor for factor in factors if variable in factor.variables]
        rest = [factor for factor in factors if variable not in factor.variables]
        if not involved:
            continue
        product_factor = involved[0]
        for factor in involved[1:]:
            product_factor = _multiply(product_factor, factor)
        factors = rest + [_sum_out(product_factor, variable)]

    result = factors[0]
    for factor in factors[1:]:
        result = _multiply(result, factor)
    result = _sum_out(result, "heart_disease") if "heart_disease" in evidence else result

    # `result` is a distribution over whatever disease values were not fixed.
    # When disease itself is evidence, the factor is a single number and the
    # conditional probability of the observed value is 1 after normalization
    # of a one-row table. The usual query leaves disease unobserved.
    if "heart_disease" in evidence:
        return 1.0 if evidence["heart_disease"] == "yes" else 0.0

    yes = result.table.get(("yes",), 0.0)
    no = result.table.get(("no",), 0.0)
    total = yes + no
    if total == 0.0:
        raise ValueError(f"Evidence is impossible: {evidence}")
    return yes / total


def probability_of_disease(evidence: dict[str, str] | None = None) -> float:
    """Public query. Enumeration is the reference; variable elimination must match it."""
    enumerated = enumerate_query(evidence)
    eliminated = variable_elimination(evidence)
    if abs(enumerated - eliminated) > 1e-9:
        raise RuntimeError(
            f"Inference methods disagree: enumeration={enumerated}, elimination={eliminated}"
        )
    return enumerated


def baseline_risk() -> float:
    return probability_of_disease({})


def _effect_notes(evidence: dict[str, str]) -> list[str]:
    notes = []
    age = evidence.get("age")
    if age == "senior":
        notes.append("Older age raises both blood pressure and heart-disease probability.")
    elif age == "young":
        notes.append("Younger age lowers the prior risk before other factors are applied.")
    elif age == "middle":
        notes.append("Middle age sits between the young and senior risk levels.")

    if evidence.get("smoking") == "yes":
        notes.append("Smoking raises heart-disease probability by 0.22 and high blood pressure by 0.20.")
    elif evidence.get("smoking") == "no":
        notes.append("Not smoking keeps the smoking terms out of both conditional tables.")

    if evidence.get("exercise") == "no":
        notes.append("No regular exercise adds 0.12 to disease risk and 0.15 to high blood pressure.")
    elif evidence.get("exercise") == "yes":
        notes.append("Regular exercise removes the extra risk attached to inactivity.")

    if evidence.get("high_bp") == "yes":
        notes.append("Known high blood pressure adds 0.26 directly to disease risk.")
    elif evidence.get("high_bp") == "no":
        notes.append("Known normal blood pressure removes the largest single disease term.")
    elif any(key in evidence for key in ("age", "smoking", "exercise")):
        notes.append("Blood pressure was not observed, so the query sums over both blood-pressure states.")
    return notes


def explain(evidence: dict[str, str]) -> str:
    posterior = probability_of_disease(evidence)
    baseline = baseline_risk()
    delta = posterior - baseline
    if delta > 0.02:
        relation = "higher than"
    elif delta < -0.02:
        relation = "lower than"
    else:
        relation = "close to"
    lines = [
        "Evidence: " + (", ".join(f"{key}={value}" for key, value in evidence.items()) if evidence else "none"),
        f"P(heart_disease=yes | evidence) = {posterior:.4f}",
        f"P(heart_disease=no  | evidence) = {1.0 - posterior:.4f}",
        f"Baseline with no evidence = {baseline:.4f}",
        f"This case is {relation} the baseline by {delta:+.4f}.",
    ]
    notes = _effect_notes(evidence)
    if notes:
        lines.append("Why:")
        lines.extend(f"  - {note}" for note in notes)
    if not evidence or set(evidence) < {"age", "smoking", "exercise", "high_bp"}:
        lines.append("Hidden variables were marginalized with exact inference, not guessed.")
    return "\n".join(lines)


DEMO_CASES = [
    {"smoking": "yes", "exercise": "no"},
    {"smoking": "no", "exercise": "yes", "age": "young", "high_bp": "no"},
    {"age": "senior", "smoking": "yes", "exercise": "no", "high_bp": "yes"},
    {"age": "middle", "high_bp": "yes"},
    {"exercise": "yes", "smoking": "no"},
]


def run_demo() -> str:
    lines = [
        "Bayesian network: heart-disease risk",
        "Structure: age, smoking, exercise -> high_bp -> heart_disease",
        "         age, smoking, exercise ----------> heart_disease",
        "Inference: exact enumeration and variable elimination (they match).",
        "These probabilities are a teaching model, not a medical diagnosis.",
        "",
        explain({}),
        "",
    ]
    for index, evidence in enumerate(DEMO_CASES, start=1):
        lines.append(f"Case {index}")
        lines.append(explain(evidence))
        lines.append("")
    focus = probability_of_disease({"smoking": "yes", "exercise": "no"})
    lines.append("Sample from the brief, evaluated on this network:")
    lines.append("Given: Smoking=Yes, Exercise=No")
    lines.append(f"P(Disease=Yes) = {focus:.2f}")
    return "\n".join(lines).rstrip() + "\n"


def interactive() -> None:
    print("Heart-disease Bayesian network. Press Enter to leave a variable unknown.")
    print("age: young / middle / senior    other variables: yes / no")
    evidence = {}
    prompts = {
        "age": "Age [young/middle/senior]: ",
        "smoking": "Smoking [yes/no]: ",
        "exercise": "Regular exercise [yes/no]: ",
        "high_bp": "High blood pressure [yes/no]: ",
    }
    allowed = {"age": AGES, "smoking": YN, "exercise": YN, "high_bp": YN}
    for name, prompt in prompts.items():
        while True:
            raw = input(prompt).strip().lower()
            if raw == "":
                break
            if raw in allowed[name]:
                evidence[name] = raw
                break
            print(f"  Enter one of: {', '.join(allowed[name])}, or press Enter to skip.")
    print()
    print(explain(evidence))

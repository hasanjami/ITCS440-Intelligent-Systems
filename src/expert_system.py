"""
Project 4 — expert system for car-fault diagnosis.

Forward chaining starts from facts and applies IF-THEN rules. When a rule's
conditions are all known and true, its conclusion is added as a new fact.
If a diagnosis is not yet known, the engine asks the question that brings the
closest rule to firing. Intermediate facts, such as "no electrical power",
can unlock later rules. That is the forward chain.
"""

from __future__ import annotations

import json
from pathlib import Path

RULE_PATH = Path(__file__).with_name("expert_rules.json")


def load_knowledge(path: Path = RULE_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class ExpertSystem:
    def __init__(self, knowledge: dict | None = None):
        self.knowledge = knowledge or load_knowledge()
        self.questions = self.knowledge["questions"]
        self.rules = self.knowledge["rules"]
        self.facts: dict[str, str] = {}
        self.fired: list[dict] = []
        self.asked: list[str] = []

    def _status(self, rule: dict) -> tuple[str, list[str]]:
        unknown = []
        for condition in rule["if"]:
            attr = condition["attr"]
            if attr not in self.facts:
                if attr not in self.questions:
                    return "waiting", []
                unknown.append(attr)
            elif self.facts[attr] != condition["equals"]:
                return "blocked", []
        if unknown:
            return "open", unknown
        return "ready", []

    def _fire(self, rule: dict) -> None:
        conclusion = rule["then"]
        self.facts[conclusion["attr"]] = conclusion["equals"]
        self.fired.append(rule)

    def diagnose(self, ask) -> str:
        """Apply forward chaining. `ask(attr, question_spec)` returns the user's answer."""
        while "diagnosis" not in self.facts:
            ready = []
            open_rules = []
            fired_ids = {rule["id"] for rule in self.fired}
            for rule in self.rules:
                if rule["id"] in fired_ids:
                    continue
                status, unknown = self._status(rule)
                if status == "ready":
                    ready.append(rule)
                elif status == "open":
                    open_rules.append((len(unknown), -rule["priority"], rule["id"], unknown, rule))

            if ready:
                ready.sort(key=lambda rule: (-rule["priority"], rule["id"]))
                self._fire(ready[0])
                continue

            if not open_rules:
                self.facts["diagnosis"] = (
                    "No diagnosis rule matched these facts. The case is outside this knowledge base; "
                    "inspect the car in person or ask a mechanic."
                )
                break

            open_rules.sort()
            attr = open_rules[0][3][0]
            spec = self.questions[attr]
            answer = ask(attr, spec).strip().lower()
            if answer not in spec["options"]:
                raise ValueError(f"{attr} cannot be '{answer}'. Expected one of {spec['options']}.")
            self.facts[attr] = answer
            self.asked.append(attr)

        return self.report()

    def report(self) -> str:
        lines = [
            self.knowledge["disclaimer"],
            "",
            "Facts:",
        ]
        for attr, value in self.facts.items():
            if attr != "diagnosis":
                lines.append(f"  {attr} = {value}")
        lines.append("")
        lines.append("Forward chain:")
        if not self.fired:
            lines.append("  No rule fired.")
        for rule in self.fired:
            conditions = ", ".join(f"{item['attr']}={item['equals']}" for item in rule["if"])
            conclusion = rule["then"]
            lines.append(f"  {rule['id']}: IF {conditions}")
            lines.append(f"       THEN {conclusion['attr']} = {conclusion['equals']}")
            lines.append(f"       Reason: {rule['because']}")
        lines.append("")
        lines.append(f"Diagnosis: {self.facts.get('diagnosis', 'unknown')}")
        return "\n".join(lines)


def scripted_ask(answers: dict[str, str]):
    def ask(attr: str, spec: dict) -> str:
        if attr not in answers:
            raise KeyError(f"Demo has no answer for '{attr}'. Prompt: {spec['prompt']}")
        return answers[attr]

    return ask


DEMO_CASES = [
    (
        "Weak battery",
        {
            "complaint": "will_not_start",
            "key_turns": "yes",
            "fuel_smell": "no",
            "engine_cranks": "no",
            "headlights": "dim",
        },
    ),
    (
        "Corroded battery terminals",
        {
            "complaint": "will_not_start",
            "key_turns": "yes",
            "fuel_smell": "no",
            "engine_cranks": "no",
            "headlights": "off",
            "terminals_corroded": "yes",
        },
    ),
    (
        "Out of fuel",
        {
            "complaint": "will_not_start",
            "key_turns": "yes",
            "fuel_smell": "no",
            "engine_cranks": "yes",
            "fuel_gauge": "empty",
        },
    ),
    (
        "Ignition fault",
        {
            "complaint": "will_not_start",
            "key_turns": "yes",
            "fuel_smell": "no",
            "engine_cranks": "yes",
            "fuel_gauge": "not_empty",
            "spark_present": "no",
        },
    ),
    (
        "Unsafe brakes",
        {
            "complaint": "brakes",
            "brake_noise": "yes",
            "brake_pedal": "soft",
        },
    ),
]


def run_case(title: str, answers: dict[str, str]) -> str:
    system = ExpertSystem()
    system.diagnose(scripted_ask(answers))
    return f"Case: {title}\n" + system.report()


def run_demo() -> str:
    knowledge = load_knowledge()
    parts = [
        "Car-fault expert system",
        f"Rules: {len(knowledge['rules'])}",
        "Control: forward chaining. The engine asks only the fact needed by the closest rule.",
        "",
    ]
    parts.extend(run_case(title, answers) for title, answers in DEMO_CASES)
    return "\n\n".join(parts).rstrip() + "\n"


def interactive() -> None:
    system = ExpertSystem()
    print(system.knowledge["disclaimer"])
    print("Answer with the exact option word shown in brackets.\n")

    def ask(attr: str, spec: dict) -> str:
        options = "/".join(spec["options"])
        while True:
            raw = input(f"{spec['prompt']} ({options})\n> ").strip().lower()
            if raw in spec["options"]:
                return raw
            print(f"Please answer with one of: {', '.join(spec['options'])}")

    print()
    print(system.diagnose(ask))

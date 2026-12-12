"""
Project 2 — rule-based chatbot for university questions.

The bot normalizes the question, scores every IF-THEN rule, and returns the
highest-scoring reply. Matching uses regular expressions plus keywords so
different wordings of the same question still hit the rule. A fallback rule
answers when nothing scores high enough.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

RULE_PATH = Path(__file__).with_name("faq_rules.json")

SYNONYMS = (
    (re.compile(r"\benrolment\b"), "registration"),
    (re.compile(r"\benrollment\b"), "registration"),
    (re.compile(r"\benrol\b"), "register"),
    (re.compile(r"\benroll\b"), "register"),
    (re.compile(r"\bsign up\b"), "register"),
    (re.compile(r"\bcredits\b"), "credit hours"),
    (re.compile(r"\bblackboard\b"), "elearning"),
    (re.compile(r"\bmoodle\b"), "elearning"),
    (re.compile(r"\blms\b"), "elearning"),
    (re.compile(r"\badviser\b"), "advisor"),
)


def load_rules(path: Path = RULE_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def normalize(text: str) -> str:
    text = text.lower().replace("'", "")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    for pattern, replacement in SYNONYMS:
        text = pattern.sub(replacement, text)
    return text


def score_rule(rule: dict, text: str) -> float:
    score = 0.0
    for pattern in rule["patterns"]:
        if re.search(pattern, text):
            # Longer patterns are more specific, so they outrank a short pattern plus a keyword.
            score += 10.0 + len(pattern) / 10.0
    for keyword in rule["keywords"]:
        if re.search(rf"\b{re.escape(keyword)}\b", text):
            score += 1.5
    return score


def reply(question: str, knowledge: dict | None = None) -> dict:
    knowledge = knowledge or load_rules()
    text = normalize(question)
    if not text:
        return {
            "response": "Please type a question about university services.",
            "rule_id": "empty",
            "score": 0.0,
        }

    best_rule = None
    best_score = 0.0
    for rule in knowledge["rules"]:
        score = score_rule(rule, text)
        if score > best_score:
            best_rule = rule
            best_score = score

    if best_rule is None or best_score < 2.0:
        return {"response": knowledge["fallback"], "rule_id": "fallback", "score": best_score}
    return {"response": best_rule["response"], "rule_id": best_rule["id"], "score": best_score}


DEMO_QUESTIONS = [
    "When can I register for courses?",
    "How can I register?",
    "When is registration?",
    "How many credit hours is each course?",
    "What is the maximum credit load?",
    "How do I drop a course?",
    "Where do I find the exam schedule?",
    "What happens if my GPA is low?",
    "Can I use Blackboard for assignments?",
    "What time does the library open?",
    "How do I apply for a scholarship?",
    "Is there parking for students?",
    "What is the weather on Mars?",
]


def run_demo() -> str:
    knowledge = load_rules()
    lines = [
        "University FAQ chatbot",
        f"Rules loaded: {len(knowledge['rules'])}",
        "Matching: normalize the text, score patterns and keywords, reply with the best rule.",
        "",
    ]
    for question in DEMO_QUESTIONS:
        result = reply(question, knowledge)
        lines.append(f"User: {question}")
        lines.append(f"Bot:  {result['response']}")
        lines.append(f"      (rule: {result['rule_id']}, score: {result['score']:.1f})")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def interactive() -> None:
    knowledge = load_rules()
    print("University FAQ chatbot. Type 'quit' to exit.")
    print(f"{len(knowledge['rules'])} rules are loaded. Dates in the answers are sample course data.")
    while True:
        question = input("You: ").strip()
        if question.lower() in {"quit", "exit", "bye"}:
            print("Bot: Goodbye.")
            return
        result = reply(question, knowledge)
        print(f"Bot: {result['response']}")

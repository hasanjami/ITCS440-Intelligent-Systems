"""
Project 6 — constraint-satisfaction scheduler.

Each course is a variable. Each value is a day, time, and room. Backtracking
search assigns one course at a time and rejects an assignment as soon as it
breaks a constraint. The next variable is chosen by the minimum-remaining-values
heuristic, so the tightest course is scheduled first.
"""

from __future__ import annotations

from dataclasses import dataclass

DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday")
TIMES = ("08:00", "10:00", "12:00", "14:00")
LECTURE_ROOMS = ("LH-101", "LH-102")
LAB_ROOMS = ("LAB-1",)


@dataclass(frozen=True)
class Course:
    code: str
    title: str
    instructor: str
    kind: str
    groups: tuple[str, ...]


@dataclass(frozen=True)
class Slot:
    day: str
    time: str
    room: str

    def label(self) -> str:
        return f"{self.day} {self.time} ({self.room})"


COURSES = (
    Course("ITCS440", "Intelligent Systems", "Dr. Ali", "lab", ("A",)),
    Course("ITCS214", "Data Structures", "Dr. Ali", "lab", ("B",)),
    Course("ITCS333", "Web Development", "Dr. Sara", "lecture", ("A", "B")),
    Course("ITCS254", "Discrete Mathematics", "Dr. Sara", "lecture", ("B",)),
    Course("MATH101", "Calculus I", "Dr. Omar", "lecture", ("A",)),
    Course("PHYS101", "Physics I", "Dr. Huda", "lecture", ("B",)),
    Course("ENGL219", "English for IT", "Dr. Noor", "lecture", ("A",)),
    Course("ITCS301", "Operating Systems", "Dr. Huda", "lecture", ("A",)),
)

# Unary availability constraints. A blocked slot is removed from the domain.
UNAVAILABLE = {
    "Dr. Ali": lambda day, time: day == "Monday",
    "Dr. Sara": lambda day, time: day == "Thursday",
    "Dr. Omar": lambda day, time: time not in {"08:00", "10:00"},
    "Dr. Noor": lambda day, time: day == "Wednesday",
}

CONSTRAINTS = (
    "No two courses that share a student group meet at the same time.",
    "No instructor teaches two courses at the same time.",
    "No room holds two courses at the same time.",
    "Lab courses use LAB-1. Lectures use LH-101 or LH-102.",
    "Dr. Ali is not available on Monday.",
    "Dr. Sara is not available on Thursday.",
    "Dr. Omar teaches only at 08:00 or 10:00.",
    "Dr. Noor is not available on Wednesday.",
)


def _domain_for(course: Course) -> tuple[Slot, ...]:
    rooms = LAB_ROOMS if course.kind == "lab" else LECTURE_ROOMS
    blocked = UNAVAILABLE.get(course.instructor, lambda day, time: False)
    slots = [
        Slot(day, time, room)
        for day in DAYS
        for time in TIMES
        for room in rooms
        if not blocked(day, time)
    ]
    return tuple(slots)


DOMAINS = {course.code: _domain_for(course) for course in COURSES}
COURSE_BY_CODE = {course.code: course for course in COURSES}


def conflicts(course: Course, slot: Slot, assignment: dict[str, Slot]) -> bool:
    for other_code, other_slot in assignment.items():
        other = COURSE_BY_CODE[other_code]
        same_time = slot.day == other_slot.day and slot.time == other_slot.time
        if not same_time:
            continue
        if course.instructor == other.instructor:
            return True
        if slot.room == other_slot.room:
            return True
        if set(course.groups) & set(other.groups):
            return True
    return False


def assignment_is_valid(assignment: dict[str, Slot]) -> bool:
    if set(assignment) != set(COURSE_BY_CODE):
        return False
    for code, slot in assignment.items():
        course = COURSE_BY_CODE[code]
        if slot not in DOMAINS[code]:
            return False
        others = {key: value for key, value in assignment.items() if key != code}
        if conflicts(course, slot, others):
            return False
    return True


def _select_unassigned(assignment: dict[str, Slot]) -> Course:
    pending = [course for course in COURSES if course.code not in assignment]

    def remaining(course: Course) -> tuple[int, str]:
        count = sum(1 for slot in DOMAINS[course.code] if not conflicts(course, slot, assignment))
        return count, course.code

    return min(pending, key=remaining)


def solve(assignment: dict[str, Slot] | None = None) -> dict[str, Slot] | None:
    """Backtracking search with the minimum-remaining-values heuristic."""
    assignment = {} if assignment is None else assignment
    if len(assignment) == len(COURSES):
        return assignment
    course = _select_unassigned(assignment)
    for slot in DOMAINS[course.code]:
        if conflicts(course, slot, assignment):
            continue
        assignment[course.code] = slot
        solved = solve(assignment)
        if solved is not None:
            return solved
        del assignment[course.code]
    return None


def format_schedule(assignment: dict[str, Slot]) -> str:
    lines = ["Weekly schedule", ""]
    order = {day: index for index, day in enumerate(DAYS)}
    for code, slot in sorted(assignment.items(), key=lambda item: (order[item[1].day], item[1].time, item[0])):
        course = COURSE_BY_CODE[code]
        lines.append(
            f"{course.code} {course.title} -> {slot.day} {slot.time} | {slot.room} | {course.instructor} | group {', '.join(course.groups)}"
        )
    lines.append("")
    lines.append("Constraints enforced:")
    lines.extend(f"- {item}" for item in CONSTRAINTS)
    lines.append("")
    lines.append("No conflicts detected." if assignment_is_valid(assignment) else "Conflicts remain.")
    return "\n".join(lines)


def run_demo() -> str:
    assignment = solve()
    if assignment is None:
        return "No schedule satisfies every constraint.\n"
    return format_schedule(assignment) + "\n"


def interactive() -> None:
    print(run_demo())
    print("Press Enter to finish.")
    input()

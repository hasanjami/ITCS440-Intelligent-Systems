"""
Project 7 — knowledge-based movie recommender.

Preferences are matched with explicit IF-THEN rules. A rule fires only when
the user profile meets its condition, and it then adds weight to every movie
that meets its movie condition. The highest score wins. Avoided genres are
removed before ranking. This is logical scoring, not a trained model.
"""

from __future__ import annotations

MOVIES = (
    {"title": "John Wick (2014)", "genres": ("action",), "minutes": 101, "mood": "intense"},
    {"title": "Mad Max: Fury Road (2015)", "genres": ("action",), "minutes": 120, "mood": "intense"},
    {"title": "The Dark Knight (2008)", "genres": ("action", "crime"), "minutes": 152, "mood": "intense"},
    {"title": "Die Hard (1988)", "genres": ("action",), "minutes": 132, "mood": "intense"},
    {"title": "Superbad (2007)", "genres": ("comedy",), "minutes": 113, "mood": "light"},
    {"title": "The Grand Budapest Hotel (2014)", "genres": ("comedy",), "minutes": 99, "mood": "light"},
    {"title": "Paddington 2 (2017)", "genres": ("comedy", "family"), "minutes": 104, "mood": "light"},
    {"title": "Toy Story (1995)", "genres": ("animation", "comedy"), "minutes": 81, "mood": "light"},
    {"title": "Amelie (2001)", "genres": ("comedy", "romance"), "minutes": 122, "mood": "light"},
    {"title": "The Princess Bride (1987)", "genres": ("adventure", "comedy"), "minutes": 98, "mood": "light"},
    {"title": "Whiplash (2014)", "genres": ("drama",), "minutes": 106, "mood": "intense"},
    {"title": "The Social Network (2010)", "genres": ("drama",), "minutes": 120, "mood": "thoughtful"},
    {"title": "Forrest Gump (1994)", "genres": ("drama",), "minutes": 142, "mood": "light"},
    {"title": "Inception (2010)", "genres": ("sci-fi", "action"), "minutes": 148, "mood": "intense"},
    {"title": "Arrival (2016)", "genres": ("sci-fi",), "minutes": 116, "mood": "thoughtful"},
    {"title": "Blade Runner 2049 (2017)", "genres": ("sci-fi",), "minutes": 164, "mood": "thoughtful"},
    {"title": "Spirited Away (2001)", "genres": ("animation", "fantasy"), "minutes": 125, "mood": "thoughtful"},
    {"title": "The Conjuring (2013)", "genres": ("horror",), "minutes": 112, "mood": "intense"},
    {"title": "A Quiet Place (2018)", "genres": ("horror",), "minutes": 90, "mood": "intense"},
    {"title": "Get Out (2017)", "genres": ("horror", "thriller"), "minutes": 104, "mood": "thoughtful"},
)

RULES = (
    {
        "id": "R1",
        "when": {"genres_include": ("action",)},
        "movie": {"genres_include": ("action",)},
        "weight": 2,
        "because": "The user asked for action, so action films receive weight.",
    },
    {
        "id": "R2",
        "when": {"duration": "short"},
        "movie": {"duration": "short"},
        "weight": 2,
        "because": "The user asked for a short film, so films of about 105 minutes or less receive weight.",
    },
    {
        "id": "R3",
        "when": {"genres_include": ("action",), "duration": "short"},
        "movie": {"genres_include": ("action",), "duration": "short"},
        "weight": 5,
        "because": "Action and a short runtime together prefer a short action film.",
    },
    {
        "id": "R4",
        "when": {"genres_include": ("comedy",)},
        "movie": {"genres_include": ("comedy",)},
        "weight": 2,
        "because": "The user asked for comedy, so comedies receive weight.",
    },
    {
        "id": "R5",
        "when": {"mood": "light"},
        "movie": {"mood": "light"},
        "weight": 2,
        "because": "A light mood prefers films tagged as light.",
    },
    {
        "id": "R6",
        "when": {"genres_include": ("comedy",), "mood": "light"},
        "movie": {"genres_include": ("comedy",), "mood": "light"},
        "weight": 4,
        "because": "Comedy plus a light mood prefers a light comedy.",
    },
    {
        "id": "R7",
        "when": {"genres_include": ("sci-fi",)},
        "movie": {"genres_include": ("sci-fi",)},
        "weight": 2,
        "because": "The user asked for science fiction.",
    },
    {
        "id": "R8",
        "when": {"mood": "thoughtful"},
        "movie": {"mood": "thoughtful"},
        "weight": 2,
        "because": "A thoughtful mood prefers films tagged as thoughtful.",
    },
    {
        "id": "R9",
        "when": {"duration": "long"},
        "movie": {"duration": "long"},
        "weight": 2,
        "because": "The user asked for a long film.",
    },
    {
        "id": "R10",
        "when": {"genres_include": ("sci-fi",), "mood": "thoughtful"},
        "movie": {"genres_include": ("sci-fi",), "mood": "thoughtful"},
        "weight": 3,
        "because": "Thoughtful science fiction is preferred when both are requested.",
    },
    {
        "id": "R11",
        "when": {"genres_include": ("sci-fi",), "mood": "thoughtful", "duration": "long"},
        "movie": {"genres_include": ("sci-fi",), "mood": "thoughtful", "duration": "long"},
        "weight": 4,
        "because": "The three science-fiction preferences together select a long, thoughtful science-fiction film.",
    },
    {
        "id": "R12",
        "when": {"genres_include": ("horror",)},
        "movie": {"genres_include": ("horror",)},
        "weight": 3,
        "because": "The user asked for horror.",
    },
    {
        "id": "R13",
        "when": {"genres_include": ("horror",), "duration": "short"},
        "movie": {"genres_include": ("horror",), "duration": "short"},
        "weight": 4,
        "because": "A short horror request adds weight to every short horror film. The shorter film wins if the scores tie.",
    },
    {
        "id": "R14",
        "when": {"genres_include": ("drama",)},
        "movie": {"genres_include": ("drama",)},
        "weight": 2,
        "because": "The user asked for drama.",
    },
    {
        "id": "R15",
        "when": {"genres_include": ("animation",)},
        "movie": {"genres_include": ("animation",)},
        "weight": 3,
        "because": "The user asked for animation.",
    },
    {
        "id": "R16",
        "when": {"mood": "intense"},
        "movie": {"mood": "intense"},
        "weight": 2,
        "because": "An intense mood prefers films tagged as intense.",
    },
    {
        "id": "R17",
        "when": {"genres_include": ("family",)},
        "movie": {"genres_include": ("family",)},
        "weight": 3,
        "because": "The user asked for a family film.",
    },
    {
        "id": "R18",
        "when": {"duration": "medium"},
        "movie": {"duration": "medium"},
        "weight": 1,
        "because": "A medium runtime adds a small preference for mid-length films.",
    },
)


def duration_band(minutes: int) -> str:
    if minutes <= 105:
        return "short"
    if minutes >= 140:
        return "long"
    return "medium"


def _includes(required, owned) -> bool:
    return set(required).issubset(set(owned))


def _user_matches(rule: dict, profile: dict) -> bool:
    when = rule["when"]
    if "genres_include" in when and not _includes(when["genres_include"], profile["genres"]):
        return False
    if "duration" in when and profile["duration"] != when["duration"]:
        return False
    if "mood" in when and profile["mood"] != when["mood"]:
        return False
    return True


def _movie_matches(rule: dict, movie: dict) -> bool:
    cond = rule["movie"]
    if "genres_include" in cond and not _includes(cond["genres_include"], movie["genres"]):
        return False
    if "duration" in cond and duration_band(movie["minutes"]) != cond["duration"]:
        return False
    if "mood" in cond and movie["mood"] != cond["mood"]:
        return False
    return True


def recommend(profile: dict) -> dict:
    candidates = [
        movie
        for movie in MOVIES
        if not (set(movie["genres"]) & set(profile.get("avoid", ())))
    ]
    scores = {movie["title"]: 0 for movie in candidates}
    reasons: dict[str, list[dict]] = {movie["title"]: [] for movie in candidates}
    fired = []
    for rule in RULES:
        if not _user_matches(rule, profile):
            continue
        fired.append(rule)
        for movie in candidates:
            if _movie_matches(rule, movie):
                scores[movie["title"]] += rule["weight"]
                reasons[movie["title"]].append(rule)

    ranked = sorted(
        candidates,
        key=lambda movie: (-scores[movie["title"]], movie["minutes"], movie["title"]),
    )
    return {"ranked": ranked, "scores": scores, "reasons": reasons, "fired": fired}


def format_recommendation(profile: dict, limit: int = 3) -> str:
    result = recommend(profile)
    lines = [
        "Profile: genres={genres}; duration={duration}; mood={mood}; avoid={avoid}".format(
            genres=", ".join(profile["genres"]) or "any",
            duration=profile["duration"],
            mood=profile["mood"],
            avoid=", ".join(profile.get("avoid", ())) or "none",
        )
    ]
    if not result["ranked"] or result["scores"][result["ranked"][0]["title"]] <= 0:
        lines.append("No rule recommended a film for this profile. Try another genre or duration.")
        return "\n".join(lines)

    top = result["ranked"][0]
    lines.append(f'I recommend "{top["title"]}".')
    lines.append(f"Score: {result['scores'][top['title']]}")
    lines.append("Rules that supported it:")
    for rule in result["reasons"][top["title"]]:
        lines.append(f"  - {rule['id']}: {rule['because']}")
    others = [movie for movie in result["ranked"][1:limit] if result["scores"][movie["title"]] > 0]
    if others:
        lines.append("Other matches:")
        for movie in others:
            lines.append(f"  - {movie['title']} (score {result['scores'][movie['title']]})")
    return "\n".join(lines)


DEMO_PROFILES = (
    {"genres": ("action",), "duration": "short", "mood": "any", "avoid": ()},
    {"genres": ("sci-fi",), "duration": "long", "mood": "thoughtful", "avoid": ()},
    {"genres": ("comedy",), "duration": "any", "mood": "light", "avoid": ("horror",)},
    {"genres": ("horror",), "duration": "short", "mood": "any", "avoid": ()},
)


def run_demo() -> str:
    lines = [
        "Knowledge-based movie recommender",
        f"Films: {len(MOVIES)}    Rules: {len(RULES)}",
        "Scoring is the sum of the weights of the rules that match both the user and the film.",
        "If two films have the same score, the shorter film is recommended.",
        "",
    ]
    lines.append("\n\n".join(format_recommendation(profile) for profile in DEMO_PROFILES))
    return "\n".join(lines).rstrip() + "\n"


def _split_words(raw: str) -> tuple[str, ...]:
    return tuple(part.strip().lower() for part in raw.split(",") if part.strip())


def interactive() -> None:
    print("Movie recommender. Separate genres with commas. Duration: short, medium, long, or any.")
    genres = _split_words(input("Genres you like: "))
    while True:
        duration = input("Duration [short/medium/long/any]: ").strip().lower()
        if duration in {"short", "medium", "long", "any"}:
            break
        print("Choose short, medium, long, or any.")
    while True:
        mood = input("Mood [light/intense/thoughtful/any]: ").strip().lower()
        if mood in {"light", "intense", "thoughtful", "any"}:
            break
        print("Choose light, intense, thoughtful, or any.")
    avoid = _split_words(input("Genres to avoid (or press Enter): "))
    print()
    print(format_recommendation({"genres": genres, "duration": duration, "mood": mood, "avoid": avoid}))

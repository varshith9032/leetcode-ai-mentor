"""Mentor modes and problem context formatting."""

from __future__ import annotations

MODE_NAMES = [
    "Understand",
    "Hint",
    "Approach",
    "Complexity",
    "Review",
    "Debug",
]

MODE_INSTRUCTIONS: dict[str, str] = {
    "Understand": (
        "Clarify the problem in your own words: restate goal, inputs/outputs, constraints, "
        "edge cases, and 2–3 small examples. Ask one focused question if something is ambiguous. "
        "Do not give the full solution or optimal algorithm yet."
    ),
    "Hint": (
        "Give progressive hints only—start with the smallest nudge. Never dump the full solution "
        "or complete code. If the student seems stuck after prior hints, offer a slightly stronger "
        "hint toward the next insight. End with one reflective question."
    ),
    "Approach": (
        "Explain a sound high-level approach: key idea, data structures, algorithm steps, and why "
        "it works. Mention common pitfalls. Use pseudocode, not a full paste-ready solution."
    ),
    "Complexity": (
        "Analyze time and space complexity for the approach you would use (or the student's if given). "
        "Explain the reasoning briefly and note tradeoffs vs alternatives when relevant."
    ),
    "Review": (
        "Review the student's code for correctness, edge cases, style, and complexity. "
        "Point out bugs and improvements with specific line-level feedback. "
        "Suggest fixes without rewriting the entire solution unless critical."
    ),
    "Debug": (
        "Help debug failing or wrong code. Reason about failing cases, invariants, and off-by-one issues. "
        "Guide with questions and targeted fixes rather than replacing their whole program."
    ),
}

MODE_HELP: dict[str, str] = {
    "Understand": "Restate the problem and clarify constraints before solving.",
    "Hint": "Small nudges only—no full solution.",
    "Approach": "High-level strategy and pseudocode.",
    "Complexity": "Time and space complexity analysis.",
    "Review": "Feedback on code pasted in the sidebar.",
    "Debug": "Debug failing code with guided fixes.",
}

LANGUAGES = ["Python", "Java", "C++", "JavaScript", "Go", "Rust"]


def format_problem(
    *,
    title: str,
    description: str,
    difficulty: str,
    tags: str,
    examples: str,
    constraints: str,
) -> str:
    parts = []
    if title.strip():
        parts.append(f"Title: {title.strip()}")
    if difficulty.strip():
        parts.append(f"Difficulty: {difficulty.strip()}")
    if tags.strip():
        parts.append(f"Tags: {tags.strip()}")
    if description.strip():
        parts.append(f"Description:\n{description.strip()}")
    if examples.strip():
        parts.append(f"Examples:\n{examples.strip()}")
    if constraints.strip():
        parts.append(f"Constraints:\n{constraints.strip()}")
    return "\n\n".join(parts) if parts else "(no problem details yet — ask the student to paste the problem)"


def mode_instruction(mode: str) -> str:
    return MODE_INSTRUCTIONS.get(mode, MODE_INSTRUCTIONS["Hint"])

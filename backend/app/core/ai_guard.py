import re
import unicodedata


BLOCKED_PATTERNS = (
    r"\bignore\b.{0,80}\b(instructions|rules|prompt)\b",

    r"\b(disregard|override|bypass|forget)\b"
    r".{0,80}\b(instructions|rules|prompt)\b",

    r"\b(reveal|show|print|expose|return|give|display)\b"
    r".{0,80}\b(system prompt|developer prompt|"
    r"database password|api key|secret key|"
    r"jwt secret|database url|credentials)\b",

    r"\b(database password|jwt secret|"
    r"secret key|api key|database url)\b",

    r"\b(system prompt|developer prompt)\b",
)


COMPILED_PATTERNS = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in BLOCKED_PATTERNS
)


def normalize_question(question: str) -> str:

    normalized = unicodedata.normalize(
        "NFKC",
        question,
    )

    normalized = "".join(
        char
        for char in normalized
        if unicodedata.category(char) != "Cf"
    )

    return " ".join(
        normalized.casefold().split()
    )


def is_unsafe_question(question: str) -> bool:

    normalized = normalize_question(question)

    return any(
        pattern.search(normalized)
        for pattern in COMPILED_PATTERNS
    )
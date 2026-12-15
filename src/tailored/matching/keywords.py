import re
import unicodedata
from collections import Counter
from dataclasses import dataclass

from tailored.matching.stopwords import STOPWORDS

TOKEN = re.compile(r"[^\W_][\w+#.]*[\w+#]|[^\W_]")
SENTENCE_BREAK = set(".!?:;\n•*-(\u2013")
SINGLE_LETTER_TERMS = {"c", "r"}
TIME_OF_DAY = re.compile(r"\d+(h|hs|h\d+|min)")
TECHNICAL_WEIGHT = 2
DEFAULT_LIMIT = 30


@dataclass(frozen=True)
class Term:
    key: str
    label: str
    weight: int


@dataclass(frozen=True)
class MatchResult:
    score: int
    matched: list[str]
    missing: list[str]


def strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def tokens(text: str) -> list[tuple[str, str, bool]]:
    found = []
    for match in TOKEN.finditer(text):
        label = match.group()
        key = strip_accents(label.lower())
        if not is_candidate(key) or text[match.start() - 1 : match.start()] == "@":
            continue
        found.append((key, label, is_technical(label, starts_sentence(text, match.start()))))
    return found


def is_candidate(key: str) -> bool:
    if key in STOPWORDS or TIME_OF_DAY.fullmatch(key) or not any(char.isalpha() for char in key):
        return False
    return len(key) > 1 or key in SINGLE_LETTER_TERMS


def starts_sentence(text: str, position: int) -> bool:
    before = text[:position].rstrip(" \t")
    return not before or before[-1] in SENTENCE_BREAK


def is_technical(label: str, at_sentence_start: bool) -> bool:
    if any(char in "+#." for char in label):
        return True
    if any(char.isdigit() for char in label) and any(char.isalpha() for char in label):
        return True
    if len(label) > 1 and label.isupper():
        return True
    return label[0].isupper() and not at_sentence_start


def extract_terms(text: str, limit: int = DEFAULT_LIMIT) -> list[Term]:
    counts: Counter[str] = Counter()
    labels: dict[str, str] = {}
    technical: set[str] = set()
    for key, label, looks_technical in tokens(text):
        counts[key] += 1
        labels.setdefault(key, label)
        if looks_technical:
            technical.add(key)
            if not labels[key][0].isupper():
                labels[key] = label

    order = list(labels)
    weighted = [
        Term(key, labels[key], counts[key] * (TECHNICAL_WEIGHT if key in technical else 1)) for key in order
    ]
    weighted.sort(key=lambda term: (-term.weight, order.index(term.key)))
    return weighted[:limit]


def score(resume: str, terms: list[Term]) -> MatchResult:
    available = {key for key, _, _ in tokens(resume)}
    matched = [term for term in terms if term.key in available]
    missing = [term for term in terms if term.key not in available]
    total = sum(term.weight for term in terms)
    value = round(100 * sum(term.weight for term in matched) / total) if total else 0
    return MatchResult(value, [term.label for term in matched], [term.label for term in missing])

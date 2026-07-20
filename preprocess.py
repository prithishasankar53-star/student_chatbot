"""
preprocess.py
--------------
Advanced NLP text preprocessing utilities for the Student Assistance AI system.

Includes:
  - Tokenization (regex based)
  - Stopword removal
  - Light suffix stemming
  - Dictionary-based spell correction for common student & campus typos
  - Multi-entity extraction (Student ID, Course Code, Semester, Date)
"""

import re

# Vocabulary of key campus terms for simple spell correction / typo repair
CAMPUS_VOCAB = [
    "attendance", "exam", "exams", "examination", "timetable", "schedule",
    "fee", "fees", "tuition", "receipt", "payment", "library", "books",
    "borrow", "gpa", "cgpa", "sgpa", "grade", "grades", "result",
    "scholarship", "hostel", "mess", "canteen", "wifi", "internet",
    "professor", "faculty", "admission", "course", "syllabus",
    "transcript", "certificate", "placement", "internship", "holiday",
    "calendar", "profile", "department", "advisor"
]

STOPWORDS = {
    "a", "an", "the", "is", "am", "are", "was", "were", "be", "been", "being",
    "i", "you", "he", "she", "it", "we", "they", "me", "him", "her", "them",
    "my", "your", "his", "its", "our", "their", "this", "that", "these", "those",
    "do", "does", "did", "doing", "have", "has", "had", "having",
    "to", "of", "in", "on", "at", "for", "with", "about", "into", "through",
    "and", "or", "but", "if", "so", "as", "than", "too", "very",
    "can", "could", "will", "would", "shall", "should", "may", "might", "must",
    "please", "kindly", "tell", "show", "check", "get", "what", "where", "when", "how", "who"
}

SUFFIXES = ["ingly", "ingly", "ingly", "ing", "edly", "ed", "es", "ly", "s"]


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]


def correct_typos(word: str) -> str:
    """Correct small typos (1-2 edits) for recognized campus terms."""
    if len(word) <= 3 or word in STOPWORDS or word.isdigit():
        return word

    best_match = word
    min_dist = 3  # threshold

    for term in CAMPUS_VOCAB:
        if abs(len(word) - len(term)) > 2:
            continue
        dist = levenshtein_distance(word, term)
        if dist < min_dist:
            min_dist = dist
            best_match = term

    return best_match if min_dist <= 2 else word


def simple_stem(word: str) -> str:
    """Suffix stripper for token normalization."""
    for suf in SUFFIXES:
        if word.endswith(suf) and len(word) - len(suf) >= 3:
            return word[:-len(suf)]
    return word


def tokenize(text: str):
    """Lowercase and split into word tokens."""
    text = text.lower()
    tokens = re.findall(r"[a-z0-9']+", text)
    return tokens


def preprocess(text: str) -> str:
    """
    Full text preprocessing pipeline:
      1. Tokenize
      2. Correct typos against campus vocabulary
      3. Remove stopwords
      4. Stem remaining tokens
      5. Rejoin into clean string
    """
    tokens = tokenize(text)
    corrected = [correct_typos(tok) for tok in tokens]
    cleaned = [simple_stem(tok) for tok in corrected if tok not in STOPWORDS or tok in ["exam", "fee", "gpa"]]
    return " ".join(cleaned)


# Entity Extraction Patterns
STUDENT_ID_PATTERN = re.compile(r"\b[a-zA-Z]{2,4}\d{4,6}\b")
COURSE_CODE_PATTERN = re.compile(r"\b[a-zA-Z]{2,4}-?\d{3}\b")
SEMESTER_PATTERN = re.compile(r"\b(sem(ester)?\s*[1-8]|1st|2nd|3rd|[4-8]th\s*sem(ester)?)\b", re.IGNORECASE)
DATE_PATTERN = re.compile(
    r"\b(\d{1,2}(st|nd|rd|th)?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
    r"|\d{1,2}/\d{1,2}/\d{2,4})\b",
    re.IGNORECASE,
)


def extract_entities(text: str) -> dict:
    """
    Extract key campus entities from raw input:
      - student_id: e.g. CS202401, EC202305
      - course_code: e.g. CS101, MATH201, EC301
      - semester: e.g. 4th semester, sem 2
      - date: e.g. 15th May
    """
    entities = {}
    id_match = STUDENT_ID_PATTERN.search(text)
    if id_match:
        entities["student_id"] = id_match.group(0).upper()

    course_match = COURSE_CODE_PATTERN.search(text)
    if course_match:
        entities["course_code"] = course_match.group(0).upper()

    sem_match = SEMESTER_PATTERN.search(text)
    if sem_match:
        entities["semester"] = sem_match.group(0)

    date_match = DATE_PATTERN.search(text)
    if date_match:
        entities["date"] = date_match.group(0)

    return entities


if __name__ == "__main__":
    sample = "Check my attendence and exm timetable for CS101. My ID is CS202401!"
    print("Tokens:", tokenize(sample))
    print("Preprocessed:", preprocess(sample))
    print("Entities:", extract_entities(sample))

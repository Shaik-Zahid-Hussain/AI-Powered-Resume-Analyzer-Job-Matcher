import math
import re
from collections import Counter


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "in", "is", "it", "of", "on", "or", "our", "that", "the", "this",
    "to", "with", "you", "your", "we", "will", "work", "role", "team",
    "applications", "backed", "build", "candidate", "clear", "cross-functional",
    "data-driven", "databases", "delivery", "deploy", "driven", "features",
    "hiring", "ideal", "maintain", "pipelines", "reporting", "responsibilities",
    "services", "web", "workflows",
}

SKILL_TERMS = {
    "python", "java", "javascript", "typescript", "react", "node", "flask",
    "django", "sql", "postgresql", "mysql", "mongodb", "aws", "azure", "gcp",
    "docker", "kubernetes", "linux", "git", "api", "rest", "graphql",
    "machine learning", "data analysis", "pandas", "numpy", "scikit learn",
    "nlp", "spacy", "excel", "power bi", "tableau", "communication",
    "leadership", "project management", "agile", "scrum",
}


def normalize_text(text):
    """Return lowercase text with compact whitespace and readable punctuation."""
    if not text:
        return ""
    text = text.lower().replace("\u2013", "-").replace("\u2014", "-")
    text = re.sub(r"[^a-z0-9+#.\-\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def tokenize(text):
    normalized = normalize_text(text)
    return [
        cleaned
        for token in re.findall(r"[a-z0-9+#.]+(?:-[a-z0-9+#.]+)?", normalized)
        if (cleaned := token.strip(".-")) and len(cleaned) > 1 and cleaned not in STOP_WORDS
    ]


def extract_keywords(text, limit=30):
    normalized = normalize_text(text)
    tokens = tokenize(normalized)
    token_counts = Counter(tokens)

    phrases = []
    for phrase in SKILL_TERMS:
        if phrase in normalized:
            phrases.append((phrase, 3 + normalized.count(phrase)))

    combined = Counter(dict(phrases))
    combined.update(token_counts)
    return [word for word, _count in combined.most_common(limit)]


def cosine_similarity(left_tokens, right_tokens):
    left = Counter(left_tokens)
    right = Counter(right_tokens)
    shared = set(left) & set(right)
    numerator = sum(left[token] * right[token] for token in shared)
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    if not left_norm or not right_norm:
        return 0.0
    return numerator / (left_norm * right_norm)


def analyze_match(resume_text, job_description):
    resume_tokens = tokenize(resume_text)
    job_tokens = tokenize(job_description)
    job_keywords = extract_keywords(job_description)
    resume_normalized = normalize_text(resume_text)

    missing = [
        keyword
        for keyword in job_keywords
        if keyword not in resume_normalized and keyword not in resume_tokens
    ]
    matched = [
        keyword
        for keyword in job_keywords
        if keyword in resume_normalized or keyword in resume_tokens
    ]

    cosine_score = cosine_similarity(resume_tokens, job_tokens)
    coverage_score = len(matched) / len(job_keywords) if job_keywords else 0
    score = round(((cosine_score * 0.55) + (coverage_score * 0.45)) * 100)

    suggestions = build_suggestions(missing, matched, score)
    return {
        "score": max(0, min(score, 100)),
        "matched_skills": matched[:15],
        "missing_skills": missing[:15],
        "suggestions": suggestions,
    }


def build_suggestions(missing, matched, score):
    suggestions = []
    if missing:
        suggestions.append(
            "Add evidence for these job keywords where truthful: "
            + ", ".join(missing[:6])
            + "."
        )
    if len(matched) < 5:
        suggestions.append("Use more role-specific skills and tools from the job description.")
    if score < 60:
        suggestions.append("Rewrite the summary and project bullets to mirror the target role.")
    suggestions.append("Include measurable outcomes such as percentages, revenue, time saved, or scale.")
    return suggestions

from __future__ import annotations

import re
from collections import Counter


POSITIVE_WORDS = {
    "agree", "approved", "clear", "confident", "done", "excellent", "good", "great",
    "improve", "progress", "resolved", "success", "support", "win", "positive",
}
NEGATIVE_WORDS = {
    "blocked", "concern", "delay", "issue", "missed", "problem", "risk", "stuck",
    "unclear", "urgent", "negative", "fail", "failure", "dependency", "escalate",
}
STOPWORDS = {
    "about", "after", "again", "also", "and", "are", "because", "been", "before",
    "being", "between", "but", "can", "could", "for", "from", "have", "into",
    "meeting", "next", "our", "that", "the", "their", "there", "this", "was",
    "will", "with", "would", "you", "your", "they", "them", "were", "what",
}


def tokenize(text: str) -> list[str]:
    return re.findall(r"[A-Za-z][A-Za-z'-]{2,}", text.lower())


def estimate_sentiment(text: str) -> dict:
    words = tokenize(text)
    if not words:
        return {"label": "Neutral", "confidence": 0.5, "positive": 0, "negative": 0}

    counts = Counter(words)
    positive = sum(counts[word] for word in POSITIVE_WORDS)
    negative = sum(counts[word] for word in NEGATIVE_WORDS)
    total_signal = positive + negative

    if total_signal == 0:
        return {"label": "Neutral", "confidence": 0.55, "positive": 0, "negative": 0}

    score = (positive - negative) / total_signal
    if score > 0.18:
        label = "Positive"
    elif score < -0.18:
        label = "Negative"
    else:
        label = "Neutral"

    confidence = min(0.95, 0.55 + abs(score) * 0.4)
    return {
        "label": label,
        "confidence": round(confidence, 2),
        "positive": positive,
        "negative": negative,
    }


def extract_keywords(text: str, limit: int = 20) -> list[dict]:
    words = [word for word in tokenize(text) if word not in STOPWORDS]
    counts = Counter(words)
    return [{"keyword": word, "count": count} for word, count in counts.most_common(limit)]


def estimate_speakers(text: str) -> int:
    explicit = set(re.findall(r"(?im)^\s*(speaker\s*\d+|[A-Z][a-z]+(?:\s[A-Z][a-z]+)?)\s*:", text))
    if explicit:
        return min(max(len(explicit), 1), 12)
    return 1

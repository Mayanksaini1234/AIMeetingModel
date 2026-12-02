from __future__ import annotations

import json
import os
import re
from typing import Any

from google import genai
from google.genai import errors
import streamlit as st
from dotenv import load_dotenv

from utils.sentiment import estimate_sentiment, extract_keywords, estimate_speakers


load_dotenv()


DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
FALLBACK_GEMINI_MODELS = ("gemini-2.0-flash", "gemini-2.5-flash-lite")


INSIGHT_SCHEMA = {
    "executive_summary": "Concise executive summary",
    "key_discussion_points": ["Point"],
    "decisions_taken": [{"decision": "Decision", "importance": "High/Medium/Low"}],
    "action_items": [{"task": "Task", "owner": "Person or Speaker", "deadline": "Date or TBD", "status": "Open"}],
    "risks": ["Risk"],
    "blockers": ["Blocker"],
    "questions_raised": ["Question"],
    "pending_tasks": ["Task"],
    "suggestions": ["Suggestion"],
    "overall_sentiment": {"label": "Positive/Neutral/Negative", "confidence": 0.0},
    "keywords": ["keyword"],
    "meeting_timeline": [{"time": "00:00 or section", "event": "Event"}],
    "speaker_tasks": [{"speaker": "Speaker 1", "tasks": ["Task"]}],
    "follow_up_email": {"subject": "Subject", "body": "Email body"},
}


def initialize_session_state() -> None:
    defaults = {
        "transcript": "",
        "transcript_name": "",
        "insights": None,
        "stats": {},
        "keywords": [],
        "sentiment": {"label": "Neutral", "confidence": 0.55},
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def model_name() -> str:
    return os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)


def has_api_key() -> bool:
    return bool(os.getenv("GEMINI_API_KEY"))


def configure_gemini() -> None:
    get_gemini_client()


def get_gemini_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured in .env")
    return genai.Client(api_key=api_key)


def _candidate_model_names() -> list[str]:
    configured_model = model_name()
    candidates = [configured_model, DEFAULT_GEMINI_MODEL, *FALLBACK_GEMINI_MODELS]
    return list(dict.fromkeys(candidates))


def _is_model_not_found(exc: Exception) -> bool:
    status_code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
    return status_code == 404 or "NOT_FOUND" in str(exc)


def _generate_content(client: genai.Client, contents: str) -> Any:
    model_errors = []
    for candidate in _candidate_model_names():
        try:
            return client.models.generate_content(model=candidate, contents=contents)
        except errors.ClientError as exc:
            if not _is_model_not_found(exc):
                raise
            model_errors.append(f"{candidate}: {exc}")
    raise RuntimeError("None of the configured Gemini models are available. " + " | ".join(model_errors))


def _json_from_text(text: str) -> dict[str, Any]:
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, flags=re.S)
    candidate = fenced.group(1) if fenced else text
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("Gemini did not return JSON.")
    return json.loads(candidate[start : end + 1])


def _fallback_insights(transcript: str) -> dict[str, Any]:
    sentiment = estimate_sentiment(transcript)
    keywords = extract_keywords(transcript, 20)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", transcript) if s.strip()]
    decision_sentences = [s for s in sentences if re.search(r"\b(decided|approved|agreed|decision|finalized)\b", s, re.I)]
    risk_sentences = [s for s in sentences if re.search(r"\b(risk|blocker|blocked|issue|delay|dependency)\b", s, re.I)]
    action_sentences = [s for s in sentences if re.search(r"\b(action|todo|follow up|will|owner|deadline|assign)\b", s, re.I)]

    actions = []
    for index, sentence in enumerate(action_sentences[:8], start=1):
        owner_match = re.search(r"(?i)\b(?:owner|assigned to|by)\s*[:\-]?\s*([A-Z][A-Za-z ]{1,30})", sentence)
        deadline_match = re.search(r"(?i)\b(?:by|before|deadline)\s+([A-Za-z]+\s+\d{1,2}|\d{1,2}/\d{1,2}/\d{2,4}|next\s+\w+)", sentence)
        actions.append(
            {
                "task": sentence[:180],
                "owner": owner_match.group(1).strip() if owner_match else f"Speaker {index}",
                "deadline": deadline_match.group(1) if deadline_match else "TBD",
                "status": "Open",
            }
        )

    top_words = [item["keyword"] for item in keywords[:10]]
    return {
        "executive_summary": " ".join(sentences[:3]) if sentences else "No transcript content was available for summary generation.",
        "key_discussion_points": sentences[:6] or ["Transcript uploaded and ready for analysis."],
        "decisions_taken": [{"decision": s[:180], "importance": "Medium"} for s in decision_sentences[:6]],
        "action_items": actions,
        "risks": risk_sentences[:6],
        "blockers": [s for s in risk_sentences if re.search(r"block|dependency|stuck", s, re.I)][:5],
        "questions_raised": [s for s in sentences if "?" in s][:6],
        "pending_tasks": [a["task"] for a in actions[:6]],
        "suggestions": ["Confirm owners and due dates for every open task.", "Share the generated follow-up email with attendees."],
        "overall_sentiment": sentiment,
        "keywords": top_words,
        "meeting_timeline": [{"time": f"{i * 5:02d}:00", "event": s[:90]} for i, s in enumerate(sentences[:6])],
        "speaker_tasks": [{"speaker": action["owner"], "tasks": [action["task"]]} for action in actions],
        "follow_up_email": {
            "subject": "Follow-up: Meeting Summary and Action Items",
            "body": build_follow_up_email(actions, "Please review the summary and confirm the open action items."),
        },
    }


def build_follow_up_email(action_items: list[dict], summary: str) -> str:
    lines = [
        "Hi team,",
        "",
        "Thank you for the productive discussion. Here is a concise summary of the meeting:",
        "",
        summary,
        "",
        "Action items:",
    ]
    if action_items:
        for item in action_items:
            lines.append(f"- {item.get('task', 'Task')} | Owner: {item.get('owner', 'TBD')} | Deadline: {item.get('deadline', 'TBD')}")
    else:
        lines.append("- No explicit action items were identified.")
    lines.extend(["", "Please reply with any corrections or missing context.", "", "Best regards,"])
    return "\n".join(lines)


@st.cache_data(show_spinner=False, ttl=3600)
def generate_insights_cached(transcript: str) -> dict[str, Any]:
    if not transcript.strip():
        raise ValueError("Transcript is empty.")
    if not has_api_key():
        return _fallback_insights(transcript)

    client = get_gemini_client()
    prompt = f"""
    You are an expert meeting analyst. Analyze the transcript and return strict JSON only.
    Use this schema:
    {json.dumps(INSIGHT_SCHEMA, indent=2)}

    Requirements:
    - Identify speakers as Speaker 1, Speaker 2, etc. if names are unclear.
    - Extract actionable tasks with owners and deadlines.
    - Keep summaries concise and executive-ready.
    - Return valid JSON with no markdown.

    Transcript:
    {transcript[:120000]}
    """
    response = _generate_content(client, prompt)
    data = _json_from_text(response.text)
    if "follow_up_email" not in data or not data["follow_up_email"].get("body"):
        data["follow_up_email"] = {
            "subject": "Follow-up: Meeting Summary and Action Items",
            "body": build_follow_up_email(data.get("action_items", []), data.get("executive_summary", "")),
        }
    return data


@st.cache_data(show_spinner=False, ttl=1800)
def answer_question_cached(transcript: str, question: str) -> str:
    if not transcript.strip():
        return "Please upload or paste a meeting transcript first."
    if not question.strip():
        return "Ask a question about the meeting."
    if not has_api_key():
        fallback = _fallback_insights(transcript)
        compact = json.dumps(fallback, indent=2)
        return (
            "Demo answer based on local extraction because GEMINI_API_KEY is not set.\n\n"
            f"Relevant extracted context:\n{compact[:1800]}"
        )

    client = get_gemini_client()
    response = _generate_content(
        client,
        f"Answer the question using only this meeting transcript. Be concise and cite the relevant owner/deadline if present.\n\nTranscript:\n{transcript[:120000]}\n\nQuestion: {question}",
    )
    return response.text


def compute_stats(transcript: str, duration_seconds: int | None, insights: dict | None = None) -> dict:
    words = re.findall(r"\b\w+\b", transcript)
    word_count = len(words)
    reading_time = max(1, round(word_count / 220)) if word_count else 0
    action_count = len((insights or {}).get("action_items", []))
    decision_count = len((insights or {}).get("decisions_taken", []))
    return {
        "duration": _format_duration(duration_seconds),
        "word_count": word_count,
        "reading_time": f"{reading_time} min",
        "speakers": estimate_speakers(transcript),
        "action_items": action_count,
        "decisions": decision_count,
    }


def _format_duration(duration_seconds: int | None) -> str:
    if not duration_seconds:
        return "N/A"
    minutes, seconds = divmod(int(duration_seconds), 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m {seconds}s"

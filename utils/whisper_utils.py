from __future__ import annotations

import os
import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader


load_dotenv()


@st.cache_resource(show_spinner=False)
def load_whisper_model():
    import whisper

    model_size = os.getenv("WHISPER_MODEL", "base")
    return whisper.load_model(model_size)


def transcribe_audio(uploaded_file) -> tuple[str, int | None]:
    suffix = Path(uploaded_file.name).suffix.lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_file.write(uploaded_file.getbuffer())
        temp_path = temp_file.name

    try:
        model = load_whisper_model()
        result = model.transcribe(temp_path, fp16=False)
        transcript = result.get("text", "").strip()
        duration = None
        segments = result.get("segments") or []
        if segments:
            duration = int(max(segment.get("end", 0) for segment in segments))
        return transcript, duration
    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass


def extract_text_from_upload(uploaded_file) -> str:
    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix == ".txt":
        return uploaded_file.getvalue().decode("utf-8", errors="replace")
    if suffix == ".pdf":
        reader = PdfReader(uploaded_file)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages).strip()
    raise ValueError("Unsupported transcript format. Please upload a TXT or PDF file.")

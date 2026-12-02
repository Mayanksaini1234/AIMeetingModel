from __future__ import annotations

import os
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.gemini_utils import compute_stats, generate_insights_cached, initialize_session_state
from utils.pdf_generator import generate_pdf_report
from utils.sentiment import estimate_sentiment, extract_keywords
from utils.ui import inject_global_css
from utils.whisper_utils import extract_text_from_upload, transcribe_audio


st.set_page_config(page_title="Upload | AI Meeting Insights", page_icon="Upload", layout="wide")
initialize_session_state()
inject_global_css()

Path("uploads").mkdir(exist_ok=True)
Path("reports").mkdir(exist_ok=True)

st.title("Upload Meeting")
st.caption("Upload a recording or transcript, review the extracted text, then generate meeting intelligence.")

uploaded = st.file_uploader("Upload MP3, WAV, TXT, or PDF", type=["mp3", "wav", "txt", "pdf"])
duration_seconds = None

if uploaded:
    suffix = Path(uploaded.name).suffix.lower()
    st.progress(100, text=f"{uploaded.name} uploaded")
    save_path = Path("uploads") / uploaded.name
    save_path.write_bytes(uploaded.getbuffer())

    try:
        if suffix in {".mp3", ".wav"}:
            with st.spinner("Transcribing audio with Whisper. First run can take a little while while the model loads."):
                transcript, duration_seconds = transcribe_audio(uploaded)
        else:
            transcript = extract_text_from_upload(uploaded)
        st.session_state.transcript = transcript
        st.session_state.transcript_name = uploaded.name
        st.session_state.stats = compute_stats(transcript, duration_seconds)
        st.session_state.sentiment = estimate_sentiment(transcript)
        st.session_state.keywords = extract_keywords(transcript, 20)
        st.success("Transcript is ready.")
    except Exception as exc:
        st.error(f"Could not process file: {exc}")

manual = st.text_area("Or paste a transcript", height=160, placeholder="Paste meeting notes or transcript here...")
if st.button("Use pasted transcript", type="secondary", disabled=not manual.strip()):
    st.session_state.transcript = manual.strip()
    st.session_state.transcript_name = "Pasted transcript"
    st.session_state.stats = compute_stats(manual.strip(), None)
    st.session_state.sentiment = estimate_sentiment(manual.strip())
    st.session_state.keywords = extract_keywords(manual.strip(), 20)
    st.success("Pasted transcript loaded.")

transcript = st.session_state.get("transcript", "")
if transcript:
    st.subheader("Transcript Viewer")
    search = st.text_input("Search transcript", placeholder="Search for deadline, blocker, API integration...")
    visible_text = transcript
    if search:
        lines = [line for line in transcript.splitlines() if search.lower() in line.lower()]
        visible_text = "\n".join(lines) or "No matching lines found."
    st.markdown(f"<div class='transcript-box'>{escape(visible_text)}</div>", unsafe_allow_html=True)
    col_1, col_2, col_3 = st.columns([1, 1, 2])
    with col_1:
        st.download_button("Download transcript", transcript, file_name="meeting_transcript.txt", mime="text/plain")
    with col_2:
        st.caption("Use your browser selection to copy the transcript.")

    st.divider()
    if st.button("Generate Insights", type="primary"):
        with st.spinner("Gemini is analyzing the meeting and building structured insights..."):
            try:
                insights = generate_insights_cached(transcript)
                st.session_state.insights = insights
                st.session_state.stats = compute_stats(transcript, duration_seconds, insights)
                st.session_state.sentiment = insights.get("overall_sentiment") or st.session_state.sentiment
                st.success("Insights generated successfully.")
            except Exception as exc:
                st.error(f"AI analysis failed: {exc}")

if st.session_state.get("insights"):
    insights = st.session_state.insights
    st.subheader("AI Insights")
    tabs = st.tabs(["Summary", "Actions", "Risks", "Email", "Export"])
    with tabs[0]:
        st.write(insights.get("executive_summary", ""))
        st.markdown("#### Key Discussion Points")
        for point in insights.get("key_discussion_points", []):
            st.markdown(f"- {point}")
    with tabs[1]:
        action_items = insights.get("action_items", [])
        st.dataframe(pd.DataFrame(action_items), use_container_width=True, hide_index=True)
        st.markdown("#### Decisions")
        for decision in insights.get("decisions_taken", []):
            if isinstance(decision, dict):
                st.markdown(f"- **{decision.get('importance', 'Medium')}**: {decision.get('decision', '')}")
            else:
                st.markdown(f"- {decision}")
    with tabs[2]:
        st.markdown("#### Risks")
        for item in insights.get("risks", []):
            st.markdown(f"- {item}")
        st.markdown("#### Blockers")
        for item in insights.get("blockers", []):
            st.markdown(f"- {item}")
    with tabs[3]:
        email = insights.get("follow_up_email", {})
        st.text_input("Subject", value=email.get("subject", ""), disabled=True)
        st.text_area("Email", value=email.get("body", ""), height=260)
        st.download_button("Download email draft", email.get("body", ""), file_name="follow_up_email.txt", mime="text/plain")
    with tabs[4]:
        pdf_bytes = generate_pdf_report(insights, st.session_state.stats, st.session_state.transcript_name)
        st.download_button("Download PDF Report", pdf_bytes, file_name="meeting_insights_report.pdf", mime="application/pdf")

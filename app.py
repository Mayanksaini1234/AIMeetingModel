from __future__ import annotations

import streamlit as st

from utils.gemini_utils import initialize_session_state
from utils.ui import inject_global_css


st.set_page_config(
    page_title="AI Meeting Insights Generator",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_css() -> None:
    st.markdown(
        """
        <style>
            :root {
                --brand: #2563eb;
                --brand-2: #14b8a6;
                --ink: #0f172a;
                --muted: #64748b;
                --surface: rgba(255,255,255,.82);
                --line: rgba(148,163,184,.24);
            }
            .main .block-container { padding-top: 2rem; max-width: 1180px; }
            [data-testid="stSidebar"] { border-right: 1px solid var(--line); }
            .hero {
                border: 1px solid var(--line);
                border-radius: 8px;
                padding: 2.4rem;
                background:
                    linear-gradient(135deg, rgba(37,99,235,.12), rgba(20,184,166,.10)),
                    var(--surface);
            }
            .hero h1 { font-size: clamp(2.1rem, 4vw, 4rem); line-height: 1.02; margin: 0 0 1rem; letter-spacing: 0; }
            .hero p { color: var(--muted); font-size: 1.05rem; max-width: 760px; }
            .feature-card, .metric-card {
                border: 1px solid var(--line);
                border-radius: 8px;
                padding: 1rem;
                background: rgba(255,255,255,.68);
                min-height: 122px;
            }
            .feature-card h3 { margin: 0 0 .4rem; font-size: 1.02rem; }
            .feature-card p { color: var(--muted); margin: 0; font-size: .93rem; }
            .metric-card strong { display:block; font-size: 1.55rem; margin-top: .35rem; }
            .metric-card span { color: var(--muted); font-size: .88rem; }
            .transcript-box {
                border: 1px solid var(--line);
                border-radius: 8px;
                padding: 1rem;
                max-height: 420px;
                overflow-y: auto;
                white-space: pre-wrap;
                line-height: 1.55;
                background: rgba(15,23,42,.035);
            }
            .pill {
                display:inline-block;
                border: 1px solid var(--line);
                border-radius: 999px;
                padding: .32rem .68rem;
                margin: .18rem .25rem .18rem 0;
                font-size: .88rem;
                background: rgba(37,99,235,.08);
            }
            .section-title { margin-top: .5rem; }
            @media (prefers-color-scheme: dark) {
                .hero, .feature-card, .metric-card { background: rgba(15,23,42,.55); }
                .transcript-box { background: rgba(255,255,255,.04); }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def sidebar() -> None:
    st.sidebar.markdown("## AI Meeting Insights")
    st.sidebar.caption("Turn raw meetings into decisions, owners, follow-ups, and searchable context.")
    st.sidebar.divider()
    st.sidebar.page_link("app.py", label="Home", icon=":material/home:")
    st.sidebar.page_link("pages/Upload.py", label="Upload", icon=":material/upload_file:")
    st.sidebar.page_link("pages/Dashboard.py", label="Dashboard", icon=":material/monitoring:")
    st.sidebar.page_link("pages/Chat.py", label="Chat", icon=":material/chat:")
    st.sidebar.divider()
    st.sidebar.info("Set GEMINI_API_KEY in .env for live AI responses. Whisper runs locally for audio transcription.")


def feature_card(title: str, body: str) -> None:
    st.markdown(f"<div class='feature-card'><h3>{title}</h3><p>{body}</p></div>", unsafe_allow_html=True)


initialize_session_state()
inject_global_css()
inject_css()
sidebar()

st.markdown(
    """
    <section class="hero">
        <h1>AI Meeting Insights Generator</h1>
        <p>
            Upload a recording or transcript and generate executive summaries, decisions,
            action items, risks, sentiment, keyword analytics, follow-up emails, and a
            professional PDF report.
        </p>
    </section>
    """,
    unsafe_allow_html=True,
)

st.write("")
col_a, col_b, col_c = st.columns(3)
with col_a:
    feature_card("Audio and Transcript Intake", "Supports MP3, WAV, TXT, and PDF inputs with local Whisper transcription for recordings.")
with col_b:
    feature_card("Structured AI Analysis", "Gemini extracts summaries, decisions, owners, deadlines, risks, blockers, and pending questions.")
with col_c:
    feature_card("Executive Reporting", "Interactive charts, meeting statistics, follow-up email generation, and PDF export.")

st.write("")
left, right = st.columns([1.15, .85], gap="large")
with left:
    st.subheader("Built For Interview Demos")
    st.write(
        "The app is organized like a production Streamlit product: modular utilities, "
        "cached model loading, resilient error handling, and useful fallback analysis "
        "when API credentials are not available."
    )
    st.page_link("pages/Upload.py", label="Start with an upload", icon=":material/arrow_forward:")
with right:
    st.subheader("Insight Outputs")
    for item in ["Executive summary", "Decision log", "Action owners", "Sentiment gauge", "Keyword trends", "Follow-up email", "PDF report", "Meeting Q&A"]:
        st.markdown(f"<span class='pill'>{item}</span>", unsafe_allow_html=True)

from __future__ import annotations

import streamlit as st

from utils.charts import action_decision_pie, keyword_bar_chart, sentiment_gauge, timeline_chart
from utils.gemini_utils import initialize_session_state
from utils.ui import inject_global_css


st.set_page_config(page_title="Dashboard | AI Meeting Insights", page_icon="Dashboard", layout="wide")
initialize_session_state()
inject_global_css()

st.title("Meeting Dashboard")
st.caption("Visual analytics for the currently loaded meeting.")

if not st.session_state.get("transcript"):
    st.info("Upload a transcript or recording first.")
    st.page_link("pages/Upload.py", label="Go to Upload", icon=":material/upload_file:")
    st.stop()

stats = st.session_state.get("stats", {})
cols = st.columns(6)
metrics = [
    ("Duration", stats.get("duration", "N/A")),
    ("Words Spoken", stats.get("word_count", 0)),
    ("Reading Time", stats.get("reading_time", "N/A")),
    ("Speakers", stats.get("speakers", 1)),
    ("Action Items", stats.get("action_items", 0)),
    ("Decisions", stats.get("decisions", 0)),
]
for col, (label, value) in zip(cols, metrics):
    with col:
        st.metric(label, value)

insights = st.session_state.get("insights") or {}
sentiment = st.session_state.get("sentiment", {"label": "Neutral", "confidence": .55})
keywords = st.session_state.get("keywords", [])
if insights.get("keywords"):
    keywords = [{"keyword": word, "count": 1} for word in insights["keywords"]]

left, right = st.columns([.9, 1.1], gap="large")
with left:
    st.subheader("Sentiment")
    st.plotly_chart(sentiment_gauge(sentiment.get("label", "Neutral"), float(sentiment.get("confidence", .55))), use_container_width=True)
    st.subheader("Work Breakdown")
    st.plotly_chart(
        action_decision_pie(
            len(insights.get("action_items", [])),
            len(insights.get("decisions_taken", [])),
            len(insights.get("risks", [])),
        ),
        use_container_width=True,
    )

with right:
    st.subheader("Top Keywords")
    st.plotly_chart(keyword_bar_chart(keywords), use_container_width=True)

st.subheader("Meeting Timeline")
st.plotly_chart(timeline_chart(insights.get("meeting_timeline", [])), use_container_width=True)

with st.expander("Speaker Tasks", expanded=True):
    speaker_tasks = insights.get("speaker_tasks", [])
    if speaker_tasks:
        for item in speaker_tasks:
            st.markdown(f"**{item.get('speaker', 'Speaker')}**")
            for task in item.get("tasks", []):
                st.markdown(f"- {task}")
    else:
        st.write("Generate insights to populate speaker-level tasks.")

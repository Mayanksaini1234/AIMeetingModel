from __future__ import annotations

import streamlit as st

from utils.gemini_utils import answer_question_cached, initialize_session_state
from utils.ui import inject_global_css


st.set_page_config(page_title="Chat | AI Meeting Insights", page_icon="Chat", layout="wide")
initialize_session_state()
inject_global_css()

st.title("Chat With Meeting")
st.caption("Ask deadline, owner, blocker, and decision questions using the transcript as context.")

if not st.session_state.get("transcript"):
    st.info("Upload a transcript or recording first.")
    st.page_link("pages/Upload.py", label="Go to Upload", icon=":material/upload_file:")
    st.stop()

for message in st.session_state.setdefault("chat_messages", []):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask about the meeting...")
if prompt:
    st.session_state.chat_messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching the meeting context..."):
            try:
                answer = answer_question_cached(st.session_state.transcript, prompt)
            except Exception as exc:
                answer = f"I could not answer from the meeting context: {exc}"
            st.markdown(answer)
    st.session_state.chat_messages.append({"role": "assistant", "content": answer})

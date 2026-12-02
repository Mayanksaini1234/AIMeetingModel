from __future__ import annotations


import streamlit as st


def inject_global_css() -> None:
    st.markdown(
        """
        <style>
            .main .block-container { padding-top: 2rem; max-width: 1180px; }
            .transcript-box {
                border: 1px solid rgba(148,163,184,.24);
                border-radius: 8px;
                padding: 1rem;
                max-height: 420px;
                overflow-y: auto;
                white-space: pre-wrap;
                line-height: 1.55;
                background: rgba(15,23,42,.035);
            }
            div[data-testid="stMetric"] {
                border: 1px solid rgba(148,163,184,.24);
                border-radius: 8px;
                padding: .85rem 1rem;
                background: rgba(255,255,255,.58);
            }
            @media (prefers-color-scheme: dark) {
                .transcript-box { background: rgba(255,255,255,.04); }
                div[data-testid="stMetric"] { background: rgba(15,23,42,.50); }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px


def sentiment_gauge(label: str, confidence: float) -> go.Figure:
    color = {"Positive": "#16a34a", "Neutral": "#2563eb", "Negative": "#dc2626"}.get(label, "#2563eb")
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=round(confidence * 100),
            number={"suffix": "%"},
            title={"text": f"{label} confidence"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": color},
                "steps": [
                    {"range": [0, 40], "color": "rgba(220,38,38,.18)"},
                    {"range": [40, 70], "color": "rgba(37,99,235,.16)"},
                    {"range": [70, 100], "color": "rgba(22,163,74,.16)"},
                ],
            },
        )
    )
    fig.update_layout(height=280, margin=dict(l=20, r=20, t=50, b=10))
    return fig


def keyword_bar_chart(keywords: list[dict]) -> go.Figure:
    df = pd.DataFrame(keywords)
    if df.empty:
        df = pd.DataFrame([{"keyword": "No keywords", "count": 0}])
    fig = px.bar(df.sort_values("count"), x="count", y="keyword", orientation="h", color="count", color_continuous_scale="Teal")
    fig.update_layout(height=430, margin=dict(l=20, r=20, t=20, b=20), coloraxis_showscale=False)
    return fig


def action_decision_pie(action_count: int, decision_count: int, risk_count: int) -> go.Figure:
    fig = go.Figure(
        data=[
            go.Pie(
                labels=["Action Items", "Decisions", "Risks"],
                values=[action_count, decision_count, risk_count],
                hole=.55,
                marker={"colors": ["#2563eb", "#14b8a6", "#f97316"]},
            )
        ]
    )
    fig.update_layout(height=310, margin=dict(l=10, r=10, t=20, b=10), showlegend=True)
    return fig


def timeline_chart(timeline: list[dict]) -> go.Figure:
    if not timeline:
        timeline = [{"time": "00:00", "event": "Meeting uploaded"}]
    df = pd.DataFrame(timeline)
    df["order"] = range(len(df))
    fig = px.scatter(df, x="order", y=[1] * len(df), text="event", hover_data=["time"])
    fig.update_traces(marker=dict(size=14, color="#2563eb"), textposition="top center")
    fig.update_yaxes(visible=False)
    fig.update_xaxes(title=None, showticklabels=False)
    fig.update_layout(height=260, margin=dict(l=20, r=20, t=40, b=20))
    return fig

from __future__ import annotations

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

GREEN = "#238B65"
FOREST = "#174C3C"
PEACH = "#E99B62"
YELLOW = "#F4D77B"
SAGE = "#DDEBE1"
MUTED = "#7B857E"


def donut_chart(values: list[float], labels: list[str], title: str = "") -> go.Figure:
    colors = [GREEN, PEACH, YELLOW]
    fig = go.Figure(go.Pie(
        values=values, labels=labels, hole=0.72, sort=False,
        marker={"colors": colors, "line": {"color": "#FFFFFF", "width": 4}},
        textinfo="none", hovertemplate="%{label}: %{value:.0f}g<extra></extra>",
    ))
    fig.update_layout(
        title=title, showlegend=True, legend={"orientation": "h", "y": -0.15, "x": 0.5, "xanchor": "center"},
        margin={"l": 8, "r": 8, "t": 12, "b": 12}, height=240,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif", "color": "#202923", "size": 12},
    )
    return fig


def weekly_chart(rows: list[dict], goal: int = 2000) -> go.Figure:
    frame = pd.DataFrame(rows)
    if frame.empty:
        frame = pd.DataFrame({"day": [], "calories": []})
    frame["label"] = pd.to_datetime(frame["day"]).dt.strftime("%a") if not frame.empty else []
    fig = px.area(frame, x="label", y="calories")
    fig.update_traces(line={"color": GREEN, "width": 3}, fillcolor="rgba(35,139,101,0.12)", hovertemplate="%{y:.0f} kcal<extra></extra>")
    fig.add_hline(y=goal, line_dash="dot", line_color=PEACH, annotation_text="Daily goal", annotation_position="top left")
    fig.update_layout(
        showlegend=False, margin={"l": 8, "r": 8, "t": 15, "b": 0}, height=250,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis={"showgrid": False, "title": None}, yaxis={"gridcolor": "#E9EDE7", "title": None},
        font={"family": "Inter, sans-serif", "color": MUTED, "size": 11},
    )
    return fig

"""Interactive Plotly chart builders with cohesive dark-slate analytics styling."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

TEMPLATE = "plotly_dark"
COLORS = [
    "#6366F1",  # Indigo
    "#38BDF8",  # Sky
    "#10B981",  # Emerald
    "#F59E0B",  # Amber
    "#F472B6",  # Pink
    "#A78BFA",  # Violet
    "#2DD4BF",  # Teal
    "#FB7185",  # Rose
]

CHART_TYPES = ("Bar", "Line", "Scatter", "Histogram", "Box", "Pie", "Area", "Heatmap (correlation)")

_GRID = "rgba(148, 163, 184, 0.14)"
_AXIS_LINE = "rgba(148, 163, 184, 0.22)"
_TEXT = "#CBD5E1"
_TITLE = "#F1F5F9"
_FONT = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"


def _style(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        template=TEMPLATE,
        title=dict(
            text=title,
            font=dict(family=_FONT, size=15, color=_TITLE, weight=600),
            x=0.01,
            xanchor="left",
            y=0.96,
        ),
        font=dict(family=_FONT, size=12, color=_TEXT),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=18, r=18, t=52, b=24),
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="right",
            x=1,
            font=dict(size=11, color=_TEXT),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor="#1E293B",
            bordercolor="#334155",
            font=dict(family=_FONT, size=12, color="#F8FAFC"),
        ),
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor=_GRID,
        linecolor=_AXIS_LINE,
        zerolinecolor=_GRID,
        tickfont=dict(size=11, color="#94A3B8"),
        title_font=dict(size=12, color=_TEXT),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=_GRID,
        linecolor=_AXIS_LINE,
        zerolinecolor=_GRID,
        tickfont=dict(size=11, color="#94A3B8"),
        title_font=dict(size=12, color=_TEXT),
    )
    return fig


def bar(df, x, y=None, color=None, agg="sum"):
    if y:
        data = df.groupby([x] + ([color] if color else []), dropna=False)[y].agg(agg).reset_index()
        fig = px.bar(data, x=x, y=y, color=color, color_discrete_sequence=COLORS, barmode="group")
        fig.update_traces(marker_line_width=0, opacity=0.92)
        return _style(fig, f"{agg.title()} of {y} by {x}")
    data = df[x].value_counts().reset_index()
    data.columns = [x, "count"]
    fig = px.bar(data, x=x, y="count", color_discrete_sequence=COLORS)
    fig.update_traces(marker_line_width=0, opacity=0.92)
    return _style(fig, f"Count by {x}")


def line(df, x, y, color=None, agg="sum"):
    data = df.groupby([x] + ([color] if color else []), dropna=False)[y].agg(agg).reset_index().sort_values(x)
    fig = px.line(data, x=x, y=y, color=color, markers=True, color_discrete_sequence=COLORS)
    fig.update_traces(line=dict(width=2.5), marker=dict(size=6))
    return _style(fig, f"{y} over {x}")


def area(df, x, y, color=None, agg="sum"):
    data = df.groupby([x] + ([color] if color else []), dropna=False)[y].agg(agg).reset_index().sort_values(x)
    fig = px.area(data, x=x, y=y, color=color, color_discrete_sequence=COLORS)
    return _style(fig, f"{y} over {x}")


def scatter(df, x, y, color=None, trendline=False):
    fig = px.scatter(df, x=x, y=y, color=color, opacity=0.78, color_discrete_sequence=COLORS,
                     trendline="ols" if trendline and _has_statsmodels() else None)
    fig.update_traces(marker=dict(size=7, line=dict(width=0.5, color="rgba(15,23,42,0.5)")),
                      selector=dict(mode="markers"))
    return _style(fig, f"{y} vs {x}")


def histogram(df, x, color=None, bins=30):
    fig = px.histogram(df, x=x, color=color, nbins=bins, color_discrete_sequence=COLORS, marginal="box")
    fig.update_traces(marker_line_width=0, opacity=0.88, selector=dict(type="histogram"))
    return _style(fig, f"Distribution of {x}")


def box(df, y, x=None, color=None):
    fig = px.box(df, x=x, y=y, color=color, color_discrete_sequence=COLORS, points="outliers")
    return _style(fig, f"Spread of {y}" + (f" by {x}" if x else ""))


def pie(df, names, values=None, top_n=10):
    if values:
        data = df.groupby(names)[values].sum().nlargest(top_n).reset_index()
    else:
        data = df[names].value_counts().head(top_n).reset_index()
        data.columns = [names, "count"]
        values = "count"
    fig = px.pie(data, names=names, values=values, hole=0.55, color_discrete_sequence=COLORS)
    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        marker=dict(line=dict(color="#111827", width=2)),
        insidetextfont=dict(color="#F8FAFC", size=11),
    )
    return _style(fig, f"Share of {values} by {names} (top {top_n})")


def heatmap(corr: pd.DataFrame):
    fig = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto",
    )
    fig.update_traces(textfont=dict(size=11))
    return _style(fig, "Correlation matrix")


def missing_bar(missing: pd.DataFrame):
    fig = px.bar(
        missing.reset_index(),
        x="index",
        y="percent",
        color_discrete_sequence=["#F59E0B"],
        labels={"index": "Column", "percent": "% missing"},
    )
    fig.update_traces(marker_line_width=0, opacity=0.9)
    return _style(fig, "Missing values by column")


def _has_statsmodels() -> bool:
    try:
        import statsmodels  # noqa: F401
        return True
    except ImportError:
        return False

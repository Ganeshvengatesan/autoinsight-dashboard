"""Export helpers: CSV, Excel and a self-contained HTML report."""
from __future__ import annotations

import copy
import html
import io
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def to_excel_bytes(sheets: dict[str, pd.DataFrame]) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for name, frame in sheets.items():
            if frame is not None and not frame.empty:
                frame.to_excel(writer, sheet_name=name[:31], index=frame.index.name is not None)
    return buf.getvalue()


def _md_bold_to_html(text: str) -> str:
    parts = html.escape(text).split("**")
    return "".join(f"<b>{p}</b>" if i % 2 else p for i, p in enumerate(parts))


def _light_figure_for_print(fig: go.Figure) -> go.Figure:
    """Clone figure with a clean light theme so the printable HTML report stays legible."""
    out = copy.deepcopy(fig)
    out.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color="#1E293B"),
        title=dict(font=dict(color="#0F172A")),
        legend=dict(font=dict(color="#334155")),
    )
    out.update_xaxes(tickfont=dict(color="#475569"), title_font=dict(color="#334155"), gridcolor="#E2E8F0")
    out.update_yaxes(tickfont=dict(color="#475569"), title_font=dict(color="#334155"), gridcolor="#E2E8F0")
    return out


def build_html_report(title: str, overview: dict, insights: list[str],
                      tables: dict[str, pd.DataFrame], figures: list[go.Figure]) -> bytes:
    ov_rows = "".join(
        f"<tr><th>{html.escape(k.replace('_', ' ').title())}</th><td>{v}</td></tr>"
        for k, v in overview.items()
    )
    ins = "".join(f"<li>{_md_bold_to_html(i)}</li>" for i in insights)
    tbls = "".join(
        f"<h2>{html.escape(name)}</h2>{t.to_html(classes='tbl', border=0)}"
        for name, t in tables.items() if t is not None and not t.empty
    )
    figs = "".join(
        _light_figure_for_print(f).to_html(full_html=False, include_plotlyjs="cdn" if i == 0 else False)
        for i, f in enumerate(figures)
    )
    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>
body{{font-family:Inter,-apple-system,Segoe UI,Arial,sans-serif;max-width:1120px;margin:32px auto;padding:0 24px;color:#0F172A;background:#F8FAFC}}
.card{{background:#FFFFFF;border:1px solid #E2E8F0;border-radius:12px;padding:24px;margin-bottom:20px}}
h1{{color:#0F172A;margin:0 0 6px 0;font-size:26px;letter-spacing:-0.02em}}
.meta{{color:#64748B;font-size:13px;margin:0 0 24px 0}}
h2{{color:#1E293B;font-size:16px;border-bottom:1px solid #E2E8F0;padding-bottom:8px;margin-top:28px}}
table.tbl,table.ov{{border-collapse:collapse;font-size:13px;margin:10px 0;width:100%}}
.tbl th,.tbl td,.ov th,.ov td{{border:1px solid #E2E8F0;padding:7px 10px;text-align:right}}
.tbl th,.ov th{{background:#F1F5F9;text-align:left;color:#334155;font-weight:600}}
ul{{padding-left:20px}} li{{margin:8px 0;line-height:1.5;color:#334155}}
</style></head><body>
<div class="card">
<h1>{html.escape(title)}</h1><p class="meta">Generated on {datetime.now():%d %B %Y, %H:%M}</p>
<h2>Dataset overview</h2><table class="ov">{ov_rows}</table>
<h2>Key insights</h2><ul>{ins}</ul>
{tbls}
<h2>Charts</h2>{figs}
</div></body></html>"""
    return doc.encode("utf-8")

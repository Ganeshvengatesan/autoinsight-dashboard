"""
Automated Data Analytics and Visualization Dashboard
Run with:  streamlit run app.py
"""
from __future__ import annotations

import html
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src import analysis, auth, charts, cleaning, data_loader, report

SAMPLE_FILE = Path(__file__).parent / "sample_data" / "sales_data.csv"
APP_NAME = "AutoInsight"
APP_TAGLINE = "Analytics & Visualization Studio"

st.set_page_config(
    page_title=f"{APP_NAME} · Automated Data Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------- design system
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --bg-base: #0B0F17;
    --bg-sidebar: #0D121D;
    --bg-surface: #111827;
    --bg-surface-2: #161F31;
    --border-subtle: #1E293B;
    --border-strong: #334155;
    --text-primary: #F1F5F9;
    --text-secondary: #94A3B8;
    --text-muted: #64748B;
    --accent: #6366F1;
    --accent-hover: #818CF8;
    --accent-soft: rgba(99, 102, 241, 0.14);
    --emerald: #10B981;
    --emerald-soft: rgba(16, 185, 129, 0.12);
    --amber: #F59E0B;
    --sky: #38BDF8;
    --rose: #F43F5E;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.stApp {
    background-color: var(--bg-base);
    color: var(--text-primary);
}

.block-container {
    padding-top: 0 !important;
    padding-bottom: 1.5rem !important;
    max-width: 1440px;
}

/* ---- Full-website layout: no sidebar, no Streamlit header bar ---- */
section[data-testid="stSidebar"],
div[data-testid="stSidebarCollapsedControl"],
button[data-testid="stExpandSidebarButton"],
header[data-testid="stHeader"] {
    display: none !important;
}

/* ---- Sticky top navigation bar ----
   Streamlit wraps the container in a div of the same height, so the wrapper is made sticky. */
div:has(> .st-key-topnav) {
    position: sticky !important;
    top: 0;
    z-index: 999;
}

.st-key-topnav {
    position: sticky;
    top: 0;
    z-index: 999;
    background: rgba(11, 15, 23, 0.92);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border-subtle);
    padding: 12px 0 10px 0;
    margin: 0 0 22px 0;
}

.st-key-topnav div[data-testid="stHorizontalBlock"] {
    align-items: center;
}

.nav-brand {
    display: flex;
    align-items: center;
    gap: 11px;
}

.nav-brand-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: linear-gradient(145deg, #4F46E5 0%, #2563EB 55%, #0EA5E9 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 14px rgba(37, 99, 235, 0.38), inset 0 1px 0 rgba(255, 255, 255, 0.22);
    flex-shrink: 0;
}

.nav-brand-title {
    font-size: 17px;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: -0.02em;
    line-height: 1.15;
}

.nav-brand-sub {
    font-size: 11px;
    letter-spacing: 0.01em;
    color: var(--text-muted);
    line-height: 1.25;
}

/* Horizontal radio styled as website navigation links */
.st-key-topnav div[data-testid="stRadio"] > div {
    flex-direction: row !important;
    flex-wrap: wrap !important;
    justify-content: center !important;
    gap: 4px !important;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 4px;
    width: fit-content;
    margin: 0 auto;
}

.st-key-topnav label[data-testid="stRadioOption"] {
    padding: 7px 14px !important;
    margin: 0 !important;
    border-radius: 9px !important;
    border: 1px solid transparent !important;
    color: var(--text-secondary) !important;
    font-size: 13.5px !important;
    font-weight: 500 !important;
    cursor: pointer !important;
    transition: all 0.15s ease !important;
    white-space: nowrap;
}

.st-key-topnav label[data-testid="stRadioOption"]:hover {
    background-color: rgba(148, 163, 184, 0.08) !important;
    color: var(--text-primary) !important;
}

.st-key-topnav label[data-testid="stRadioOption"][data-selected="true"],
.st-key-topnav label[data-testid="stRadioOption"]:has(input:checked) {
    background-color: var(--accent-soft) !important;
    border-color: rgba(99, 102, 241, 0.4) !important;
}

.st-key-topnav label[data-testid="stRadioOption"][data-selected="true"] p,
.st-key-topnav label[data-testid="stRadioOption"]:has(input:checked) p {
    color: #E0E7FF !important;
    font-weight: 600 !important;
}

.st-key-topnav label[data-testid="stRadioOption"] p {
    color: inherit;
    font-size: 13.5px !important;
    margin: 0 !important;
}

/* Hide the radio circles so the options read as website links */
.st-key-topnav label[data-testid="stRadioOption"] > div > div:first-child:not([data-testid]) {
    display: none !important;
}

.nav-dataset {
    display: flex;
    justify-content: flex-end;
}

/* ---- Website footer ---- */
.site-footer {
    margin-top: 40px;
    padding: 22px 0 6px 0;
    border-top: 1px solid var(--border-subtle);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 10px;
    font-size: 12.5px;
    color: var(--text-muted);
}

.site-footer b { color: var(--text-secondary); font-weight: 600; }

@media (max-width: 900px) {
    .nav-dataset { justify-content: center; }
    .nav-brand { justify-content: center; }
}

/* ---- Page Header ---- */
.ws-header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    padding: 16px 22px;
    background: linear-gradient(180deg, #131B2E 0%, #111827 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    margin-bottom: 14px;
}

.ws-header-left {
    display: flex;
    align-items: center;
    gap: 14px;
}

.ws-logo {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: linear-gradient(135deg, #6366F1 0%, #38BDF8 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 6px 20px rgba(99, 102, 241, 0.28);
    flex-shrink: 0;
}

.ws-title {
    margin: 0;
    font-size: 26px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--text-primary);
    line-height: 1.2;
}

.ws-subtitle {
    margin: 2px 0 0 0;
    font-size: 13px;
    color: var(--text-secondary);
    line-height: 1.35;
}

.ws-header-right {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
}

.pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 500;
    border: 1px solid var(--border-subtle);
    background-color: var(--bg-base);
    color: var(--text-primary);
}

.pill-mono {
    font-family: 'JetBrains Mono', ui-monospace, monospace;
    font-size: 11.5px;
    color: #E2E8F0;
}

.pill-success {
    background-color: var(--emerald-soft);
    border-color: rgba(16, 185, 129, 0.3);
    color: #6EE7B7;
}

.dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
}

.dot-emerald { background-color: var(--emerald); box-shadow: 0 0 8px rgba(16, 185, 129, 0.65); }
.dot-amber { background-color: var(--amber); box-shadow: 0 0 8px rgba(245, 158, 11, 0.65); }
.dot-sky { background-color: var(--sky); }
.dot-indigo { background-color: var(--accent); }

/* ---- Business KPI Grid ---- */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 14px;
    margin-bottom: 12px;
}

.kpi-card {
    position: relative;
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 16px 18px 14px 18px;
    overflow: hidden;
    transition: border-color 0.18s ease, transform 0.18s ease;
}

.kpi-card:hover {
    border-color: var(--border-strong);
    transform: translateY(-1px);
}

.kpi-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: var(--kpi-accent, #6366F1);
    opacity: 0.92;
}

.kpi-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 8px;
}

.kpi-label {
    font-size: 11.5px;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--text-secondary);
}

.kpi-badge {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 2px 7px;
    border-radius: 5px;
    background-color: var(--bg-surface-2);
    border: 1px solid var(--border-subtle);
    color: var(--text-muted);
}

.kpi-value {
    font-size: 27px;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: -0.025em;
    font-variant-numeric: tabular-nums;
    line-height: 1.15;
    margin-bottom: 8px;
}

.kpi-meta {
    font-size: 11.5px;
    color: var(--text-muted);
    font-variant-numeric: tabular-nums;
}

/* ---- Compact Data Health Strip ---- */
.health-strip {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 1px;
    background-color: var(--border-subtle);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    overflow: hidden;
    margin-bottom: 18px;
}

.health-item {
    background-color: #0E1420;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
}

.health-label {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 12px;
    color: var(--text-secondary);
}

.health-value {
    font-size: 13.5px;
    font-weight: 600;
    color: var(--text-primary);
    font-variant-numeric: tabular-nums;
}

.health-delta {
    font-size: 11px;
    color: var(--amber);
    font-weight: 500;
    margin-left: 4px;
}

/* ---- Fix native stMetric contrast ---- */
div[data-testid="stMetric"] {
    background-color: var(--bg-surface) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 12px !important;
    padding: 14px 16px !important;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetricLabel"] {
    color: var(--text-secondary) !important;
    font-size: 12px !important;
    font-weight: 500 !important;
}

div[data-testid="stMetricValue"] {
    color: var(--text-primary) !important;
    font-weight: 700 !important;
    font-variant-numeric: tabular-nums !important;
}

div[data-testid="stMetricDelta"] {
    color: var(--emerald) !important;
}

/* ---- Section Headings & Cards ---- */
.section-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin: 12px 0 12px 0;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--border-subtle);
}

.section-title {
    font-size: 15px;
    font-weight: 600;
    color: var(--text-primary);
    letter-spacing: -0.01em;
    margin: 0;
}

.section-sub {
    font-size: 12px;
    color: var(--text-muted);
    margin: 0;
}

.insight-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 12px;
    margin-bottom: 18px;
}

.insight-card {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-left: 3px solid var(--accent);
    border-radius: 10px;
    padding: 13px 15px;
    font-size: 13px;
    line-height: 1.5;
    color: #E2E8F0;
}

.insight-card b {
    color: #FFFFFF;
    font-weight: 600;
}

.surface-card {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 18px 20px;
    margin-bottom: 12px;
}

.upload-hero {
    background: linear-gradient(180deg, #131B2E 0%, #111827 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 20px 22px;
    margin-bottom: 14px;
}

.upload-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
    margin: 0 0 4px 0;
}

.upload-desc {
    font-size: 13px;
    color: var(--text-secondary);
    margin: 0;
    line-height: 1.45;
}

.export-card {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 18px 20px;
    margin-bottom: 12px;
}

.export-badge {
    display: inline-block;
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 3px 8px;
    border-radius: 6px;
    background-color: var(--accent-soft);
    color: #A5B4FC;
    margin-bottom: 10px;
}

.export-title {
    font-size: 15.5px;
    font-weight: 600;
    color: var(--text-primary);
    margin: 0 0 6px 0;
}

.export-desc {
    font-size: 12.5px;
    color: var(--text-secondary);
    line-height: 1.5;
    margin: 0;
}

/* ---- Sign-in page ---- */
@property --num { syntax: '<integer>'; initial-value: 0; inherits: false; }
@property --ang { syntax: '<angle>'; initial-value: 0deg; inherits: false; }

.auth-bg { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; }
.auth-bg .orb { position: absolute; border-radius: 50%; filter: blur(80px); opacity: .55; }
.auth-bg .o1 { width: 520px; height: 520px; background: #4F46E5; top: -160px; left: -120px; animation: drift1 18s ease-in-out infinite alternate; }
.auth-bg .o2 { width: 460px; height: 460px; background: #0EA5E9; bottom: -180px; right: -100px; opacity: .38; animation: drift2 22s ease-in-out infinite alternate; }
.auth-bg .o3 { width: 300px; height: 300px; background: #10B981; top: 40%; left: 45%; opacity: .16; animation: drift1 26s ease-in-out infinite alternate-reverse; }
.auth-bg .grid { position: absolute; inset: 0;
    background-image: linear-gradient(rgba(148,163,184,.07) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,.07) 1px, transparent 1px);
    background-size: 44px 44px;
    -webkit-mask-image: radial-gradient(ellipse 70% 60% at 50% 35%, #000 30%, transparent 75%);
    mask-image: radial-gradient(ellipse 70% 60% at 50% 35%, #000 30%, transparent 75%); }
@keyframes drift1 { to { transform: translate(140px, 90px) scale(1.15); } }
@keyframes drift2 { to { transform: translate(-160px, -70px) scale(1.1); } }
.stApp:has(.auth-bg) .block-container { position: relative; z-index: 1; }

.auth-topbar { padding: 18px 0; border-bottom: 1px solid var(--border-subtle); margin-bottom: 40px; animation: a-fade .6s ease both; }

/* staggered entrance */
.a-in { animation: a-up .7s cubic-bezier(.2,.7,.2,1) both; animation-delay: var(--d, 0s); }
@keyframes a-up { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: none; } }
@keyframes a-fade { from { opacity: 0; } to { opacity: 1; } }

.auth-hero { padding: 4px 0 0 0; }
.auth-hero .export-badge { display: inline-flex; align-items: center; gap: 8px; }
.live-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--emerald); display: inline-block;
    box-shadow: 0 0 0 0 rgba(16,185,129,.6); animation: pulse 1.8s ease-out infinite; }
@keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(16,185,129,.55); } 100% { box-shadow: 0 0 0 9px rgba(16,185,129,0); } }

.auth-title {
    font-size: 44px !important; line-height: 1.1 !important; font-weight: 800 !important; letter-spacing: -0.035em;
    margin: 16px 0 14px 0 !important; padding: 0 !important; color: #F8FAFC !important;
}
.grad-text {
    background: linear-gradient(90deg, #818CF8, #38BDF8, #34D399, #818CF8); background-size: 300% 100%;
    -webkit-background-clip: text; background-clip: text; color: transparent; animation: shimmer 6s linear infinite;
}
@keyframes shimmer { to { background-position: 300% 0; } }

.auth-lead { font-size: 16.5px; color: var(--text-secondary); line-height: 1.65; margin: 0 0 20px 0; max-width: 580px; }

.auth-chips { display: flex; flex-wrap: wrap; gap: 8px; max-width: 600px; margin-bottom: 28px; }
.auth-chips span { font-size: 13px; color: #CBD5E1; padding: 6px 12px; border-radius: 999px;
    background: rgba(30,41,59,.55); border: 1px solid var(--border-subtle); backdrop-filter: blur(6px);
    transition: transform .2s ease, border-color .2s ease, color .2s ease; }
.auth-chips span:hover { transform: translateY(-2px); border-color: rgba(129,140,248,.6); color: #fff; }

/* centered auth layout */
.auth-brand { display: flex; flex-direction: column; align-items: center; text-align: center; margin: 5vh 0 22px; }
.auth-brand-tile { width: 58px; height: 58px; border-radius: 16px; display: grid; place-items: center; margin-bottom: 12px;
    background: linear-gradient(145deg, #4F46E5 0%, #2563EB 55%, #0EA5E9 100%);
    box-shadow: 0 14px 34px rgba(37,99,235,.45), inset 0 1px 0 rgba(255,255,255,.25); animation: floaty 6s ease-in-out infinite; }
.auth-brand-tile svg { width: 30px; height: 30px; }
.auth-brand-name { font-size: 28px; font-weight: 800; letter-spacing: -.03em; color: #F8FAFC; line-height: 1.1; }
.auth-brand-sub { font-size: 13.5px; color: var(--text-secondary); margin-top: 4px; }
@keyframes floaty { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
.auth-switch { display: flex; align-items: center; gap: 12px; margin: 16px 0 10px; font-size: 12.5px; color: var(--text-muted); }
.auth-switch::before, .auth-switch::after { content: ""; flex: 1; height: 1px; background: var(--border-subtle); }
[class*="st-key-auth_card"] button[data-testid="stBaseButton-secondary"] {
    height: 44px; border-radius: 11px; font-weight: 600; background: rgba(11,15,23,.5); border: 1px solid var(--border-strong);
    color: #E2E8F0; transition: border-color .2s ease, color .2s ease, transform .18s ease, background .2s ease; }
[class*="st-key-auth_card"] button[data-testid="stBaseButton-secondary"]:hover {
    border-color: #818CF8; color: #fff; background: rgba(99,102,241,.12); transform: translateY(-1px); }
.auth-chips.center { justify-content: center; margin: 22px auto 0; max-width: 100%; }
.auth-chips.center span { font-size: 12px; padding: 5px 11px; }

/* sign-in card with rotating glow border */
[class*="st-key-auth_card"] {
    position: relative; isolation: isolate;
    background: linear-gradient(180deg, rgba(19,27,46,.94) 0%, rgba(17,24,39,.96) 100%);
    border: 1px solid transparent; border-radius: 18px; padding: 26px 28px 26px 28px;
    box-shadow: 0 30px 80px rgba(0,0,0,.45);
    backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
    animation: card-in .8s cubic-bezier(.2,.7,.2,1) .2s both;
}
[class*="st-key-auth_card"]::before {
    content: ""; position: absolute; inset: -1px; border-radius: 19px; padding: 1px; z-index: -1; pointer-events: none;
    background: conic-gradient(from var(--ang), rgba(99,102,241,.0) 0%, #6366F1 18%, #38BDF8 30%, rgba(56,189,248,0) 45%, rgba(99,102,241,0) 100%);
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor; mask-composite: exclude;
    animation: spin-border 6s linear infinite;
}
[class*="st-key-auth_card"]::after {
    content: ""; position: absolute; inset: 0; border-radius: 18px; z-index: -1; pointer-events: none;
    border: 1px solid var(--border-subtle);
}
@keyframes spin-border { to { --ang: 360deg; } }
@keyframes card-in { from { opacity: 0; transform: translateY(22px) scale(.98); } to { opacity: 1; transform: none; } }

.card-head { display: flex; align-items: center; gap: 14px; margin-bottom: 8px; }
.card-icon { width: 44px; height: 44px; border-radius: 12px; flex-shrink: 0; display: grid; place-items: center;
    background: linear-gradient(145deg, #4F46E5 0%, #2563EB 55%, #0EA5E9 100%);
    box-shadow: 0 8px 22px rgba(37,99,235,.4), inset 0 1px 0 rgba(255,255,255,.22); }
.card-head h3 { margin: 0 !important; padding: 0 !important; font-size: 20px !important; font-weight: 700 !important; color: #F8FAFC !important; letter-spacing: -.02em; }
.card-head p { margin: 2px 0 0 0; font-size: 13px; color: var(--text-secondary); }

[class*="st-key-auth_card"] div[data-testid="stForm"] { border: none; padding: 6px 0 0 0; }
[class*="st-key-auth_card"] div[role="tabpanel"] { animation: a-up .45s cubic-bezier(.2,.7,.2,1) both; }
[class*="st-key-auth_card"] [data-baseweb="input"], [class*="st-key-auth_card"] [data-baseweb="base-input"] {
    background: rgba(11,15,23,.7) !important; border-radius: 10px !important; transition: box-shadow .2s ease, border-color .2s ease; }
[class*="st-key-auth_card"] [data-baseweb="input"]:focus-within {
    border-color: #6366F1 !important; box-shadow: 0 0 0 4px rgba(99,102,241,.18) !important; }
[class*="st-key-auth_card"] input { font-size: 14.5px !important; }
[class*="st-key-auth_card"] button[data-testid^="stBaseButton-primary"] {
    position: relative; overflow: hidden; height: 46px; border: 0; border-radius: 11px; font-weight: 600; letter-spacing: .01em;
    background: linear-gradient(135deg, #6366F1 0%, #4F46E5 50%, #2563EB 100%);
    box-shadow: 0 10px 24px rgba(79,70,229,.38); transition: transform .18s ease, box-shadow .18s ease, filter .18s ease; }
[class*="st-key-auth_card"] button[data-testid^="stBaseButton-primary"]::after {
    content: ""; position: absolute; top: 0; left: -60%; width: 45%; height: 100%;
    background: linear-gradient(100deg, transparent, rgba(255,255,255,.35), transparent); transform: skewX(-20deg);
    transition: left .6s ease; }
[class*="st-key-auth_card"] button[data-testid^="stBaseButton-primary"]:hover { transform: translateY(-2px); box-shadow: 0 16px 32px rgba(79,70,229,.5); filter: brightness(1.06); }
[class*="st-key-auth_card"] button[data-testid^="stBaseButton-primary"]:hover::after { left: 120%; }
[class*="st-key-auth_card"] button[data-testid^="stBaseButton-primary"]:active { transform: translateY(0) scale(.985); }
.card-foot { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 6px; margin-top: 6px; padding-top: 14px;
    border-top: 1px solid var(--border-subtle); font-size: 12px; color: var(--text-muted); }

@media (max-width: 900px) {
    .auth-title { font-size: 34px !important; }
}
@media (prefers-reduced-motion: reduce) {
    .auth-bg .orb, .grad-text, .auth-brand-tile, .live-dot, [class*="st-key-auth_card"]::before { animation: none !important; }
    .a-in, [class*="st-key-auth_card"] { animation-duration: .01s !important; animation-delay: 0s !important; }
}

/* ---- User menu ---- */
.user-menu-head { display: flex; align-items: center; gap: 11px; margin-bottom: 10px; font-size: 13px; line-height: 1.4; }
.user-menu-head span { color: var(--text-muted); font-size: 12px; }
.avatar {
    width: 38px; height: 38px; border-radius: 50%; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, #6366F1 0%, #38BDF8 100%); color: #fff; font-weight: 700; font-size: 16px;
}

/* ---- My datasets list ---- */
.st-key-my_datasets {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 8px 16px;
    gap: 0;
    margin-bottom: 10px;
}

.st-key-my_datasets div[data-testid="stHorizontalBlock"] {
    padding: 8px 0;
    border-bottom: 1px solid var(--border-subtle);
}

.st-key-my_datasets div[data-testid="stHorizontalBlock"]:last-child { border-bottom: none; }

/* ---- Upload page: step indicator ---- */
.flow-steps {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 0 0 20px 0;
    flex-wrap: wrap;
}

.flow-step {
    display: flex;
    align-items: center;
    gap: 9px;
    font-size: 13.5px;
    font-weight: 500;
    color: var(--text-muted);
}

.flow-step span {
    width: 26px;
    height: 26px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 700;
    background: var(--bg-surface-2);
    border: 1px solid var(--border-strong);
    color: var(--text-secondary);
}

.flow-step.active { color: var(--text-primary); }
.flow-step.active span { background: var(--accent); border-color: var(--accent); color: #fff; box-shadow: 0 0 0 4px var(--accent-soft); }
.flow-step.done { color: #6EE7B7; }
.flow-step.done span { background: var(--emerald); border-color: var(--emerald); color: #fff; }
.flow-line { flex: 0 0 48px; height: 1px; background: var(--border-strong); }

/* ---- Upload page: cards ---- */
.st-key-upload_card, .st-key-sample_card, .st-key-active_card {
    background: linear-gradient(180deg, #131B2E 0%, #111827 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 20px 22px 18px 22px;
    gap: 12px;
}

.st-key-upload_card { min-height: 100%; }
.st-key-sample_card { margin-bottom: 14px; }
.st-key-active_card { border-color: rgba(16, 185, 129, 0.35); }

.card-kicker {
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #A5B4FC;
    margin-bottom: 6px;
}

.ds-name {
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: 'JetBrains Mono', ui-monospace, monospace;
    font-size: 13.5px;
    color: var(--text-primary);
    word-break: break-all;
    margin-bottom: 4px;
}

.ds-meta { font-size: 12.5px; color: var(--text-secondary); }
.ds-meta b { color: var(--text-primary); }
.upload-desc b { color: var(--text-primary); font-weight: 600; }

/* ---- Main File Uploader: large, centred drop zone ---- */
[data-testid="stFileUploaderDropzone"] {
    background-color: #0E1420;
    border: 2px dashed var(--border-strong);
    border-radius: 12px;
    padding: 38px 20px;
    min-height: 170px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 12px;
    text-align: center;
    transition: border-color 0.15s ease, background-color 0.15s ease;
}

[data-testid="stFileUploaderDropzone"]::before {
    content: "⇪  Drag & drop your file here";
    font-size: 15px;
    font-weight: 600;
    color: var(--text-primary);
}

[data-testid="stFileUploaderDropzoneInstructions"] {
    color: var(--text-muted);
    font-size: 12px;
}

.upload-desc { margin-bottom: 10px !important; }

/* ---- Primary buttons ---- */
button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
    border: 1px solid #6366F1 !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    box-shadow: 0 6px 18px rgba(99, 102, 241, 0.3);
}

button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(135deg, #818CF8 0%, #6366F1 100%) !important;
}

[data-testid="stFileUploaderDropzone"]:hover {
    border-color: var(--accent);
    background-color: rgba(99, 102, 241, 0.05);
}

/* ---- Expanders & Popovers ---- */
div[data-testid="stExpander"] {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
}

/* Multiselect chips */
span[data-baseweb="tag"] {
    background-color: var(--accent-soft) !important;
    border: 1px solid rgba(99, 102, 241, 0.35) !important;
    border-radius: 6px !important;
    color: #C7D2FE !important;
}

span[data-baseweb="tag"] svg {
    fill: #A5B4FC !important;
}

/* ---- Plotly Chart Surface ---- */
div[data-testid="stPlotlyChart"] {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 8px 10px 4px 10px;
}

/* ---- Buttons ---- */
div.stButton > button, div.stDownloadButton > button, div[data-testid="stPopover"] > button {
    border-radius: 8px;
    font-weight: 500;
    font-size: 13px;
    border: 1px solid var(--border-strong);
    background-color: var(--bg-surface-2);
    color: var(--text-primary);
    transition: all 0.15s ease;
}

div.stButton > button:hover, div.stDownloadButton > button:hover, div[data-testid="stPopover"] > button:hover {
    border-color: var(--accent);
    background-color: var(--accent-soft);
    color: #FFFFFF;
}

/* ---- DataFrame border ---- */
div[data-testid="stDataFrame"] {
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    overflow: hidden;
}

/* ---- Page-transition loader ----
   While Streamlit rebuilds the page (e.g. after switching tabs) it marks old elements data-stale="true".
   A dimmed overlay with a small centred spinner covers the page until the new page is fully rendered.
   The short show-delay stops it flashing on instant updates. */
.stApp::before, .stApp::after {
    content: "";
    position: fixed;
    opacity: 0;
    visibility: hidden;
    pointer-events: none;
    transition: opacity .22s ease, visibility 0s linear .22s;
}
.stApp::before {
    inset: 0;
    z-index: 9998;
    background: rgba(11, 15, 23, 0.72);
    backdrop-filter: blur(3px);
    -webkit-backdrop-filter: blur(3px);
}
.stApp::after {
    top: 50%;
    left: 50%;
    width: 38px;
    height: 38px;
    margin: -19px 0 0 -19px;
    z-index: 9999;
    border-radius: 50%;
    border: 3px solid rgba(148, 163, 184, 0.22);
    border-top-color: var(--accent);
    border-right-color: var(--sky);
    box-shadow: 0 0 0 10px rgba(17, 24, 39, 0.85), 0 10px 30px rgba(0, 0, 0, 0.45);
    background: rgba(17, 24, 39, 0.85);
    animation: ai-spin .75s linear infinite;
}
.stApp:has([data-stale="true"])::before,
.stApp:has([data-stale="true"])::after {
    opacity: 1;
    visibility: visible;
    pointer-events: auto;
    transition: opacity .2s ease .12s, visibility 0s linear .12s;
}
@keyframes ai-spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) {
    .stApp::after { animation-duration: 1.6s; }
}

footer { visibility: hidden; }
#MainMenu { visibility: hidden; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

_LOGO_SVG = (
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
    '<path d="M3.5 20.5h17" stroke="white" stroke-opacity="0.45" stroke-width="1.6" stroke-linecap="round"/>'
    '<path d="M4 16.5l4.6-4.8 3.6 3 6.3-7.2" stroke="white" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="8.6" cy="11.7" r="1.7" fill="white"/>'
    '<circle cx="12.2" cy="14.7" r="1.7" fill="white"/>'
    '<path d="M18.9 2.6l.75 1.95 1.95.75-1.95.75-.75 1.95-.75-1.95-1.95-.75 1.95-.75z" fill="white"/>'
    '</svg>'
)

_KPI_ACCENTS = ["#6366F1", "#38BDF8", "#10B981", "#F59E0B"]

# Order follows the workflow: upload data first, then explore, then export.
NAV_PAGES = [
    "Data Source & Cleaning",
    "Overview",
    "Data Explorer",
    "Chart Builder",
    "Advanced Analysis",
    "Export & Report",
]

NAV_LABELS = {
    "Data Source & Cleaning": "Upload Data",
    "Overview": "Overview",
    "Data Explorer": "Explorer",
    "Chart Builder": "Chart Builder",
    "Advanced Analysis": "Analysis",
    "Export & Report": "Export",
}

PAGE_META = {
    "Overview": ("Overview", "Executive KPIs, automated insights, and quick visual breakdown."),
    "Data Explorer": ("Data Explorer", "Inspect filtered records, column schema, and missing values."),
    "Chart Builder": ("Chart Builder", "Design custom interactive visualizations and queue them for export."),
    "Advanced Analysis": ("Advanced Analysis", "Correlation matrices, group-by tables, trends, and outlier detection."),
    "Export & Report": ("Export & Report", "Download filtered data, Excel workbooks, or print-ready HTML reports."),
    "Data Source & Cleaning": ("Upload your data", "Step 1 — add a CSV or Excel file (or use the sample), review the cleaning rules, then explore your dashboard."),
}


def _html(markup: str) -> None:
    """Render HTML cleanly without leading indentation so Markdown never treats it as a code block."""
    compact = "".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(compact, unsafe_allow_html=True)


def _md_bold_to_html(text: str) -> str:
    parts = html.escape(text).split("**")
    return "".join(f"<b>{p}</b>" if i % 2 else p for i, p in enumerate(parts))


def _render_section_head(title: str, subtitle: str = "") -> None:
    sub = f'<p class="section-sub">{html.escape(subtitle)}</p>' if subtitle else ""
    _html(f'<div class="section-head"><h3 class="section-title">{html.escape(title)}</h3>{sub}</div>')


# ---------------------------------------------------------------- session defaults
auth.init_db()

DEFAULT_SECTIONS = {
    "summary": True,
    "insights": True,
    "missing": True,
    "correlation": True,
    "groupby": True,
    "timeseries": True,
    "outliers": True,
}

st.session_state.setdefault("user", None)               # signed-in user (dict) or None
st.session_state.setdefault("nav_page", "Data Source & Cleaning")
st.session_state.setdefault("use_sample", False)
st.session_state.setdefault("uploaded_bytes", None)
st.session_state.setdefault("uploaded_name", None)
st.session_state.setdefault("uploaded_sheet", None)
st.session_state.setdefault("active_ds_id", None)       # id of the user's saved dataset in use
st.session_state.setdefault("uploader_key", 0)          # changing it empties the file uploader
st.session_state.setdefault("opt_dupes", True)
st.session_state.setdefault("opt_trim", True)
st.session_state.setdefault("opt_missing", cleaning.MISSING_STRATEGIES[0])
st.session_state.setdefault("kpi_agg", "Sum")
st.session_state.setdefault("show_sections", dict(DEFAULT_SECTIONS))

# Widget keys that belong to one dataset's analysis; cleared when the data changes.
_ANALYSIS_KEY_PREFIXES = ("f_", "type_override_", "w_opt_")
_ANALYSIS_KEYS = ("filter_cols_main", "kpi_cols_main", "kpi_agg_main", "col_type_overrides", "saved_figs",
                  "g_col", "g_val", "g_agg", "t_val", "t_agg", "o_col", "sheet_pick")


def _go_to(page_name: str) -> None:
    st.session_state["nav_page"] = page_name


def _clear_analysis_state() -> None:
    """Forget filters, column types, saved charts etc. that belonged to the previous dataset."""
    for key in list(st.session_state.keys()):
        if key in _ANALYSIS_KEYS or key.startswith(_ANALYSIS_KEY_PREFIXES):
            del st.session_state[key]


def _set_active_dataset(ds_id: int | None, filename: str | None, content: bytes | None, sheet: str | None = None) -> None:
    _clear_analysis_state()
    st.session_state.update(active_ds_id=ds_id, uploaded_name=filename, uploaded_bytes=content,
                            uploaded_sheet=sheet, use_sample=False)


def _use_sample() -> None:
    _clear_analysis_state()
    st.session_state.update(active_ds_id=None, uploaded_name=None, uploaded_bytes=None,
                            uploaded_sheet=None, use_sample=True)


def _open_saved_dataset(ds_id: int) -> None:
    ds = auth.get_dataset(st.session_state["user"]["id"], ds_id)
    if ds:
        _set_active_dataset(ds["id"], ds["filename"], ds["content"])
        st.session_state["flash"] = f"Opened {ds['filename']}"


def _delete_saved_dataset(ds_id: int) -> None:
    auth.delete_dataset(st.session_state["user"]["id"], ds_id)
    if st.session_state.get("active_ds_id") == ds_id:
        _set_active_dataset(None, None, None)
    st.session_state["flash"] = "Dataset deleted"


def _start_fresh() -> None:
    """Clear everything in the workspace: active data, filters, settings and saved charts."""
    _clear_analysis_state()
    st.session_state.update(
        active_ds_id=None, uploaded_name=None, uploaded_bytes=None, uploaded_sheet=None, use_sample=False,
        opt_dupes=True, opt_trim=True, opt_missing=cleaning.MISSING_STRATEGIES[0], kpi_agg="Sum",
        show_sections=dict(DEFAULT_SECTIONS), nav_page="Data Source & Cleaning",
        uploader_key=st.session_state.get("uploader_key", 0) + 1,
        flash="Workspace cleared: you are starting fresh",
    )


def _delete_all_my_data() -> None:
    n = auth.delete_all_datasets(st.session_state["user"]["id"])
    _start_fresh()
    st.session_state["flash"] = f"Deleted {n} saved dataset(s) and cleared the workspace"


def _login(user: dict) -> None:
    """Start a clean session for this user and reopen their most recent dataset, if any."""
    for key in list(st.session_state.keys()):
        if key not in ("nav_page",):
            del st.session_state[key]
    st.session_state["user"] = user
    st.session_state["show_sections"] = dict(DEFAULT_SECTIONS)
    latest = auth.latest_dataset(user["id"])
    if latest:
        st.session_state.update(active_ds_id=latest["id"], uploaded_name=latest["filename"],
                                uploaded_bytes=latest["content"], use_sample=False)
    st.session_state["nav_page"] = "Overview" if latest else "Data Source & Cleaning"
    st.session_state["flash"] = f"Welcome, {user['full_name'].split()[0]}!"


def _sign_out() -> None:
    st.session_state.clear()


def _sync_widget(widget_key: str, state_key: str) -> None:
    st.session_state[state_key] = st.session_state[widget_key]


# ---------------------------------------------------------------- cached loaders
@st.cache_data(show_spinner="Reading file...")
def cached_load(file_bytes: bytes, filename: str, sheet: str | None) -> pd.DataFrame:
    return data_loader.load_file(file_bytes, filename, sheet)


@st.cache_data
def cached_sheets(file_bytes: bytes) -> list[str]:
    return data_loader.list_excel_sheets(file_bytes)


def _footer() -> None:
    _html(
        f"""
        <div class="site-footer">
            <span><b>{APP_NAME}</b> · Automated Data Analytics &amp; Visualization Dashboard</span>
            <span>Upload spreadsheet data · choose analysis options · explore summaries, filters &amp; interactive charts</span>
        </div>
        """
    )


# ---------------------------------------------------------------- sign-in / sign-up page
def _set_auth_view(view: str) -> None:
    st.session_state["auth_view"] = view


def _render_auth_page() -> None:
    view = st.session_state.setdefault("auth_view", "login")
    _html('<div class="auth-bg" aria-hidden="true"><span class="orb o1"></span><span class="orb o2"></span>'
          '<span class="orb o3"></span><span class="grid"></span></div>')

    _, center, _ = st.columns([1, 1.15, 1])
    with center:
        _html(
            f"""
            <div class="auth-brand a-in" style="--d:.05s">
                <div class="auth-brand-tile">{_LOGO_SVG}</div>
                <div class="auth-brand-name">{APP_NAME}</div>
                <div class="auth-brand-sub">{html.escape(APP_TAGLINE)}</div>
            </div>
            """
        )
        with st.container(key=f"auth_card_{view}"):
            if view == "login":
                _html('<div class="card-head"><div><h3>Welcome back 👋</h3>'
                      '<p>Sign in to continue to your analytics workspace.</p></div></div>')
                with st.form("login_form"):
                    username = st.text_input("Username", placeholder="your username")
                    password = st.text_input("Password", type="password", placeholder="••••••")
                    submitted = st.form_submit_button("Sign in", type="primary", width="stretch")
                if submitted:
                    user = auth.authenticate(username, password)
                    if user:
                        _login(user)
                        st.rerun()
                    else:
                        st.error("Incorrect username or password.")
                _html(f'<div class="auth-switch"><span>New to {APP_NAME}?</span></div>')
                st.button("Create an account", on_click=_set_auth_view, args=("signup",), width="stretch")
            else:
                _html('<div class="card-head"><div><h3>Create your account ✨</h3>'
                      '<p>Free, takes 10 seconds. Your datasets stay private to you.</p></div></div>')
                with st.form("signup_form"):
                    full_name = st.text_input("Full name", placeholder="e.g. Priya Sharma")
                    new_user = st.text_input("Username", placeholder="3–30 letters or numbers")
                    c1, c2 = st.columns(2)
                    new_pw = c1.text_input("Password", type="password", placeholder="min. 6 characters")
                    new_pw2 = c2.text_input("Confirm password", type="password", placeholder="repeat it")
                    created = st.form_submit_button("Create account", type="primary", width="stretch")
                if created:
                    error = auth.validate_signup(new_user, full_name, new_pw, new_pw2)
                    if error:
                        st.error(error)
                    else:
                        ok, msg = auth.create_user(new_user, full_name, new_pw)
                        if ok:
                            st.session_state.pop("auth_view", None)
                            _login(auth.authenticate(new_user, new_pw))
                            st.rerun()
                        else:
                            st.error(msg)
                _html('<div class="auth-switch"><span>Already have an account?</span></div>')
                st.button("Sign in instead", on_click=_set_auth_view, args=("login",), width="stretch")
            _html('<div class="card-foot"><span>🔒 Passwords are securely hashed</span>'
                  '<span>Private workspace</span></div>')
        _html(
            """
            <div class="auth-chips center a-in" style="--d:.45s">
                <span>🧹 Auto cleaning</span><span>💡 Insights</span><span>📊 8 chart types</span>
                <span>📄 CSV · Excel · HTML</span>
            </div>
            """
        )
    _footer()


if st.session_state["user"] is None:
    _render_auth_page()
    st.stop()

if "flash" in st.session_state:
    st.toast(st.session_state.pop("flash"))

# ---------------------------------------------------------------- resolve active dataset
raw_df, source_name = None, None
try:
    if st.session_state["uploaded_bytes"] is not None and not st.session_state["use_sample"]:
        raw_df = cached_load(
            st.session_state["uploaded_bytes"],
            st.session_state["uploaded_name"],
            st.session_state["uploaded_sheet"],
        )
        source_name = st.session_state["uploaded_name"]
    elif st.session_state["use_sample"] and SAMPLE_FILE.exists():
        raw_df = cached_load(SAMPLE_FILE.read_bytes(), SAMPLE_FILE.name, None)
        source_name = "sample_data/sales_data.csv"
except Exception as exc:
    st.error(f"Could not read the file: {exc}")

if raw_df is None and st.session_state["nav_page"] != "Data Source & Cleaning":
    st.session_state["nav_page"] = "Data Source & Cleaning"

# ---------------------------------------------------------------- top navigation bar (website header)
with st.container(key="topnav"):
    nav_brand, nav_links, nav_ds, nav_user = st.columns([1.15, 3.3, 1.25, 0.8], gap="small")
    with nav_brand:
        _html(
            f"""
            <div class="nav-brand">
                <div class="nav-brand-icon">{_LOGO_SVG}</div>
                <div>
                    <div class="nav-brand-title">{APP_NAME}</div>
                    <div class="nav-brand-sub">{html.escape(APP_TAGLINE)}</div>
                </div>
            </div>
            """
        )
    with nav_links:
        selected_page = st.radio(
            "Navigation",
            NAV_PAGES,
            key="nav_page",
            horizontal=True,
            label_visibility="collapsed",
            format_func=lambda p: NAV_LABELS.get(p, p),
        )
    with nav_ds:
        if source_name is not None and raw_df is not None:
            _html(
                f'<div class="nav-dataset"><span class="pill" title="{len(raw_df):,} rows · {raw_df.shape[1]} columns">'
                f'<span class="dot dot-emerald"></span>'
                f'<span class="pill-mono">{html.escape(Path(source_name).name)}</span></span></div>'
            )
        else:
            _html('<div class="nav-dataset"><span class="pill"><span class="dot dot-amber"></span>No dataset</span></div>')
    with nav_user:
        user = st.session_state["user"]
        with st.popover(f"👤 {user['full_name'].split()[0]}", width="stretch"):
            n_saved = len(auth.list_datasets(user["id"]))
            _html(
                f'<div class="user-menu-head"><div class="avatar">{html.escape(user["full_name"][:1].upper())}</div>'
                f'<div><b>{html.escape(user["full_name"])}</b><br><span>@{html.escape(user["username"])} · '
                f'{n_saved} saved dataset{"s" if n_saved != 1 else ""}</span></div></div>'
            )
            st.button("↺  Start fresh", on_click=_start_fresh, width="stretch",
                      help="Clear the active data, filters, column types, saved charts and settings. "
                           "Your saved datasets stay in My datasets.")
            st.button("My datasets", on_click=_go_to, args=("Data Source & Cleaning",), width="stretch")
            st.button("Sign out", on_click=_sign_out, width="stretch")


# ---------------------------------------------------------------- page header
page_title, page_sub = PAGE_META[selected_page]
_html(
    f"""
    <div class="ws-header">
        <div class="ws-header-left">
            <div>
                <div class="ws-title">{html.escape(page_title)}</div>
                <p class="ws-subtitle">{html.escape(page_sub)}</p>
            </div>
        </div>
    </div>
    """
)

# ---------------------------------------------------------------- PAGE: Data Source & Cleaning
if selected_page == "Data Source & Cleaning":
    # Step indicator: where the user is in the workflow.
    has_data = raw_df is not None
    _html(
        f"""
        <div class="flow-steps">
            <div class="flow-step {'done' if has_data else 'active'}"><span>{'✓' if has_data else '1'}</span>Add data</div>
            <div class="flow-line"></div>
            <div class="flow-step {'active' if has_data else ''}"><span>2</span>Check cleaning</div>
            <div class="flow-line"></div>
            <div class="flow-step"><span>3</span>Explore dashboard</div>
        </div>
        """
    )

    col_upload, col_side = st.columns([1.55, 1], gap="large")

    # ---- Upload card: heading and drop zone in one box
    with col_upload:
        with st.container(key="upload_card"):
            _html(
                """
                <div class="card-kicker">Option A · Your file</div>
                <div class="upload-title">Upload a spreadsheet</div>
                <p class="upload-desc">Drop a <b>CSV</b> or <b>Excel</b> file (.csv, .xlsx, .xls) below, or click <b>Upload</b> to browse. Files are saved privately to <b>your account</b>.</p>
                """
            )
            uploaded = st.file_uploader(
                "Upload CSV or Excel file",
                type=["csv", "xlsx", "xls"],
                label_visibility="collapsed",
                key=f"main_uploader_{st.session_state['uploader_key']}",
            )
            if uploaded is not None:
                file_bytes = uploaded.getvalue()
                try:
                    data_loader.load_file(file_bytes, uploaded.name)  # validate before saving
                except Exception as exc:
                    st.error(f"Could not read **{uploaded.name}**: {exc}")
                else:
                    ds_id = auth.save_dataset(st.session_state["user"]["id"], uploaded.name, file_bytes)
                    _set_active_dataset(ds_id, uploaded.name, file_bytes)
                    # A new uploader key empties the widget, so the file is processed exactly once.
                    st.session_state["uploader_key"] += 1
                    st.session_state["flash"] = f"Uploaded and saved {uploaded.name}"
                    st.rerun()

    # ---- Side column: sample data + active dataset status
    with col_side:
        with st.container(key="sample_card"):
            sample_active = st.session_state["use_sample"]
            _html(
                f"""
                <div class="card-kicker">Option B · Try it instantly</div>
                <div class="upload-title">Sample sales dataset</div>
                <p class="upload-desc">1,500 retail orders with regions, categories, dates, sales and profit, ideal for a quick demo of every feature.</p>
                """
            )
            if sample_active:
                _html('<span class="pill pill-success"><span class="dot dot-emerald"></span>Sample dataset in use</span>')
            else:
                st.button("Use sample dataset", width="stretch", type="primary", on_click=_use_sample)

        with st.container(key="active_card"):
            if has_data:
                kind = "Sample data" if st.session_state["use_sample"] else "Saved in your account"
                _html(
                    f"""
                    <div class="card-kicker">Active dataset</div>
                    <div class="ds-name"><span class="dot dot-emerald"></span>{html.escape(Path(source_name).name)}</div>
                    <div class="ds-meta">{kind} · <b>{len(raw_df):,}</b> rows · <b>{raw_df.shape[1]}</b> columns</div>
                    """
                )
                name = st.session_state.get("uploaded_name") or ""
                if not st.session_state["use_sample"] and name.lower().endswith((".xlsx", ".xls")):
                    sheets = cached_sheets(st.session_state["uploaded_bytes"])
                    if len(sheets) > 1:
                        current = st.session_state["uploaded_sheet"] or sheets[0]
                        picked = st.selectbox("Worksheet", sheets, index=sheets.index(current) if current in sheets else 0,
                                              key="sheet_pick")
                        if picked != current:
                            _clear_analysis_state()
                            st.session_state["uploaded_sheet"] = picked
                            st.rerun()
            else:
                _html('<div class="card-kicker">Active dataset</div>'
                      '<div class="ds-meta">Nothing loaded: upload a file, open one from <b>My datasets</b>, or use the sample.</div>')
            st.button("↺  Start fresh", on_click=_start_fresh, width="stretch",
                      help="Clear the active data, filters, column types, saved charts and settings.")

    # ---- My datasets: this user's private, saved uploads
    my_sets = auth.list_datasets(st.session_state["user"]["id"])
    _render_section_head("My datasets", f"{len(my_sets)} saved · visible only to you")
    if not my_sets:
        _html('<div class="insight-card" style="border-left-color:#334155;">No saved datasets yet. '
              'Files you upload are kept here so you can reopen them later.</div>')
    else:
        with st.container(key="my_datasets"):
            for ds in my_sets:
                is_active = ds["id"] == st.session_state.get("active_ds_id")
                row = st.columns([3.2, 1.1, 1.6, 1, 1], gap="small", vertical_alignment="center")
                row[0].markdown(f"{'🟢' if is_active else '📄'} **{ds['filename']}**" + ("  · *in use*" if is_active else ""))
                row[1].caption(f"{ds['size_bytes'] / 1024:,.1f} KB")
                row[2].caption(pd.Timestamp(ds["uploaded_at"]).strftime("%d %b %Y, %H:%M"))
                row[3].button("Open", key=f"open_ds_{ds['id']}", on_click=_open_saved_dataset, args=(ds["id"],),
                              disabled=is_active, width="stretch")
                row[4].button("Delete", key=f"del_ds_{ds['id']}", on_click=_delete_saved_dataset, args=(ds["id"],),
                              width="stretch")
        with st.expander("Danger zone: delete all my data"):
            st.caption("Permanently deletes every dataset saved in your account and clears the workspace. This cannot be undone.")
            sure = st.checkbox("Yes, delete all my saved datasets", key="confirm_delete_all")
            st.button("Delete all my data", on_click=_delete_all_my_data, disabled=not sure, type="primary")

    if raw_df is None:
        _footer()
        st.stop()

    # Cleaning configuration in main workspace (keyed widgets synced to persistent state:
    # one click always toggles, and the choice survives switching pages)
    _render_section_head("Data cleaning", "Step 2 — applied automatically to every page")
    for wkey, skey in (("w_opt_dupes", "opt_dupes"), ("w_opt_trim", "opt_trim"), ("w_opt_missing", "opt_missing")):
        if wkey not in st.session_state:
            st.session_state[wkey] = st.session_state[skey]
    with st.container(border=True):
        c1, c2, c3 = st.columns([1, 1, 1.4], gap="medium")
        c1.checkbox("Remove duplicate rows", key="w_opt_dupes", on_change=_sync_widget, args=("w_opt_dupes", "opt_dupes"))
        c2.checkbox("Trim spaces in text", key="w_opt_trim", on_change=_sync_widget, args=("w_opt_trim", "opt_trim"))
        c3.selectbox("Missing values strategy", cleaning.MISSING_STRATEGIES, key="w_opt_missing",
                     on_change=_sync_widget, args=("w_opt_missing", "opt_missing"))
    opt_dupes, opt_trim, opt_missing = (st.session_state["opt_dupes"], st.session_state["opt_trim"],
                                        st.session_state["opt_missing"])

    df_preview, clean_log = cleaning.clean_data(raw_df, opt_dupes, opt_missing, opt_trim)
    types_preview = data_loader.detect_column_types(df_preview)

    if clean_log:
        badges = "".join(
            f'<span class="pill pill-success"><span class="dot dot-emerald"></span>{html.escape(m)}</span>'
            for m in clean_log
        )
        _html(f'<div style="display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 14px 0;">{badges}</div>')

    with st.expander("Override detected column types", expanded=False):
        grid_cols = st.columns(3)
        overrides = st.session_state.get("col_type_overrides", {})
        for idx, col in enumerate(df_preview.columns):
            detected = (
                "Numeric" if col in types_preview.numeric else
                "Date" if col in types_preview.datetime else
                "Category" if col in types_preview.categorical else
                "Text"
            )
            current = overrides.get(col, detected)
            choice = grid_cols[idx % 3].selectbox(
                col,
                ["Numeric", "Category", "Date", "Text"],
                index=["Numeric", "Category", "Date", "Text"].index(current),
                key=f"type_override_{col}",
            )
            overrides[col] = choice
        st.session_state["col_type_overrides"] = overrides

    _render_section_head("Quick preview", f"First 10 rows of {len(df_preview):,} cleaned records")
    st.dataframe(df_preview.head(10), width="stretch")

    _render_section_head("Ready?", "Step 3 — open the analysis")
    cta, _ = st.columns([1, 2.2])
    cta.button("Continue to dashboard  →", on_click=_go_to, args=("Overview",), type="primary", width="stretch")
    _footer()
    st.stop()

# ---------------------------------------------------------------- prepare cleaned data & types
if raw_df is None:
    st.info("No dataset loaded. Open **Upload Data** to add a file.")
    st.stop()

df, clean_log = cleaning.clean_data(
    raw_df,
    st.session_state["opt_dupes"],
    st.session_state["opt_missing"],
    st.session_state["opt_trim"],
)
types = data_loader.detect_column_types(df)

saved_overrides = st.session_state.get("col_type_overrides", {})
if saved_overrides:
    final_override = {}
    for col in df.columns:
        detected = (
            "Numeric" if col in types.numeric else
            "Date" if col in types.datetime else
            "Category" if col in types.categorical else
            "Text"
        )
        kind = saved_overrides.get(col, detected)
        final_override[col] = kind
        try:
            if kind == "Numeric" and col not in types.numeric:
                df[col] = pd.to_numeric(df[col], errors="coerce")
            elif kind == "Date" and col not in types.datetime:
                df[col] = pd.to_datetime(df[col], errors="coerce", format="mixed")
            elif kind in ("Category", "Text") and (col in types.numeric or col in types.datetime):
                df[col] = df[col].astype(str)
        except Exception:
            pass
    types = data_loader.ColumnTypes(
        numeric=[c for c, k in final_override.items() if k == "Numeric"],
        categorical=[c for c, k in final_override.items() if k == "Category"],
        datetime=[c for c, k in final_override.items() if k == "Date"],
        text=[c for c, k in final_override.items() if k == "Text"],
    )

num, cat, dt = types.numeric, types.categorical, types.datetime

# ---------------------------------------------------------------- contextual toolbar (Filters + Analysis)
with st.container():
    tb1, tb2, tb3, tb4 = st.columns([1.1, 1.2, 1.2, 4.5], gap="small")
    with tb1:
        filter_pop = st.popover("Filters", width="stretch")
    with tb2:
        analysis_pop = st.popover("KPI & Sections", width="stretch")
    with tb3:
        st.button("Upload / change data", on_click=_go_to, args=("Data Source & Cleaning",), width="stretch")
    with tb4:
        if clean_log:
            badges = "".join(
                f'<span class="pill pill-success" style="padding:5px 10px;font-size:11.5px;">'
                f'<span class="dot dot-emerald"></span>{html.escape(m)}</span>'
                for m in clean_log
            )
            _html(f'<div style="display:flex;justify-content:flex-end;gap:6px;flex-wrap:wrap;padding-top:2px;">{badges}</div>')

filtered = df.copy()
with filter_pop:
    filter_cols = st.multiselect(
        "Filter by columns",
        cat + num + dt,
        default=cat[:2],
        key="filter_cols_main",
    )
    for col in filter_cols:
        if col in cat:
            options = sorted(df[col].dropna().astype(str).unique())
            chosen = st.multiselect(col, options, default=options, key=f"f_{col}")
            if set(chosen) != set(options):
                filtered = filtered[filtered[col].astype(str).isin(chosen)]
        elif col in num:
            lo, hi = float(df[col].min()), float(df[col].max())
            if lo < hi:
                r = st.slider(col, lo, hi, (lo, hi), key=f"f_{col}")
                if r != (lo, hi):
                    filtered = filtered[filtered[col].between(*r)]
        elif col in dt:
            dmin, dmax = df[col].min().date(), df[col].max().date()
            r = st.date_input(col, (dmin, dmax), min_value=dmin, max_value=dmax, key=f"f_{col}")
            if isinstance(r, tuple) and len(r) == 2 and r != (dmin, dmax):
                filtered = filtered[filtered[col].dt.date.between(r[0], r[1])]

kpi_default = [
    c for c in num
    if any(w in c.lower() for w in ("sales", "revenue", "profit", "amount", "total", "quantity", "qty", "cost", "price"))
    and "unit" not in c.lower()
][:4] or num[:3]

with analysis_pop:
    kpi_cols = st.multiselect("Headline KPI columns", num, default=kpi_default, max_selections=4, key="kpi_cols_main")
    kpi_agg = st.radio("KPI aggregation", ["Sum", "Mean"], horizontal=True, key="kpi_agg_main")
    st.markdown("---")
    st.caption("Visible sections")
    show = st.session_state["show_sections"]
    show["summary"] = st.checkbox("Summary statistics", show["summary"])
    show["insights"] = st.checkbox("Automatic insights", show["insights"])
    show["missing"] = st.checkbox("Missing-value analysis", show["missing"])
    show["correlation"] = st.checkbox("Correlation analysis", show["correlation"])
    show["groupby"] = st.checkbox("Group-by aggregation", show["groupby"])
    show["timeseries"] = st.checkbox("Time-series trend", show["timeseries"])
    show["outliers"] = st.checkbox("Outlier detection", show["outliers"])

if filtered.empty:
    st.warning("No rows match the current filters. Open **Filters** above to adjust your selection.")
    st.stop()

ov = analysis.dataset_overview(filtered)
insights = analysis.generate_insights(filtered, num, cat, dt)


def _render_kpis_and_health() -> None:
    if kpi_cols:
        agg_tag = "SUM" if kpi_agg == "Sum" else "AVG"
        cards_html = []
        for i, c in enumerate(kpi_cols):
            val = filtered[c].sum() if kpi_agg == "Sum" else filtered[c].mean()
            c_min = filtered[c].min()
            c_max = filtered[c].max()
            accent = _KPI_ACCENTS[i % len(_KPI_ACCENTS)]
            label = f"{'Total' if kpi_agg == 'Sum' else 'Average'} {c}"
            cards_html.append(
                f'<div class="kpi-card" style="--kpi-accent:{accent};">'
                f'<div class="kpi-top"><span class="kpi-label">{html.escape(label)}</span>'
                f'<span class="kpi-badge">{agg_tag}</span></div>'
                f'<div class="kpi-value">{val:,.2f}</div>'
                f'<div class="kpi-meta">Min {c_min:,.2f} &nbsp;·&nbsp; Max {c_max:,.2f}</div>'
                f'</div>'
            )
        _html(f'<div class="kpi-grid">{"".join(cards_html)}</div>')

    row_delta = (
        f'<span class="health-delta">({ov["rows"] - len(df):,} filtered)</span>'
        if ov["rows"] != len(df) else ""
    )
    missing_dot = "dot-amber" if ov["missing_cells"] > 0 else "dot-emerald"
    dupes_dot = "dot-amber" if ov["duplicates"] > 0 else "dot-emerald"
    _html(
        f'<div class="health-strip">'
        f'<div class="health-item"><span class="health-label"><span class="dot dot-indigo"></span>Rows</span>'
        f'<span class="health-value">{ov["rows"]:,}{row_delta}</span></div>'
        f'<div class="health-item"><span class="health-label"><span class="dot dot-sky"></span>Columns</span>'
        f'<span class="health-value">{ov["columns"]}</span></div>'
        f'<div class="health-item"><span class="health-label"><span class="dot dot-sky"></span>Numeric / Category</span>'
        f'<span class="health-value">{len(num)} / {len(cat)}</span></div>'
        f'<div class="health-item"><span class="health-label"><span class="dot {missing_dot}"></span>Missing cells</span>'
        f'<span class="health-value">{ov["missing_cells"]:,} '
        f'<span style="color:#64748B;font-weight:400;font-size:11.5px;">({ov["missing_pct"]}%)</span></span></div>'
        f'<div class="health-item"><span class="health-label"><span class="dot {dupes_dot}"></span>Duplicates</span>'
        f'<span class="health-value">{ov["duplicates"]}</span></div>'
        f'</div>'
    )


def _collect_report_artifacts():
    """Build baseline report tables & figures consistently for the Export page."""
    tables, figs = {}, []
    if show["missing"]:
        mv = analysis.missing_values(filtered)
        if not mv.empty:
            tables["Missing values"] = mv
    if num:
        tables["Numeric summary"] = analysis.numeric_summary(filtered, num)
    if cat:
        tables["Categorical summary"] = analysis.categorical_summary(filtered, cat)
    for c in num[:2]:
        figs.append(charts.histogram(filtered, c))
    if cat and num:
        figs.append(charts.bar(filtered, cat[0], num[0]))
    if cat:
        figs.append(charts.pie(filtered, cat[0], num[0] if num else None))
    if show["correlation"] and len(num) >= 2:
        corr = analysis.correlation_matrix(filtered, num)
        tables["Correlation"] = corr
        figs.append(charts.heatmap(corr))
    return tables, figs


# ---------------------------------------------------------------- PAGE: Overview
if selected_page == "Overview":
    _render_kpis_and_health()

    if show["insights"]:
        _render_section_head("Automatic insights", f"{len(insights)} key observations detected")
        cards = "".join(f'<div class="insight-card">{_md_bold_to_html(line)}</div>' for line in insights)
        _html(f'<div class="insight-grid">{cards}</div>')

    _render_section_head("Key visual breakdown", "Auto-generated from active columns")
    auto = st.columns(2, gap="medium")
    i = 0
    for c in num[:2]:
        auto[i % 2].plotly_chart(charts.histogram(filtered, c), width="stretch", key=f"ov_h_{c}")
        i += 1
    if cat and num:
        auto[i % 2].plotly_chart(charts.bar(filtered, cat[0], num[0]), width="stretch", key="ov_bar")
        i += 1
    if cat:
        auto[i % 2].plotly_chart(charts.pie(filtered, cat[0], num[0] if num else None), width="stretch", key="ov_pie")

    if show["summary"]:
        if num:
            _render_section_head("Numeric summary", "Central tendency & spread")
            st.dataframe(analysis.numeric_summary(filtered, num), width="stretch")
        if cat:
            _render_section_head("Categorical summary", "Top values & frequency")
            st.dataframe(analysis.categorical_summary(filtered, cat), width="stretch")

# ---------------------------------------------------------------- PAGE: Data Explorer
elif selected_page == "Data Explorer":
    _render_kpis_and_health()
    _render_section_head("Filtered dataset", f"{ov['rows']:,} rows × {ov['columns']} columns")
    st.dataframe(filtered, width="stretch", height=440)

    c1, c2 = st.columns([1, 1], gap="medium")
    with c1:
        _render_section_head("Column schema", "Detected types & cardinality")
        st.dataframe(
            pd.DataFrame({
                "type": filtered.dtypes.astype(str),
                "non-null": filtered.notna().sum(),
                "unique": filtered.nunique(),
            }),
            width="stretch",
        )
    with c2:
        if show["missing"]:
            _render_section_head("Missing values", "Completeness check")
            mv = analysis.missing_values(filtered)
            if mv.empty:
                _html(
                    '<div class="insight-card" style="border-left-color:#10B981;">'
                    '<b>All clear:</b> No missing values remain in the filtered dataset.</div>'
                )
            else:
                st.dataframe(mv, width="stretch")
                st.plotly_chart(charts.missing_bar(mv), width="stretch")

# ---------------------------------------------------------------- PAGE: Chart Builder
elif selected_page == "Chart Builder":
    _render_section_head("Interactive chart builder", "Configure axes, grouping, and aggregation")
    with st.container(border=True):
        b1, b2, b3, b4 = st.columns(4)
        ctype = b1.selectbox("Chart type", charts.CHART_TYPES)
        all_cols = list(filtered.columns)
        none = ["(none)"]
        fig = None
        try:
            if ctype == "Heatmap (correlation)":
                if len(num) >= 2:
                    fig = charts.heatmap(analysis.correlation_matrix(filtered, num))
                else:
                    st.info("Need at least two numeric columns.")
            elif ctype == "Histogram":
                x = b2.selectbox("Column", num or all_cols)
                color = b3.selectbox("Color by", none + cat)
                bins = b4.slider("Bins", 5, 100, 30)
                fig = charts.histogram(filtered, x, None if color == "(none)" else color, bins)
            elif ctype == "Box":
                y = b2.selectbox("Value", num)
                x = b3.selectbox("Group by", none + cat)
                fig = charts.box(filtered, y, None if x == "(none)" else x)
            elif ctype == "Pie":
                names = b2.selectbox("Category", cat or all_cols)
                values = b3.selectbox("Value", none + num)
                top = b4.slider("Top N", 3, 20, 10)
                fig = charts.pie(filtered, names, None if values == "(none)" else values, top)
            elif ctype == "Scatter":
                x = b2.selectbox("X axis", num, index=0)
                y = b3.selectbox("Y axis", num, index=min(1, len(num) - 1))
                color = b4.selectbox("Color by", none + cat)
                fig = charts.scatter(filtered, x, y, None if color == "(none)" else color, trendline=True)
            else:
                x = b2.selectbox("X axis", dt + cat + num if ctype != "Bar" else cat + dt + num)
                y = b3.selectbox("Y axis (value)", (none if ctype == "Bar" else []) + num)
                color = b4.selectbox("Color by", none + [c for c in cat if c != x])
                agg = st.radio("Aggregation", list(analysis.AGGREGATIONS), horizontal=True)
                y = None if y == "(none)" else y
                color = None if color == "(none)" else color
                func = analysis.AGGREGATIONS[agg]
                if ctype == "Bar":
                    fig = charts.bar(filtered, x, y, color, func)
                elif y is None:
                    st.info("Pick a numeric Y column.")
                elif ctype == "Line":
                    fig = charts.line(filtered, x, y, color, func)
                else:
                    fig = charts.area(filtered, x, y, color, func)
        except Exception as exc:
            st.error(f"Could not build this chart with the chosen columns: {exc}")

    if fig is not None:
        st.plotly_chart(fig, width="stretch", key="builder")
        act1, act2, _ = st.columns([1.4, 1.4, 4])
        if act1.button("Add chart to report", width="stretch"):
            st.session_state.setdefault("saved_figs", []).append(fig)
            st.toast("Chart added to report")
        saved = st.session_state.get("saved_figs", [])
        if saved and act2.button(f"Clear saved ({len(saved)})", width="stretch"):
            st.session_state["saved_figs"] = []
            st.rerun()

# ---------------------------------------------------------------- PAGE: Advanced Analysis
elif selected_page == "Advanced Analysis":
    if show["correlation"]:
        _render_section_head("Correlation analysis", "Pairwise relationships across numeric features")
        if len(num) >= 2:
            method = st.radio("Method", ["pearson", "spearman", "kendall"], horizontal=True)
            corr = analysis.correlation_matrix(filtered, num, method)
            st.plotly_chart(charts.heatmap(corr), width="stretch", key="corr")
        else:
            st.info("Correlation needs at least two numeric columns.")

    if show["groupby"] and cat and num:
        _render_section_head("Group-by aggregation", "Compare metrics across segments")
        g1, g2, g3 = st.columns(3)
        gcol = g1.selectbox("Group by", cat, key="g_col")
        vcol = g2.selectbox("Value", num, key="g_val")
        gagg = g3.selectbox("Aggregation", list(analysis.AGGREGATIONS), key="g_agg")
        gres = analysis.group_aggregate(filtered, gcol, vcol, gagg)
        a, b = st.columns([1, 2], gap="medium")
        a.dataframe(gres, width="stretch", height=380)
        b.plotly_chart(charts.bar(gres, gcol, gres.columns[1], agg="sum"), width="stretch", key="group")

    if show["timeseries"] and dt and num:
        _render_section_head("Time-series trend", "Track movement with 3-period moving average")
        t1, t2, t3, t4 = st.columns(4)
        dcol = t1.selectbox("Date column", dt)
        tval = t2.selectbox("Value", num, key="t_val")
        freq_label = t3.selectbox("Period", ["Daily", "Weekly", "Monthly", "Quarterly", "Yearly"], index=2)
        tagg = t4.selectbox("Aggregation", list(analysis.AGGREGATIONS), key="t_agg")
        freq = {"Daily": "D", "Weekly": "W", "Monthly": "MS", "Quarterly": "QS", "Yearly": "YS"}[freq_label]
        ts = analysis.time_series(filtered, dcol, tval, freq, tagg)
        ts["Moving average (3)"] = ts[tval].rolling(3, min_periods=1).mean()
        fig = px.line(ts, x=dcol, y=[tval, "Moving average (3)"], markers=True, color_discrete_sequence=charts.COLORS)
        fig.update_traces(line=dict(width=2.5), marker=dict(size=6))
        fig = charts._style(fig, f"{freq_label} {tagg.lower()} of {tval}")
        st.plotly_chart(fig, width="stretch", key="ts")

    if show["outliers"] and num:
        _render_section_head("Outlier detection", "IQR fence analysis (1.5 × IQR)")
        ocol = st.selectbox("Column", num, key="o_col")
        out, lo, hi = analysis.detect_outliers(filtered, ocol)
        o1, o2, o3 = st.columns(3)
        o1.metric("Outliers found", f"{len(out):,}")
        o2.metric("Lower bound", f"{lo:,.2f}")
        o3.metric("Upper bound", f"{hi:,.2f}")
        st.plotly_chart(charts.box(filtered, ocol), width="stretch", key="outbox")
        if not out.empty:
            st.dataframe(out, width="stretch")

# ---------------------------------------------------------------- PAGE: Export & Report
elif selected_page == "Export & Report":
    _render_section_head("Download results", "Export filtered data, tables, or a complete report")
    report_tables, report_figs = _collect_report_artifacts()
    excel_sheets = {"Filtered data": filtered, **report_tables}
    html_report = report.build_html_report(
        f"Data Analysis Report – {source_name}",
        ov,
        insights,
        report_tables,
        report_figs + st.session_state.get("saved_figs", []),
    )

    e1, e2, e3 = st.columns(3, gap="medium")
    with e1:
        _html(
            '<div class="export-card"><span class="export-badge">CSV</span>'
            '<h4 class="export-title">Filtered Dataset</h4>'
            '<p class="export-desc">Clean, filtered rows ready for spreadsheets, SQL imports, or downstream scripts.</p></div>'
        )
        st.download_button("Download CSV", report.to_csv_bytes(filtered), "filtered_data.csv", "text/csv", width="stretch")
    with e2:
        _html(
            '<div class="export-card"><span class="export-badge">XLSX</span>'
            '<h4 class="export-title">Workbook + Summaries</h4>'
            '<p class="export-desc">Multi-sheet Excel file with filtered records and all generated statistical tables.</p></div>'
        )
        st.download_button(
            "Download Excel",
            report.to_excel_bytes(excel_sheets),
            "analysis_results.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch",
        )
    with e3:
        _html(
            '<div class="export-card"><span class="export-badge">HTML</span>'
            '<h4 class="export-title">Interactive Report</h4>'
            '<p class="export-desc">Self-contained, print-ready report with overview, insights, tables, and interactive charts.</p></div>'
        )
        st.download_button("Download HTML Report", html_report, "analysis_report.html", "text/html", width="stretch")

    st.caption(
        "Tip: Open the downloaded HTML report in your browser and use Print → Save as PDF for a crisp PDF copy. "
        f"Custom charts currently queued: {len(st.session_state.get('saved_figs', []))}."
    )

_footer()

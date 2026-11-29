"""Shared look for the app: Paytm-style colours, cards, step tiles, badges."""
import html

import streamlit as st

NAVY, CYAN, INK, MUTED, LINE = "#002E6E", "#00BAF2", "#102A43", "#5B7083", "#DCE8F2"
GOOD, BAD = "#0E9F6E", "#D92D20"

CSS = f"""
<style>
#MainMenu, footer {{visibility: hidden;}}
.block-container {{padding-top: 3.2rem; padding-bottom: 2rem; max-width: 1400px;}}
h1, h2, h3 {{color: {NAVY}; letter-spacing: -0.01em;}}
h3 {{font-size: 1.15rem !important;}}

/* hero line at the top of each page */
.nh-hero {{display:flex; align-items:baseline; gap:14px; margin: 0 0 6px 0;}}
.nh-step-pill {{background:{CYAN}; color:#fff; font-weight:700; font-size:0.78rem; padding:4px 12px;
               border-radius:999px; letter-spacing:0.04em; white-space:nowrap;}}
.nh-hero h1 {{font-size:1.9rem; margin:0; padding:0; color:{NAVY};}}
.nh-sub {{color:{MUTED}; margin: 0 0 18px 0; font-size:1rem;}}

/* metric tiles */
[data-testid="stMetric"] {{background:#fff; border:1px solid {LINE}; border-radius:16px; padding:14px 18px;
                          box-shadow:0 2px 10px rgba(0,46,110,0.06);}}
[data-testid="stMetricLabel"] p {{color:{MUTED}; font-weight:600;}}
[data-testid="stMetricValue"] {{color:{NAVY}; font-weight:800;}}

/* white cards: any container with key starting "card" */
[class*="st-key-card"] {{background:#fff; border:1px solid {LINE}; border-radius:18px; padding:18px 20px;
                        box-shadow:0 2px 12px rgba(0,46,110,0.06);}}

/* the navy event banner */
.st-key-alert {{background:linear-gradient(120deg, {NAVY} 0%, #00468F 70%, #0062B8 100%); border-radius:18px;
               padding:18px 22px; box-shadow:0 6px 20px rgba(0,46,110,0.25);}}
.st-key-alert p, .st-key-alert h3, .st-key-alert span, .st-key-alert strong {{color:#fff !important;}}
.st-key-alert button {{background:{CYAN} !important; color:#fff !important; border:none !important; font-weight:700;}}
.st-key-alert button p {{color:#fff !important;}}

/* buttons */
.stButton button, .stDownloadButton button, .stLinkButton a {{font-weight:600;}}

/* camera status pill */
.nh-status {{display:inline-flex; align-items:center; gap:8px; padding:6px 14px; border-radius:999px;
            font-weight:700; font-size:0.9rem; margin-bottom:10px;}}
.nh-status .dot {{width:10px; height:10px; border-radius:50%;}}
.nh-on {{background:#E3F7FE; color:{NAVY};}} .nh-on .dot {{background:{CYAN}; box-shadow:0 0 0 4px rgba(0,186,242,0.25);}}
.nh-off {{background:#EEF2F6; color:{MUTED};}} .nh-off .dot {{background:#AAB7C4;}}

/* pipeline step tiles */
.nh-steps {{display:flex; flex-direction:column; gap:10px;}}
.nh-tile {{display:flex; gap:14px; align-items:flex-start; padding:12px 14px; border-radius:14px;
          border:1px solid {LINE}; background:#fff;}}
.nh-tile .ic {{flex:0 0 40px; height:40px; border-radius:12px; display:flex; align-items:center; justify-content:center;
              font-size:1.25rem; background:#EEF2F6;}}
.nh-tile .t {{font-size:0.78rem; font-weight:700; color:{MUTED}; text-transform:uppercase; letter-spacing:0.05em;}}
.nh-tile .v {{font-size:1.02rem; color:{INK}; font-weight:600; margin-top:2px; word-break:break-word;}}
.nh-tile.wait {{opacity:0.55;}}
.nh-tile.active {{border-color:{CYAN}; box-shadow:0 0 0 3px rgba(0,186,242,0.15);}}
.nh-tile.active .ic {{background:#E3F7FE;}}
.nh-tile.done .ic {{background:#E3F7FE;}}
.nh-tile.sold {{border-color:{GOOD}; background:#ECFDF3;}} .nh-tile.sold .v {{color:{GOOD}; font-size:1.2rem; font-weight:800;}}
.nh-tile.lost {{border-color:{BAD}; background:#FEF3F2;}} .nh-tile.lost .v {{color:{BAD}; font-size:1.2rem; font-weight:800;}}

/* activity feed + badges */
.nh-feed {{font-size:0.88rem; color:{MUTED}; line-height:1.7;}}
.nh-feed b {{color:{INK}; font-weight:600;}}
.nh-badge {{display:inline-block; padding:1px 10px; border-radius:999px; font-weight:700; font-size:0.8rem;}}
.nh-sold {{background:#ECFDF3; color:{GOOD};}} .nh-lost {{background:#FEF3F2; color:{BAD};}}
.nh-row {{display:flex; justify-content:space-between; align-items:center; padding:8px 0; border-bottom:1px solid #EEF2F6;}}
.nh-row:last-child {{border-bottom:none;}}
.nh-time {{color:{MUTED}; font-size:0.85rem; margin-right:10px; font-variant-numeric:tabular-nums;}}
</style>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(step, title, subtitle):
    st.markdown(f'<div class="nh-hero"><span class="nh-step-pill">STEP {step}</span><h1>{html.escape(title)}</h1></div>'
                f'<p class="nh-sub">{html.escape(subtitle)}</p>', unsafe_allow_html=True)


def status_pill(on, text):
    cls = "nh-on" if on else "nh-off"
    st.markdown(f'<span class="nh-status {cls}"><span class="dot"></span>{html.escape(text)}</span>',
                unsafe_allow_html=True)


def tiles(steps):
    """steps: list of (icon, title, value, state) with state in wait / active / done / sold / lost."""
    rows = "".join(f'<div class="nh-tile {s}"><div class="ic">{i}</div><div><div class="t">{html.escape(t)}</div>'
                   f'<div class="v">{html.escape(v)}</div></div></div>' for i, t, v, s in steps)
    st.markdown(f'<div class="nh-steps">{rows}</div>', unsafe_allow_html=True)


def badge(outcome, cash=False):
    if outcome == "SOLD":
        return f'<span class="nh-badge nh-sold">✅ SOLD{" · cash" if cash else ""}</span>'
    return '<span class="nh-badge nh-lost">❌ MISSED</span>'

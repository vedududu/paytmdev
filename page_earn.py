"""Page 4 - How Paytm earns: the closing screen of the pitch (no slides - this is the slide).

Numbers come from the demo data (tab 3) and from config.py (Sarvam prices, capture rate, device count).
"""
import html

import streamlit as st

import config
import ui
from paytm_data import load

STREAMS = [
    ("📊", "Brand demand reports", "Brands (Pepsi, Amul, HUL...)",
     "Where people ask for their product and can't buy it, by area. Did their ad campaign create demand?",
     "In the demo: tab 3, Brand Gap Report"),
    ("🚚", "Partner suppliers", "Distributors, per order",
     "The restock order goes to Paytm partner suppliers. The shop gets 5% off, Paytm takes a cut.",
     "In the demo: tab 2, Restock order"),
    ("💰", "Stock loans", "The shop, via Paytm's lending partners",
     "A match or festival is coming: a small loan to stock up before the rush. Paytm already lends to shops.",
     "In the demo: tab 2, match alert"),
    ("🔔", "Paid alerts (later)", "The shop, small monthly fee",
     "Free at first. Once shops trust the alerts, event and restock alerts become a paid plan.",
     "Next step"),
]

WHY_PAYTM = [
    f"<b>{config.PAYTM_DEVICE_MERCHANTS}</b> merchants already pay for a Paytm device at the counter (Sep 2026).",
    "The <b>AI Soundbox</b> already listens. BlindSpot is a software update, not new hardware.",
    "Only Paytm sees both sides: <b>what was asked</b> (voice) and <b>what was paid</b> (payments).",
    "Every new shop makes the demand map sharper. <b>Whoever starts first, wins.</b>",
]

PRIVACY = [
    "Mic is on <b>only while a customer is at the counter</b>, and a sticker tells customers.",
    "Only the talking is sent, never silence. <b>Audio is deleted</b> right after it is read.",
    "We keep <b>product names only</b>. No faces, no voices, no customer names.",
    "Paytm sees <b>area totals</b>, never one shop's customers.",
]


def bullets(items):
    return "<ul style='margin:6px 0 0 0;padding-left:1.1rem;line-height:1.65'>" + \
        "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def cost_per_customer():
    stt = config.AVG_TALK_SECONDS * config.STT_RUPEES_PER_HOUR / 3600
    llm = (config.LLM_TOKENS_IN * config.LLM_RUPEES_PER_M_INPUT
           + config.LLM_TOKENS_OUT * config.LLM_RUPEES_PER_M_OUTPUT) / 1e6
    return stt, llm


def render():
    ui.hero(4, "How Paytm earns", "BlindSpot is free for the shop. Paytm earns from what the shops' misses reveal.")
    shops, demand = load()
    n_shops = len(shops)
    counted = int(demand["lost"].sum())
    rupees = float(demand["rupees_lost"].sum())
    est, est_rupees = counted / config.CAPTURE_RATE, rupees / config.CAPTURE_RATE
    stt, llm = cost_per_customer()
    per_customer = stt + llm
    cost_month = per_customer * config.TALKING_CUSTOMERS_PER_DAY * 30
    found_month = est_rupees / n_shops / config.DEMO_DAYS * 30

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Merchants with a Paytm device", config.PAYTM_DEVICE_MERCHANTS)
    c2.metric(f"Misses counted ({config.DEMO_DAYS} days)", f"{counted:,}", help="Demo network: shops across India + the live shop")
    c3.metric("Estimated real misses", f"≈ {est:,.0f}",
              help=f"We assume we catch only {config.CAPTURE_RATE:.0%} of real misses (mic, noise, mumbling)")
    c4.metric("API cost per talking customer", f"₹{per_customer:.2f}")

    st.markdown("### 4 ways Paytm earns")
    cols = st.columns(4)
    for col, (icon, title, who, what, where) in zip(cols, STREAMS):
        with col, st.container(key=f"card_earn_{title.split()[0].lower()}"):
            st.markdown(
                f"<div style='font-size:1.6rem'>{icon}</div>"
                f"<div style='font-weight:700;color:{ui.NAVY};font-size:1.08rem;margin:2px 0 4px'>{html.escape(title)}</div>"
                f"<div style='color:{ui.CYAN};font-weight:600;font-size:0.9rem'>{html.escape(who)}</div>"
                f"<div style='margin:8px 0 10px;line-height:1.5'>{html.escape(what)}</div>"
                f"<span style='background:#E3F7FE;color:{ui.NAVY};border-radius:999px;padding:2px 10px;"
                f"font-size:0.8rem;font-weight:600'>{html.escape(where)}</span>",
                unsafe_allow_html=True)

    left, right = st.columns(2, gap="medium")
    with left, st.container(key="card_why"):
        st.markdown("### Why only Paytm can do this")
        st.markdown(bullets(WHY_PAYTM), unsafe_allow_html=True)
    with right, st.container(key="card_privacy"):
        st.markdown("### Privacy")
        st.markdown(bullets(PRIVACY), unsafe_allow_html=True)

    left, right = st.columns(2, gap="medium")
    with left, st.container(key="card_counted"):
        st.markdown("### Counted vs. estimated")
        st.markdown(
            f"We only count a miss when we clearly hear the shopkeeper say “nahi hai”. Some get lost "
            f"(noisy shop, mic missed it), so we assume we catch **{config.CAPTURE_RATE:.0%}**.\n\n"
            f"- **Counted:** {counted:,} missed asks · ₹{rupees:,.0f}\n"
            f"- **Estimated real:** ≈ {est:,.0f} missed asks · ≈ ₹{est_rupees:,.0f}\n\n"
            f"Even if we catch only half, the map still shows **where** and **what**. That is what brands pay for.")
    with right, st.container(key="card_cost"):
        st.markdown("### Does it pay for itself?")
        st.markdown(
            f"- Speech to text: {config.AVG_TALK_SECONDS} s of talking × ₹{config.STT_RUPEES_PER_HOUR}/hour "
            f"= **₹{stt:.3f}**\n"
            f"- Reading the products (Sarvam-105b): **₹{llm:.3f}**\n"
            f"- **Per talking customer: ₹{per_customer:.2f}** · "
            f"{config.TALKING_CUSTOMERS_PER_DAY}/day → **₹{cost_month:,.0f} per shop per month**\n\n"
            f"Missed sales found per shop: **≈ ₹{found_month:,.0f} per month** (demo data, estimated). "
            f"Paytm earns from that demand through the 4 streams above.")
        st.caption("Sarvam prices checked 29 Nov 2026. Same sentence twice = no second call (cached).")

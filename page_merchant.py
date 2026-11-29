"""Page 2 - Merchant app: what customers asked for that the shop didn't have, the money it left on the table,
a one-tap restock order, and the upcoming-event alert (with a Hindi voice for the shopkeeper).
Labels are simple English on purpose (judges + mentors read this screen)."""
import math
from datetime import datetime
from urllib.parse import quote

import streamlit as st

import config
import ui
from events import card_text, restock_list, voice_file, voice_text
from outcome import load_all, price_of

PERIODS = ["Today", "This month", "All time"]


def pick_period(df, period):
    now = datetime.now()
    if period == "Today":
        return df[df["time"].dt.date == now.date()]
    if period == "This month":
        return df[(df["time"].dt.year == now.year) & (df["time"].dt.month == now.month)]
    return df


def missed_table(df):
    """One row per product that was asked for but not available, biggest money gap first."""
    lost = df[df["outcome"] == "LOST"].copy()
    if lost.empty:
        return lost
    lost["key"] = lost["product"].str.lower().str.strip()
    t = lost.groupby("key").agg(product=("product", "first"), category=("category", "first"),
                               times=("id", "count"), pcs=("qty", "sum"), rupees_lost=("amount", "sum"),
                               last=("time", "max"))
    return t.sort_values(["rupees_lost", "times"], ascending=False).reset_index(drop=True)


def order_qty(pcs):
    """Pieces to order: 2x the pieces customers asked for, at least 6."""
    return max(config.ORDER_MIN_QTY, math.ceil(pcs * config.ORDER_MULTIPLIER))


def draft_order(items, reason="Customers asked for these and we did not have them."):
    """items: [(product, qty)] -> message for the supplier."""
    lines = [f"Hello {config.DISTRIBUTOR_NAME},",
             f"Please send this stock to {config.SHOP_NAME}:", ""]
    for n, (product, qty) in enumerate(items, 1):
        lines.append(f"{n}. {product} - {qty} pcs")
    lines += ["", f"Paytm partner order: {config.PARTNER_DISCOUNT_PCT}% off.", f"{reason} Thank you!"]
    return "\n".join(lines)


def order_value(items):
    """Rough shelf value of an order [(product, qty)] in rupees."""
    return sum(price_of(p, "Other") * q for p, q in items)


def save_order(key, items, reason=None):
    st.session_state[key] = draft_order(items, reason) if reason else draft_order(items)
    st.session_state[f"{key}_value"] = order_value(items)


def show_order(text_key):
    """Editable order + WhatsApp / download buttons, for a draft saved in session_state[text_key]."""
    text = st.text_area("Order (you can edit it)", st.session_state[text_key], height=210, key=f"{text_key}_box")
    wa = f"https://wa.me/{config.DISTRIBUTOR_WHATSAPP}?text={quote(text)}"
    value = st.session_state.get(f"{text_key}_value", 0)
    if value:
        save = value * config.PARTNER_DISCOUNT_PCT / 100
        st.success(f"Paytm partner supplier: order ≈ ₹{value:,.0f} · **{config.PARTNER_DISCOUNT_PCT}% off = "
                   f"₹{save:,.0f} saved** · pay with Paytm")
    b1, b2 = st.columns(2)
    b1.link_button("Send on WhatsApp", wa, width="stretch")
    b2.download_button("Download (.txt)", text, file_name="order.txt", width="stretch", key=f"{text_key}_dl")


def event_alert():
    """Upcoming-event banner: what to stock extra, a Hindi voice alert, match order and stock loan."""
    try:
        items = restock_list()
    except Exception as e:
        st.caption(f"(event alert unavailable: {e})")
        return
    headline, body = card_text(items)
    with st.container(key="alert"):
        st.markdown(f"### {headline}")
        st.markdown(body + "  \n" + "  ·  ".join(f"**{p}** {q}" for p, q in items))
        a, b, c, _ = st.columns([1.4, 1.3, 1.3, 1.2])
        if a.button("🔊 Play voice alert (Hindi)", width="stretch"):
            try:
                st.session_state["alert_voice"] = voice_file(voice_text(items))
                st.session_state["play_alert"] = True
            except Exception as e:
                st.error(f"Could not make the voice alert: {e}")
        if b.button("📦 Create match order", width="stretch"):
            save_order("event_order", items, reason=f"Extra stock for the {config.EVENT['title']}.")
        if c.button("💰 Paytm stock loan", width="stretch"):
            st.session_state["loan"] = order_value(items)
        if st.session_state.get("loan"):
            amount = math.ceil(st.session_state["loan"] / 500) * 500
            st.markdown(
                f"<div style='background:rgba(255,255,255,0.14);border-radius:12px;padding:12px 16px;margin-top:8px'>"
                f"💰 <b>Pre-approved stock loan: ₹{amount:,}</b> for match stock · no paperwork · "
                f"repaid automatically from your Paytm payments in {config.LOAN_REPAY_DAYS} days."
                f"<br><span style='opacity:0.8;font-size:0.85rem'>Demo offer. Paytm's lending partners set the "
                f"real amount from the shop's payment history.</span></div>", unsafe_allow_html=True)
        if "alert_voice" in st.session_state:
            st.audio(st.session_state["alert_voice"], autoplay=st.session_state.pop("play_alert", False))
    if "event_order" in st.session_state:
        with st.container(key="card_event_order"):
            st.markdown("### 📦 Match order")
            show_order("event_order")


@st.fragment(run_every=config.REFRESH_SECONDS if config.LIVE_UPDATES else None)
def live_board(period):
    df = pick_period(load_all(), period)
    missed = missed_table(df)
    lost_rows = df[df["outcome"] == "LOST"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Misses", len(lost_rows), help="Times a customer asked for something you didn't have")
    c2.metric("Untapped revenue (approx.)", f"₹{int(lost_rows['amount'].sum()):,}",
              help="Shelf price × pieces of every missed item")
    rate = 100 * len(lost_rows) / len(df) if len(df) else 0
    c3.metric("Asks you couldn't serve", f"{rate:.0f}%",
              help="Out of every item customers asked for, how many you didn't have")
    if len(missed):
        top = missed.iloc[0]
        c4.metric("Restock first", top["product"], help=f"Biggest money gap: ₹{int(top['rupees_lost']):,} "
                                                       f"from {int(top['times'])} ask(s)")
    else:
        c4.metric("Restock first", "-")

    left, right = st.columns([3, 2], gap="large")
    with left:
        with st.container(key="card_missed"):
            st.markdown("### What to restock")
            st.caption("Items customers asked for that you didn't have. Biggest money gap first.")
            if missed.empty:
                st.info("No misses yet. They show up here when a customer asks for something you don't have.")
            else:
                st.dataframe(
                    missed[["product", "category", "times", "pcs", "rupees_lost"]], hide_index=True, width="stretch",
                    column_config={
                        "product": "Item", "category": "Category",
                        "times": st.column_config.NumberColumn("Times asked", format="%d"),
                        "pcs": st.column_config.NumberColumn("Pieces", format="%d"),
                        "rupees_lost": st.column_config.NumberColumn("Untapped revenue", format="₹%d"),
                    })
    with right:
        with st.container(key="card_live"):
            st.markdown("### Latest customers")
            st.caption("Every item asked for at the counter, newest first.")
            if df.empty:
                st.caption("Waiting for the first customer...")
            rows = "".join(f'<div class="nh-row"><span><span class="nh-time">{r.time:%H:%M}</span>'
                           f'<b>{str(r.qty) + "× " if r.qty > 1 else ""}{r.product}</b></span>'
                           f'{ui.badge(r.outcome, cash=not r.paid_amount)}</div>'
                           for r in df.sort_values("id", ascending=False).head(7).itertuples())
            st.markdown(f'<div class="nh-feed">{rows}</div>', unsafe_allow_html=True)


def render():
    ui.hero(2, "Merchant app", f"{config.SHOP_NAME} · what customers wanted that you didn't have, "
                               "and what to do about it")
    period = st.segmented_control("Period", PERIODS, default="Today", label_visibility="collapsed") or "Today"
    live_board(period)

    with st.container(key="card_order"):
        st.markdown("### 📦 Restock order")
        st.caption(f"One tap: an order for the missed items, sent to {config.DISTRIBUTOR_NAME}. "
                   f"Quantity = {config.ORDER_MULTIPLIER}x the pieces customers asked for "
                   f"(at least {config.ORDER_MIN_QTY}).")
        if st.button("Create restock order", type="primary"):
            missed_now = missed_table(pick_period(load_all(), period)).head(10)
            if len(missed_now):
                save_order("order", [(r.product, order_qty(r.pcs)) for r in missed_now.itertuples()])
            else:
                st.session_state["order"] = None
        if "order" in st.session_state:
            if st.session_state["order"] is None:
                st.info("No missed items, so nothing to order.")
            else:
                show_order("order")

    st.markdown("### Coming up near your shop")
    event_alert()

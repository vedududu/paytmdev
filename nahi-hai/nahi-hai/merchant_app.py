"""Phase 5: the merchant's screen. Missed items, rupees lost, and an "Order karo" button.

Run:   streamlit run merchant_app.py
Keep visit_detector.py running in another terminal; this screen updates by itself.
"""
import math
from datetime import datetime
from urllib.parse import quote

import streamlit as st

import config
from events import card_text, restock_list, voice_file, voice_text
from outcome import load_all

st.set_page_config(page_title="Nahi Hai - Merchant", page_icon="🛒", layout="wide")


def pick_period(df, period):
    if period == "Aaj (today)":
        return df[df["time"].dt.date == datetime.now().date()]
    return df


def missed_table(df):
    """One row per product that was asked for but not sold, most-missed first."""
    lost = df[df["outcome"] == "LOST"].copy()
    if lost.empty:
        return lost
    lost["key"] = lost["product"].str.lower().str.strip()
    t = lost.groupby("key").agg(product=("product", "first"), category=("category", "first"),
                               times=("id", "count"), price=("price", "first"), last=("time", "max"))
    t["rupees_lost"] = t["times"] * t["price"]
    return t.sort_values(["times", "rupees_lost"], ascending=False).reset_index(drop=True)


def order_qty(times):
    return max(config.ORDER_MIN_QTY, math.ceil(times * config.ORDER_MULTIPLIER))


def draft_order(items, reason="Customers maang rahe the, stock nahi tha."):
    """items: [(product, qty)] -> message for the distributor."""
    lines = [f"Namaste {config.DISTRIBUTOR_NAME} ji,",
             f"{config.SHOP_NAME} ke liye ye maal bhej dijiye:", ""]
    for n, (product, qty) in enumerate(items, 1):
        lines.append(f"{n}. {product} - {qty} pcs")
    lines += ["", f"{reason} Dhanyavaad!"]
    return "\n".join(lines)


def show_order(text_key):
    """Editable order + WhatsApp / download buttons, for a draft saved in session_state[text_key]."""
    text = st.text_area("Order (edit kar sakte hain)", st.session_state[text_key], height=230, key=f"{text_key}_box")
    wa = f"https://wa.me/{config.DISTRIBUTOR_WHATSAPP}?text={quote(text)}"
    b1, b2 = st.columns(2)
    b1.link_button("WhatsApp pe bhejo", wa, width="stretch")
    b2.download_button("Download (.txt)", text, file_name="order.txt", width="stretch", key=f"{text_key}_dl")


def event_alert():
    """Phase 7: match-day restock card with a Hindi voice alert."""
    try:
        items = restock_list()
    except Exception as e:
        st.caption(f"(event alert unavailable: {e})")
        return
    headline, body = card_text(items)
    with st.container(border=True):
        st.markdown(f"### {headline}")
        st.markdown(body + "  \n" + "  ·  ".join(f"**{p}** {q}" for p, q in items))
        a, b, _ = st.columns([1, 1, 3])
        if a.button("🔊 Suno", width="stretch"):
            try:
                st.session_state["alert_voice"] = voice_file(voice_text(items))
                st.session_state["play_alert"] = True
            except Exception as e:
                st.error(f"Voice nahi bana: {e}")
        if b.button("📦 Match ka order", width="stretch"):
            st.session_state["event_order"] = draft_order(items, reason=f"{config.EVENT['title']} ke liye extra stock.")
        if "alert_voice" in st.session_state:
            st.audio(st.session_state["alert_voice"], autoplay=st.session_state.pop("play_alert", False))
        if "event_order" in st.session_state:
            show_order("event_order")


# ---------------- page ----------------
st.title("🛒 Nahi Hai")
st.caption(f"{config.SHOP_NAME}  ·  jo customer ne maanga, par dukaan mein nahi tha")
event_alert()
period = st.radio("Dikhao", ["Aaj (today)", "Sab din (all days)"], horizontal=True, label_visibility="collapsed")


@st.fragment(run_every=config.REFRESH_SECONDS)
def live_board():
    df = pick_period(load_all(), period)
    missed = missed_table(df)
    lost_rows = df[df["outcome"] == "LOST"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Nahi tha (missed)", len(lost_rows))
    c2.metric("₹ lost", f"₹{int((lost_rows['price']).sum()):,}")
    c3.metric("Sabse zyada maanga", missed.iloc[0]["product"] if len(missed) else "-")
    c4.metric("Bika (sold)", int((df["outcome"] == "SOLD").sum()))

    left, right = st.columns([3, 2])
    with left:
        st.subheader("Kya stock karein")
        if missed.empty:
            st.info("Abhi tak koi missed item nahi. Customers ke aane par yahan dikhega.")
        else:
            st.dataframe(
                missed[["product", "category", "times", "rupees_lost"]], hide_index=True, width="stretch",
                column_config={
                    "product": "Item", "category": "Category",
                    "times": st.column_config.NumberColumn("Kitni baar maanga", format="%d"),
                    "rupees_lost": st.column_config.NumberColumn("₹ lost", format="₹%d"),
                })
    with right:
        st.subheader("Live counter")
        if df.empty:
            st.caption("Waiting for the first customer...")
        for r in df.sort_values("id", ascending=False).head(8).itertuples():
            badge = "✅ SOLD" if r.outcome == "SOLD" else "❌ NAHI THA"
            st.markdown(f"`{r.time:%H:%M}` **{r.product}** · {badge}")
        st.caption(f"Updates every {config.REFRESH_SECONDS}s · last {datetime.now():%H:%M:%S}")


live_board()

st.divider()
st.subheader("📦 Order karo")
st.caption(f"Missed items ka order, {config.DISTRIBUTOR_NAME} ke liye. "
           f"Quantity = {config.ORDER_MULTIPLIER}x jitni baar maanga (kam se kam {config.ORDER_MIN_QTY}).")

if st.button("Order karo", type="primary"):
    missed_now = missed_table(pick_period(load_all(), period)).head(10)
    st.session_state["order"] = (draft_order([(r.product, order_qty(r.times)) for r in missed_now.itertuples()])
                                 if len(missed_now) else None)

if "order" in st.session_state:
    if st.session_state["order"] is None:
        st.info("Koi missed item nahi, order ki zaroorat nahi.")
    else:
        show_order("order")

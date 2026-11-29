"""Page 1 - Counter: live camera + what BlindSpot understood from the last customer."""
from datetime import datetime

import streamlit as st

import config
import ui
from counter_engine import CounterEngine
from listener import USAGE
from outcome import load_all


@st.cache_resource(show_spinner="Starting camera and AI model...")
def get_engine():
    return CounterEngine()


def hhmm(t):
    return datetime.fromtimestamp(t).strftime("%H:%M:%S")


def pipeline(v):
    """The 5 steps of one visit -> tiles (icon, title, value, state)."""
    if v is None:
        return [("👀", "Camera", "Waiting for a customer...", "wait"),
                ("🎙️", "Heard (Sarvam Saaras)", "Mic turns on only during a visit", "wait"),
                ("🧠", "Wants (Sarvam-105b)", "-", "wait"),
                ("💳", "Paytm payment", "-", "wait"),
                ("📒", "Result", "-", "wait")]
    stage, note = v["stage"], v.get("note")
    dur = f" · {v['end'] - v['start']:.0f}s" if v.get("end") else " · at the counter now"
    cam = ("👀", "Camera", f"Customer at {hhmm(v['start'])}{dur}", "done")

    if v.get("heard"):
        heard = ("🎙️", "Heard (Sarvam Saaras)", f"“{v['heard']}”", "done")
    elif stage == "listening":
        heard = ("🎙️", "Heard (Sarvam Saaras)", "Listening..." if v.get("mic") else "Mic off", "active")
    elif stage == "hearing":
        heard = ("🎙️", "Heard (Sarvam Saaras)", "Turning speech into text...", "active")
    else:
        heard = ("🎙️", "Heard (Sarvam Saaras)", note or "-", "done")

    if v.get("items"):
        wants = ("🧠", "Wants (Sarvam-105b)", ", ".join(
            f"{str(i.get('qty', 1)) + '× ' if i.get('qty', 1) > 1 else ''}{i['product']}"
            + (" · “nahi hai”" if i.get("refused") else "") for i in v["items"]), "done")
    elif stage == "understanding":
        wants = ("🧠", "Wants (Sarvam-105b)", "Finding the product...", "active")
    elif stage == "done" and v.get("heard"):
        wants = ("🧠", "Wants (Sarvam-105b)", note or "No product asked for", "done")
    else:
        wants = ("🧠", "Wants (Sarvam-105b)", "-", "wait")

    if v.get("paid"):
        pay = ("💳", "Paytm payment", f"₹{v['paid']:g} received", "done")
    elif stage == "deciding":
        pay = ("💳", "Paytm payment", "Checking for a payment...", "active")
    elif v.get("result"):
        pay = ("💳", "Paytm payment", "No Paytm payment (cash?)", "done")
    else:
        pay = ("💳", "Paytm payment", "None yet", "active" if stage == "listening" else "wait")

    if v.get("result"):
        lost = [i["product"] for i in v.get("items", []) if i.get("outcome") == "LOST"]
        sold = [i["product"] for i in v.get("items", []) if i.get("outcome") == "SOLD"]
        parts = []
        if lost:
            parts.append(f"❌ MISSED: {', '.join(lost)} · ₹{v.get('rupees_lost', 0):,} untapped")
        if sold:
            parts.append(f"✅ SOLD{'' if v.get('paid') else ' (cash)'}: {', '.join(sold)}")
        res = ("❌" if lost else "✅", "Result", " | ".join(parts), "lost" if lost else "sold")
    else:
        res = ("📒", "Result", "-", "wait")
    return [cam, heard, wants, pay, res]


@st.fragment(run_every=1 if config.LIVE_UPDATES else None)
def camera_status(engine):
    snap = engine.snapshot()
    if snap["paused"]:
        ui.status_pill(False, "Paused · camera off · mic off")
    elif snap["in_visit"]:
        ui.status_pill(True, "Customer at counter · mic ON" + (" (simulated)" if snap["simulate"] else ""))
    else:
        ui.status_pill(False, "Watching · counter empty · mic off")
    if snap["camera_note"] and not snap["paused"]:
        st.caption(snap["camera_note"])


def camera_video(engine):
    """The browser plays the camera as a video stream by itself: smooth, and no page refreshes."""
    if engine.stream_port:
        st.markdown(f'<img src="http://localhost:{engine.stream_port}/stream" alt="Counter camera" '
                    f'style="width:100%; border-radius:12px; display:block; background:#EEF2F6; aspect-ratio:4/3;">',
                    unsafe_allow_html=True)
    else:   # stream could not start: show a still picture instead
        snap = engine.snapshot()
        if snap["jpeg"]:
            st.image(snap["jpeg"], width="stretch")


@st.fragment
def controls(engine):
    a, b, c = st.columns(3)
    # on_click runs before the page redraws, so labels are right straight away
    if engine.paused:
        a.button("▶ Start counter", type="primary", width="stretch", on_click=engine.toggle_pause,
                 help="Turns the camera on. The mic turns on only while a customer is at the counter.")
    else:
        a.button("⏸ Pause counter", width="stretch", on_click=engine.toggle_pause,
                 help="Camera and mic off. Ends the current visit.")
    b.button("🚶 Customer leaves" if engine.simulate else "🧍 Simulate customer", width="stretch",
             on_click=engine.toggle_simulate, disabled=engine.paused,
             help="Acts as if the camera saw someone (for demos)")
    if c.button(f"💳 ₹{config.DEMO_PAYMENT_AMOUNT} Paytm payment", width="stretch",
                on_click=engine.pay, help="Stands in for the Paytm Soundbox payment signal"):
        st.toast(f"₹{config.DEMO_PAYMENT_AMOUNT} received on Paytm", icon="💳")


@st.fragment(run_every=1 if config.LIVE_UPDATES else None)
def visit_panel(engine):
    snap = engine.snapshot()
    st.markdown("### Last customer")
    ui.tiles(pipeline(snap["visit"]))
    st.caption(f"Only the talking is sent to Sarvam (silence is cut out), max {config.MAX_AUDIO_SECONDS} s "
               "per visit. A visit where nobody speaks costs nothing.")


@st.fragment(run_every=5 if config.LIVE_UPDATES else None)
def today_strip():
    df = load_all()
    df = df[df["time"].dt.date == datetime.now().date()]
    lost = df[df["outcome"] == "LOST"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Misses today", len(lost))
    c2.metric("Untapped revenue today", f"₹{int(lost['amount'].sum()):,}")
    c3.metric("Sold today", int((df["outcome"] == "SOLD").sum()))
    secs = int(USAGE["seconds"])
    c4.metric("Audio sent to Sarvam", f"{secs // 60}:{secs % 60:02d}",
              help=f"{USAGE['calls']} call(s) since the app started. Only talking is sent, never silence.")


def render():
    ui.hero(1, "At the counter", "Camera + mic catch every “nahi hai” on their own. The shopkeeper does nothing.")
    engine = get_engine()
    left, right = st.columns([1.2, 1], gap="large")
    with left:
        with st.container(key="card_camera"):
            camera_status(engine)
            camera_video(engine)
            controls(engine)
    with right:
        with st.container(key="card_visit"):
            visit_panel(engine)
    today_strip()
    st.caption("Privacy: counts people, never recognises faces · mic only during a visit · "
               "audio deleted after reading · only product names are kept.")

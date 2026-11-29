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
    if config.CLOUD:
        c4.metric("Visits you ran", st.session_state.get("cloud_visits", 0))
        return
    secs = int(USAGE["seconds"])
    c4.metric("Audio sent to Sarvam", f"{secs // 60}:{secs % 60:02d}",
              help=f"{USAGE['calls']} call(s) since the app started. Only talking is sent, never silence.")


EXAMPLES = [
    "Bhaiya, Pepsi hai? Nahi hai. Kurkure de do.",
    "Diet Coke hai? Nahi hai.",
    "Do Maggi aur ek Parle-G dena.",
    "Dolo 650 milega? Nahi hai bhaiya, khatam ho gaya.",
    "Black wala Pepsi hai kya? Nahi hai. Thums Up de do.",
]


def run_typed_visit(text, paid):
    """Online demo: run what the customer 'said' through the same pipeline as a real visit (no mic needed)."""
    import time
    from outcome import price_of
    from payments import PaymentFeed
    from visit_detector import process_visit
    now = time.time()
    start, end = now - 20, now - config.PAYMENT_GRACE_SECONDS - 1   # visit already over: no waiting
    feed = PaymentFeed()
    if paid:
        feed.record(config.DEMO_PAYMENT_AMOUNT, start + 5)
    v = {"start": start, "end": end, "stage": "hearing", "mic": True}

    def report(kind, _start, msg, **data):
        if kind == "heard":
            v.update(heard=data["heard"], stage="understanding")
        elif kind == "wants":
            v.update(items=data["items"], stage="deciding" if data["items"] else "done")
            if not data["items"]:
                v["note"] = "No product asked for"
        elif kind == "result":
            v.update(result=data["result"], paid=data["paid"], stage="done", items=data["items"],
                     rupees_lost=sum(price_of(i["product"], i["category"]) * i.get("qty", 1)
                                     for i in data["items"] if i["outcome"] == "LOST"))
        else:
            v.update(stage="done", note=msg)

    process_visit(start, end, audio=text, payments=feed, report=report)
    return v


def render_cloud():
    """Online version of tab 1: no camera or mic on a server, so you type what was said at the counter."""
    ui.hero(1, "At the counter", "Online demo: type what was said at the counter. On a shop's Paytm Soundbox "
                                 "this comes from the mic, and the shopkeeper does nothing.")
    used = st.session_state.setdefault("cloud_visits", 0)
    left, right = st.columns([1.2, 1], gap="large")
    with left, st.container(key="card_camera"):
        st.markdown("### A customer at the counter")
        example = st.selectbox("Pick an example", EXAMPLES, index=0)
        text = st.text_area("What was said (Hinglish is fine)", example, height=90, key=f"said_{example}")
        paid = st.checkbox(f"Customer paid ₹{config.DEMO_PAYMENT_AMOUNT} on Paytm", value=True)
        left_n = config.CLOUD_MAX_VISITS - used
        if st.button("▶ Run this visit", type="primary", disabled=left_n <= 0 or not text.strip()):
            with st.spinner("Sarvam is reading what was said..."):
                st.session_state["cloud_visit"] = run_typed_visit(text, paid)
            st.session_state["cloud_visits"] = used + 1
            st.rerun()
        st.caption(f"{max(left_n, 0)} visit(s) left in this online demo. Same sentence twice = no new AI call.")
    with right, st.container(key="card_visit"):
        st.markdown("### Last customer")
        ui.tiles(pipeline(st.session_state.get("cloud_visit")))
    today_strip()
    st.caption("Privacy: counts people, never recognises faces · mic only during a visit · "
               "audio deleted after reading · only product names are kept.")


def render():
    if config.CLOUD:
        return render_cloud()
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

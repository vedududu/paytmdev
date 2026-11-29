"""Phase 8 test: the one-window app loads, all 3 pages work, Simulate customer runs a visit.

    python test_app.py
Runs with the camera OFF (uses the Simulate button). No Sarvam credits (a silent visit is skipped).
"""
import os
import tempfile
import time

from streamlit.testing.v1 import AppTest

import config

config.CAMERA_INDEX = -1   # camera off for the test
_tmp = tempfile.mkdtemp()  # test visits go here, not into your real logs
config.DB_PATH = os.path.join(_tmp, "test.db")
config.VISITS_LOG = os.path.join(_tmp, "visits.csv")
config.TRANSCRIPTS_LOG = os.path.join(_tmp, "transcripts.csv")

checks = []


def ok(name, cond):
    checks.append((name, bool(cond)))


at = AppTest.from_file("app.py", default_timeout=60).run()
ok("App opens on the Counter page", not at.exception and any("At the counter" in m.value for m in at.markdown))

import page_counter  # noqa: E402
engine = page_counter.get_engine()
time.sleep(1)


def click(app, label):
    next(b for b in app.button if b.label == label).click().run()


ok("App starts paused (camera + mic off)", engine.snapshot()["paused"])
sim = next(b for b in at.button if b.label == "🧍 Simulate customer")
ok("Simulate is disabled while paused", sim.disabled)
click(at, "▶ Start counter")
time.sleep(0.5)
ok("Start counter un-pauses", not engine.snapshot()["paused"])
click(at, "🧍 Simulate customer")
time.sleep(config.ENTER_SECONDS + 1)
ok("Simulate customer starts a visit", engine.snapshot()["in_visit"])
ok("Camera frame is shown (placeholder when camera is off)", engine.snapshot()["jpeg"] is not None)
click(at, f"💳 ₹{config.DEMO_PAYMENT_AMOUNT} Paytm payment")
ok("Payment button works", not at.exception and engine.snapshot()["visit"]["paid"] == config.DEMO_PAYMENT_AMOUNT)
click(at, "🚶 Customer leaves")
time.sleep(config.EXIT_SECONDS + 2)
v = engine.snapshot()["visit"]
ok("Visit ends after the customer leaves", not engine.snapshot()["in_visit"] and v.get("end"))
ok("Pipeline tiles render", len(page_counter.pipeline(v)) == 5)
click(at, "🧍 Simulate customer")
time.sleep(config.ENTER_SECONDS + 1)
click(at, "⏸ Pause counter")
time.sleep(1)
s = engine.snapshot()
ok("Pause ends the visit and turns everything off", s["paused"] and not s["in_visit"] and not s["simulate"])
engine.stop()

for name, page in [("Merchant", "page_merchant"), ("Paytm", "page_paytm"), ("How Paytm earns", "page_earn")]:
    p = AppTest.from_string(f"import ui, {page}\nui.apply_theme()\n{page}.render()", default_timeout=60).run()
    ok(f"{name} page loads", not p.exception)
    if name == "Merchant":
        click(p, "🔊 Play voice alert (Hindi)")
        ok("Merchant: voice alert plays the saved voice", not p.exception and len(p.get("audio")) > 0)
        click(p, "Create restock order")
        ok("Merchant: restock order works", not p.exception)
        click(p, "📦 Create match order")
        ok("Merchant: match order shows the partner 5% off",
           not p.exception and any("% off" in s.value for s in p.success))
        click(p, "💰 Paytm stock loan")
        ok("Merchant: stock loan offer shows", not p.exception
           and any("Pre-approved stock loan" in m.value for m in p.markdown))
    elif name == "Paytm":
        ok("Paytm: live map view is embedded", len(p.get("iframe")) > 0)
        p.selectbox[0].set_value("Pepsi Black").run()
        ok("Paytm: Pepsi Black shows the campaign check", not p.exception
           and any("Campaign check" in m.value for m in p.markdown))
        p.get("button_group")[0].set_value("Pharmacy").run()
        ok("Paytm: Pharmacy sector works", not p.exception)
    else:
        ok("How Paytm earns: shows the 4 ways + cost", not p.exception and len(p.metric) == 4
           and any("4 ways Paytm earns" in m.value for m in p.markdown))

m = AppTest.from_string("import ui, page_merchant\nui.apply_theme()\npage_merchant.render()", default_timeout=60).run()
m.get("button_group")[0].set_value("This month").run()
ok("Merchant: this-month period works", not m.exception)

for name, good in checks:
    print(f"{'PASS' if good else 'FAIL'}  {name}")
print(f"\n{sum(g for _, g in checks)}/{len(checks)} passed")

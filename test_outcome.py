"""Phase 4 + Phase 8 quick test (no camera, no mic, no API credits): fake visits -> SOLD / LOST rows.

    python test_outcome.py
Rule per item: shopkeeper said "nahi hai" -> LOST, otherwise SOLD (Paytm payment, or cash if none).
Uses a throwaway database, so your real log in data/nahi_hai.db is not touched.
"""
import os
import sqlite3
import tempfile
import time

import config

config.DB_PATH = os.path.join(tempfile.mkdtemp(), "test.db")

import outcome  # noqa: E402
import visit_detector as vd  # noqa: E402
from payments import PaymentFeed  # noqa: E402

PEPSI_NO = {"product": "Pepsi", "category": "Cold drinks", "qty": 1, "refused": True}
KURKURE = {"product": "Kurkure", "category": "Snacks", "qty": 1, "refused": False}
KURKURE_2 = dict(KURKURE, qty=2)

vd.audio_to_text = lambda audio: "test visit"   # pretend Sarvam heard something
vd.log_transcript = lambda *a: None             # don't touch the real transcripts file

now = time.time()
# (name, what the AI found, payment time relative to visit start or None, expected rows [(product, outcome, paid, qty)])
CASES = [
    ("Pepsi 'nahi hai', no payment", [PEPSI_NO], None, [("Pepsi", "LOST", 0, 1)]),
    ("Pepsi 'nahi hai', customer still paid (for something else)", [PEPSI_NO], 2, [("Pepsi", "LOST", 20, 1)]),
    ("Kurkure, paid on Paytm during visit", [KURKURE], 2, [("Kurkure", "SOLD", 20, 1)]),
    ("Kurkure, paid 3 s after leaving (grace)", [KURKURE], 4 + 3, [("Kurkure", "SOLD", 20, 1)]),
    ("Kurkure, no Paytm payment = cash sale, NOT lost", [KURKURE], None, [("Kurkure", "SOLD", 0, 1)]),
    ("Payment before this customer came = cash sale", [KURKURE], -30, [("Kurkure", "SOLD", 0, 1)]),
    ("Pepsi 'nahi hai' + 2 Kurkure paid -> Pepsi LOST, Kurkure SOLD", [PEPSI_NO, KURKURE_2], 2,
     [("Pepsi", "LOST", 20, 1), ("Kurkure", "SOLD", 20, 2)]),
]

passed = 0
for n, (name, items, pay_at, expected) in enumerate(CASES):
    vd.extract_products = lambda text, items=items: items
    start = now - 200 + n * 20   # visits in the past, so no waiting for the grace period
    end = start + 4
    feed = PaymentFeed()
    if pay_at is not None:
        feed.record(20, start + pay_at)
    vd.process_visit(start, end, audio=None, payments=feed, report=lambda *a, **k: None)
    con = sqlite3.connect(config.DB_PATH)
    got = con.execute("SELECT product, outcome, paid_amount, qty FROM asks WHERE visit_start = ? ORDER BY id",
                      (outcome.datetime.fromtimestamp(start).isoformat(timespec="seconds"),)).fetchall()
    con.close()
    got = [(p, o, int(paid), q) for p, o, paid, q in got]
    ok = got == expected
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {name}\n      -> {got}" + ("" if ok else f"\n      expected {expected}"))

# an old log (made before Phase 8, no qty/refused columns) still opens and gets the new columns
old = os.path.join(tempfile.mkdtemp(), "old.db")
con = sqlite3.connect(old)
con.execute("CREATE TABLE asks (id INTEGER PRIMARY KEY AUTOINCREMENT, visit_start TEXT, visit_end TEXT, heard TEXT,"
            " product TEXT, category TEXT, outcome TEXT, paid_amount REAL)")
con.execute("INSERT INTO asks (visit_start, product, category, outcome, paid_amount)"
            " VALUES ('2026-11-28T16:00:00', 'Maggi', 'Instant food', 'LOST', 0)")
con.commit()
con.close()
config.DB_PATH = old
df = outcome.load_all()
ok = list(df["qty"]) == [1] and list(df["amount"]) == [14]
passed += ok
print(f"{'PASS' if ok else 'FAIL'}  Old log (before Phase 8) still loads, qty = 1")

total = len(CASES) + 1
print(f"\n{passed}/{total} passed" + ("  - Phase 8 SOLD/LOST test passed" if passed == total else ""))

"""Phase 4 quick test (no camera, no mic, no API credits): fake visits -> SOLD / LOST rows.

    python test_outcome.py
Uses a throwaway database, so your real log in data/nahi_hai.db is not touched.
Needs test_understand.py to have run once (it reuses those saved answers).
"""
import os
import sqlite3
import tempfile
import time

import config

config.DB_PATH = os.path.join(tempfile.mkdtemp(), "test.db")

import visit_detector as vd  # noqa: E402
from payments import PaymentFeed  # noqa: E402

SENTENCE = "Hello bhaiya, black wala Pepsi hai? Nahi hai."
vd.audio_to_text = lambda audio: SENTENCE   # pretend Sarvam heard this
vd.log_transcript = lambda *a: None          # don't touch the real transcripts file

now = time.time()
# (name, payment time relative to visit start or None, expected)
CASES = [
    ("no payment", None, "LOST"),
    ("paid during visit", 2, "SOLD"),
    ("paid 3 s after leaving (grace)", 4 + 3, "SOLD"),
    ("payment was before this customer came", -30, "LOST"),
]

passed = 0
for n, (name, pay_at, expected) in enumerate(CASES):
    start = now - 100 + n * 20   # visits in the past, so no waiting for the grace period
    end = start + 4
    feed = PaymentFeed()
    if pay_at is not None:
        feed.record(20, start + pay_at)
    vd.process_visit(start, end, audio=None, payments=feed)
    con = sqlite3.connect(config.DB_PATH)
    got = con.execute("SELECT outcome FROM asks ORDER BY id DESC LIMIT 1").fetchone()[0]
    con.close()
    ok = got == expected
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {got} (expected {expected})\n")

print(f"{passed}/{len(CASES)} passed")

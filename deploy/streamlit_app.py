"""BlindSpot online demo (Streamlit Community Cloud).

Deploy: share.streamlit.io -> New app -> repo vedududu/paytmdev, branch main, main file deploy/streamlit_app.py
        -> Advanced settings -> Secrets:   SARVAM_API_KEY = "your key"
Uses deploy/requirements.txt (light: no camera AI). No camera or mic on a server, so tab 1 takes typed visits.
The laptop demo (start_demo.bat) is unchanged.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)                      # data/, assets/ and .streamlit/ are found from the repo root
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
os.environ["BLINDSPOT_CLOUD"] = "1"
os.environ.setdefault("NAHI_HAI_CAMERA", "-1")

import outcome  # noqa: E402


def seed_shop():
    """A fresh server has an empty sales log: add a few sample visits so the Merchant tab has something to show."""
    con = outcome._connect()
    n = con.execute("SELECT COUNT(*) FROM asks").fetchone()[0]
    con.close()
    if n:
        return
    now = time.time()
    item = lambda p, c, q=1, r=False: {"product": p, "category": c, "qty": q, "refused": r}
    visits = [  # (hours ago, what was said, items, paid)
        (3, "Pepsi Black hai? Nahi hai.", [item("Pepsi Black", "Cold drinks", 1, True)], 0),
        (2.5, "Do Maggi dena.", [item("Maggi", "Instant food", 2)], 28),
        (2, "Diet Coke hai? Nahi hai. Kurkure de do.",
         [item("Diet Coke", "Cold drinks", 1, True), item("Kurkure", "Snacks")], 20),
        (1.5, "Dolo 650 milega? Nahi hai.", [item("Dolo 650", "Medicines", 1, True)], 0),
        (1, "Ek Parle-G aur Amul Taaza.", [item("Parle-G", "Biscuits"), item("Amul Taaza", "Dairy")], 0),
        (0.5, "Black wala Pepsi hai? Nahi hai.", [item("Pepsi Black", "Cold drinks", 2, True)], 0),
    ]
    for hours, said, items, paid in visits:
        start = now - hours * 3600
        outcome.save_visit(start, start + 40, said, items, paid)


seed_shop()

import runpy  # noqa: E402

runpy.run_path(os.path.join(ROOT, "app.py"), run_name="__main__")

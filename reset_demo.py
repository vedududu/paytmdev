"""Phase 8: start the demo with clean screens.

    python reset_demo.py

Moves today's test data (sales log, transcripts, visits) into data/backup_<time>/ - nothing is deleted -
and rebuilds the 200 demo shops so their "last 7 days" end today.
Keeps the saved Sarvam answers and the voice file, so the demo still costs no extra credits.
Close the camera and both screens first.
"""
import os
import shutil
from datetime import datetime

import config
import fake_shops

TO_CLEAR = [config.DB_PATH, config.TRANSCRIPTS_LOG, config.VISITS_LOG]

backup = os.path.join("data", "backup_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
moved = []
for path in TO_CLEAR:
    if os.path.exists(path):
        os.makedirs(backup, exist_ok=True)
        try:
            shutil.move(path, os.path.join(backup, os.path.basename(path)))
            moved.append(path)
        except PermissionError:
            raise SystemExit(f"{path} is in use. Close the camera window and both screens, then run this again.")

print(f"Moved to {backup}: {', '.join(moved)}" if moved else "Nothing to clear - already clean.")
try:
    fake_shops.build()
except PermissionError:
    raise SystemExit("The Paytm screen is still open. Close it and run this again.")
print("Rebuilt 200 demo shops (last 7 days end today).")
print("Ready: double-click start_demo.bat")

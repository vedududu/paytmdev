"""Phase 7 quick test: alert card + voice + match order on the merchant screen.

    python test_events.py
The first run makes the voice file (1 Sarvam call); after that it's free.
"""
import os

import soundfile as sf
from streamlit.testing.v1 import AppTest

from events import restock_list, voice_file, voice_text

checks = []
items = restock_list()
checks.append(("Restock list has items", len(items) > 0))
checks.append(("Quantities are packs of 6", all(q % 6 == 0 and q >= 6 for _, q in items)))
path = voice_file(voice_text(items))
checks.append(("Hindi voice file is a real recording (>3 s)", sf.info(path).duration > 3))

at = AppTest.from_file(os.path.join(os.path.dirname(os.path.abspath(__file__)), "merchant_app.py"),
                       default_timeout=60).run()
checks.append(("Merchant screen loads", not at.exception))
checks.append(("Alert card is shown", any("IPL match" in m.value for m in at.markdown)))


def click(label):
    next(b for b in at.button if b.label == label).click().run()


click("🔊 Suno")
checks.append(("Suno button works", not at.exception))
checks.append(("Voice player appears", len(at.get("audio")) > 0))
click("📦 Match ka order")
checks.append(("Match order is drafted", not at.exception and any("extra stock" in t.value for t in at.text_area)))
click("Order karo")
checks.append(("Phase 5 'Order karo' still works", not at.exception))

for name, ok in checks:
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
print(f"\n{sum(ok for _, ok in checks)}/{len(checks)} passed")

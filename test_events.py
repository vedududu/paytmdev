"""Phase 7 quick test: alert card + voice + match order on the merchant screen.

    python test_events.py
The first run makes the voice file (1 Sarvam call); after that it's free.
"""
import soundfile as sf
from streamlit.testing.v1 import AppTest

from events import restock_list, voice_file, voice_text

checks = []
items = restock_list()
checks.append(("Restock list has items", len(items) > 0))
checks.append(("Quantities are packs of 6", all(q % 6 == 0 and q >= 6 for _, q in items)))
path = voice_file(voice_text(items))
checks.append(("Hindi voice file is a real recording (>3 s)", sf.info(path).duration > 3))

at = AppTest.from_string("import ui, page_merchant\nui.apply_theme()\npage_merchant.render()",
                         default_timeout=60).run()
checks.append(("Merchant screen loads", not at.exception))
checks.append(("Alert card is shown", any("IPL match" in m.value for m in at.markdown)))


def click(label):
    next(b for b in at.button if b.label == label).click().run()


click("🔊 Play voice alert (Hindi)")
checks.append(("Voice alert button works", not at.exception))
checks.append(("Voice player appears", len(at.get("audio")) > 0))
click("📦 Create match order")
checks.append(("Match order is drafted", not at.exception and any("extra stock" in t.value.lower() for t in at.text_area)))
click("Create restock order")
checks.append(("Phase 5 restock order still works", not at.exception))

for name, ok in checks:
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
print(f"\n{sum(ok for _, ok in checks)}/{len(checks)} passed")

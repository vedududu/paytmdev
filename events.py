"""Phase 7: event alert - a big match nearby -> restock suggestion + Hindi voice (Sarvam Bulbul).

    python events.py     # print the alert and make/save the voice file
"""
import base64
import hashlib
import io
import math
import os

from dotenv import load_dotenv

import config

load_dotenv()

HINDI_CATEGORY = {"Cold drinks": "कोल्ड ड्रिंक", "Snacks": "स्नैक्स", "Instant food": "मैगी नूडल्स",
                  "Biscuits": "बिस्किट", "Chocolates": "चॉकलेट", "Dairy": "दूध दही"}
HINDI_TIMES = {2: "दो", 3: "तीन", 4: "चार", 5: "पाँच"}


def restock_list(event=None):
    """[(product, qty)]: usual daily asks at a shop in the event's area x match-day boost, rounded up to 6s."""
    from paytm_data import LIVE_SHOP_ID, load
    event = event or config.EVENT
    shops, demand = load()
    d = demand[(demand["area"] == event["area"]) & (demand["shop_id"] != LIVE_SHOP_ID)
               & demand["category"].isin(list(event["boost"]))]
    n_shops = int(((shops["area"] == event["area"]) & (shops["shop_id"] != LIVE_SHOP_ID)).sum())
    per_day = d.groupby(["product", "category"])["asked"].sum() / (n_shops * config.DEMO_DAYS)
    items = []
    for (product, category), daily in per_day.sort_values(ascending=False).head(event["top_n"]).items():
        qty = math.ceil(daily * event["boost"][category] / 6) * 6
        items.append((product, max(6, qty)))
    return items


def boost_words(event):
    times = max(event["boost"].values())
    cats = list(event["boost"])
    return times, cats


def card_text(items, event=None):
    """(headline, body) for the merchant screen, in simple English (the voice alert stays Hindi)."""
    event = event or config.EVENT
    times, cats = boost_words(event)
    headline = f"⚡ {event['title']} {event['when']} at {event['venue']} · {event['crowd']:,} people"
    body = f"Expect about {times}x the usual demand for {' and '.join(c.lower() for c in cats)}. Stock up today:"
    return headline, body


def voice_text(items, event=None):
    """What the voice says: Hindi in Devanagari (best for Bulbul), brand names in English."""
    event = event or config.EVENT
    times, cats = boost_words(event)
    cat_hi = " और ".join(HINDI_CATEGORY.get(c, c) for c in cats)
    stock = ", ".join(f"{p} {q}" for p, q in items)
    return (f"{event['voice_intro']} {cat_hi} की माँग {HINDI_TIMES.get(times, times)} गुना बढ़ेगी। "
            f"आज ही स्टॉक कर लीजिए: {stock}।")


def voice_file(text):
    """Path to a .wav of `text` spoken by Bulbul. Made once per text, then reused (no credits, works offline)."""
    os.makedirs(config.ALERTS_DIR, exist_ok=True)
    key = hashlib.sha1(f"{config.TTS_MODEL}|{config.TTS_SPEAKER}|{text}".encode()).hexdigest()[:12]
    path = os.path.join(config.ALERTS_DIR, f"alert_{key}.wav")
    if os.path.exists(path):
        return path
    import numpy as np
    import soundfile as sf
    from sarvamai import SarvamAI
    client = SarvamAI(api_subscription_key=os.getenv("SARVAM_API_KEY"))
    r = client.text_to_speech.convert(text=text, language_code="hi-IN", model=config.TTS_MODEL,
                                      speaker=config.TTS_SPEAKER, enable_preprocessing=True)
    parts, rate = [], None
    for chunk in r.audios:   # usually one piece; join them properly if Sarvam splits it
        audio, rate = sf.read(io.BytesIO(base64.b64decode(chunk)))
        parts.append(audio)
    sf.write(path, np.concatenate(parts), rate)
    return path


if __name__ == "__main__":
    items = restock_list()
    headline, body = card_text(items)
    print(headline)
    print(body)
    for p, q in items:
        print(f"  {p}: {q}")
    text = voice_text(items)
    print("\nVOICE:", text)
    print("Saved:", voice_file(text))

"""Phase 3: turn what the customer said into product names + categories (Sarvam sarvam-105b).

    from understand import extract_products
    extract_products("Hello bhaiya, black wala Pepsi hai? Nahi hai.")
    -> [{"product": "Pepsi Black", "category": "Cold drinks"}]

Answers are cached in data/understand_cache.json, so the same sentence never costs credits twice.
"""
import json
import os
import re

from dotenv import load_dotenv

import config

load_dotenv()

PROMPT = f"""You read conversations at an Indian kirana (corner shop) counter. The text is a speech
transcript, often Hinglish written in Roman letters, and may also contain the shopkeeper's reply.

List every product the CUSTOMER asked for.
- Use the standard name as sold in Indian shops, brand first, then variant:
  "black wala Pepsi" -> "Pepsi Black", "parle ji" -> "Parle-G", "thumsup" -> "Thums Up".
- No brand mentioned -> plain English name: "doodh" -> "Milk", "anda" -> "Eggs".
- Leave out quantity and pack size ("do", "half litre", "chhota packet").
- Ignore greetings, prices, change/chhutta, and anything the shopkeeper says.
- Nothing asked for -> empty list.
- category must be one of: {", ".join(config.CATEGORIES)}.

Reply with ONLY JSON like {{"items": [{{"product": "Pepsi Black", "category": "Cold drinks"}}]}}"""

# Note: Sarvam's strict "json_schema" mode returned empty lists in testing; plain JSON mode works.


def _load_cache():
    if os.path.exists(config.UNDERSTAND_CACHE):
        with open(config.UNDERSTAND_CACHE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def _save_cache(cache):
    os.makedirs(os.path.dirname(config.UNDERSTAND_CACHE), exist_ok=True)
    with open(config.UNDERSTAND_CACHE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=1)


def _ask_sarvam(text):
    from sarvamai import SarvamAI
    client = SarvamAI(api_subscription_key=os.getenv("SARVAM_API_KEY"))
    r = client.chat.completions(
        model=config.LLM_MODEL,
        messages=[{"role": "system", "content": PROMPT}, {"role": "user", "content": text}],
        response_format={"type": "json_object"},
        temperature=0, reasoning_effort="low", max_tokens=1500)
    raw = r.choices[0].message.content or ""
    match = re.search(r"\{.*\}", raw, re.S)  # in case the model wraps the JSON in extra text
    if not match:
        raise RuntimeError(f"Sarvam did not return JSON: {raw[:200]!r}")
    items = json.loads(match.group(0)).get("items", [])
    return [{"product": i["product"].strip(),
             "category": i["category"] if i.get("category") in config.CATEGORIES else "Other"}
            for i in items if i.get("product", "").strip()]


def extract_products(text, use_cache=True):
    """Text -> list of {"product", "category"}. Empty list if nothing was asked for."""
    if not text or not text.strip():
        return []
    key = " ".join(text.lower().split())
    cache = _load_cache() if use_cache else {}
    if key in cache:
        return cache[key]
    items = _ask_sarvam(text)
    cache = _load_cache()
    cache[key] = items
    _save_cache(cache)
    return items


def describe(items):
    return ", ".join(f"{i['product']} ({i['category']})" for i in items) or "nothing"


if __name__ == "__main__":
    import sys
    sentence = " ".join(sys.argv[1:]) or input("Type what the customer said: ")
    print("WANTS:", describe(extract_products(sentence)))

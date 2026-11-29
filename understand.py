"""Phase 3: turn what the customer said into product names + categories (Sarvam sarvam-105b).

    from understand import extract_products
    extract_products("Hello bhaiya, black wala Pepsi hai? Nahi hai.")
    -> [{"product": "Pepsi Black", "category": "Cold drinks", "qty": 1, "refused": True}]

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

List every product the CUSTOMER asked for or asked about, WHETHER OR NOT THE SHOP HAD IT.
Products the shopkeeper said are not available ("nahi hai", "khatam ho gaya", "abhi nahi") are the MOST
important ones - never leave them out. "X hai?" / "X milega?" / "X dena" all count as asking for X.
- Use the standard name as sold in Indian shops, brand first, then variant:
  "black wala Pepsi" -> "Pepsi Black", "parle ji" -> "Parle-G", "thumsup" -> "Thums Up", "coke" -> "Coca-Cola".
- If the customer first says a general name and then a specific one ("Coke hai? Diet Coke"), list only the specific one.
- No brand mentioned -> plain English name: "doodh" -> "Milk", "anda" -> "Eggs".
- qty = how many pieces the customer wanted. A number word BEFORE the product: "ek" 1, "do" 2, "teen" 3,
  "char" 4, "paanch" 5 ("do Maggi" -> 2). Not said -> 1. "de do" / "dedo" / "dena" mean "give", NOT a number
  ("Kurkure de do" -> 1). Pack size is not a quantity ("half litre", "chhota packet" -> 1).
- refused = true only if the shopkeeper said THAT item is not available ("nahi hai", "khatam", "nahi milega").
  Otherwise false.
- Ignore greetings, prices and change/chhutta ("chhutta nahi hai" is about money, not a product).
  The shopkeeper's words only tell you about availability; they never add new products.
- Nothing asked for -> empty list.
- category must be one of: {", ".join(config.CATEGORIES)}.

Examples:
"Diet Coke hai, nahi hai." -> {{"items": [{{"product": "Diet Coke", "category": "Cold drinks", "qty": 1, "refused": true}}]}}
"Pepsi hai kya? Nahi hai. Kurkure de do." -> {{"items": [{{"product": "Pepsi", "category": "Cold drinks", "qty": 1, "refused": true}}, {{"product": "Kurkure", "category": "Snacks", "qty": 1, "refused": false}}]}}
"Do Maggi dena." -> {{"items": [{{"product": "Maggi", "category": "Instant food", "qty": 2, "refused": false}}]}}
"Coke hai? Diet Coke. Diet Coke nahi hai." -> {{"items": [{{"product": "Diet Coke", "category": "Cold drinks", "qty": 1, "refused": true}}]}}
"Nahi hai." -> {{"items": []}}

Reply with ONLY JSON like {{"items": [{{"product": "Pepsi Black", "category": "Cold drinks", "qty": 1, "refused": true}}]}}"""
PROMPT_VERSION = __import__("hashlib").sha1(PROMPT.encode()).hexdigest()[:8]   # new instructions = fresh answers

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
             "category": i["category"] if i.get("category") in config.CATEGORIES else "Other",
             "qty": _qty(i.get("qty")),
             "refused": i.get("refused") in (True, "true", "True", 1)}
            for i in items if i.get("product", "").strip()]


def _qty(q):
    try:
        return min(max(int(q), 1), 99)
    except (TypeError, ValueError):
        return 1


def extract_products(text, use_cache=True):
    """Text -> list of {"product", "category"}. Empty list if nothing was asked for."""
    if not text or not text.strip():
        return []
    key = PROMPT_VERSION + "|" + " ".join(text.lower().split())
    cache = _load_cache() if use_cache else {}
    if key in cache:
        return cache[key]
    items = _ask_sarvam(text)
    cache = _load_cache()
    cache[key] = items
    _save_cache(cache)
    return items


def describe(items):
    def one(i):
        qty = f"{i.get('qty', 1)}x " if i.get("qty", 1) > 1 else ""
        return f"{qty}{i['product']} ({i['category']})" + (" - NAHI HAI" if i.get("refused") else "")
    return ", ".join(one(i) for i in items) or "nothing"


if __name__ == "__main__":
    import sys
    sentence = " ".join(sys.argv[1:]) or input("Type what the customer said: ")
    print("WANTS:", describe(extract_products(sentence)))

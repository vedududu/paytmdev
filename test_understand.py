"""Phase 3 test: do sample sentences give the right products?

    python test_understand.py          # uses saved answers (free after the first run)
    python test_understand.py --fresh  # ask Sarvam again for every sentence
"""
import re
import sys

from understand import describe, extract_products

# (what was said, [(product, category, qty, refused), ...] we expect). refused = shopkeeper said "nahi hai" for it
CASES = [
    ("Hello bhaiya, black wala Pepsi hai? Nahi hai.", [("Pepsi Black", "Cold drinks", 1, True)]),
    ("bhaiya ek Parle G aur do Maggi dena", [("Parle-G", "Biscuits", 1, False), ("Maggi", "Instant food", 2, False)]),
    ("Amul Taaza ka half litre milega?", [("Amul Taaza", "Dairy", 1, False)]),
    ("Surf Excel ka chhota packet hai kya", [("Surf Excel", "Home care", 1, False)]),
    ("Kurkure masala munch hai? aur ek thanda Thums Up",
     [("Kurkure", "Snacks", 1, False), ("Thums Up", "Cold drinks", 1, False)]),
    ("kitne ka hua bhaiya? chhutta nahi hai, Paytm kar deta hoon", []),  # "nahi hai" about change, nothing asked
    # real sentences from the live test on 28 Nov (these failed before the prompt fix)
    ("Diet Coke hai, nahi hai.", [("Diet Coke", "Cold drinks", 1, True)]),
    ("Nahi hai.", []),
    ("Hello bhaiya, Pepsi hai kya? Nahi hai, okay. Kurkure hai? Kurkure de do. Coke hai? Diet Coke, Diet Coke nahi hai.",
     [("Pepsi", "Cold drinks", 1, True), ("Kurkure", "Snacks", 1, False), ("Diet Coke", "Cold drinks", 1, True)]),
    # Phase 8: quantity + only one of two items refused
    ("Teen Parle-G aur ek Lays dena. Lays nahi hai bhaiya.",
     [("Parle-G", "Biscuits", 3, False), ("Lays", "Snacks", 1, True)]),
]


def squash(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def matches(expected, got):
    """Every expected product must appear (loosely: 'Maggi' matches 'Maggi Masala') with the right category,
    quantity and "nahi hai" flag, and nothing extra."""
    if len(expected) != len(got):
        return False
    for name, cat, qty, refused in expected:
        if not any(squash(name) in squash(g["product"]) and g["category"] == cat
                   and g.get("qty", 1) == qty and g.get("refused") == refused for g in got):
            return False
    return True


fresh = "--fresh" in sys.argv
passed = 0
for sentence, expected in CASES:
    try:
        got = extract_products(sentence, use_cache=not fresh)
        ok = matches(expected, got)
        shown = describe(got)
    except Exception as e:
        ok, shown = False, f"ERROR {e}"
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {sentence}\n      -> {shown}")
    if not ok:
        print(f"      expected: {describe([{'product': p, 'category': c, 'qty': q, 'refused': r} for p, c, q, r in expected])}")

print(f"\n{passed}/{len(CASES)} passed" + ("  - Phase 3 test passed" if passed == len(CASES) else ""))

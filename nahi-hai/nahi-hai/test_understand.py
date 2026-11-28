"""Phase 3 test: do sample sentences give the right products?

    python test_understand.py          # uses saved answers (free after the first run)
    python test_understand.py --fresh  # ask Sarvam again for every sentence
"""
import re
import sys

from understand import describe, extract_products

# (what the customer said, [(product, category), ...] we expect)
CASES = [
    ("Hello bhaiya, black wala Pepsi hai? Nahi hai.", [("Pepsi Black", "Cold drinks")]),
    ("bhaiya ek Parle G aur do Maggi dena", [("Parle-G", "Biscuits"), ("Maggi", "Instant food")]),
    ("Amul Taaza ka half litre milega?", [("Amul Taaza", "Dairy")]),
    ("Surf Excel ka chhota packet hai kya", [("Surf Excel", "Home care")]),
    ("Kurkure masala munch hai? aur ek thanda Thums Up", [("Kurkure", "Snacks"), ("Thums Up", "Cold drinks")]),
    ("kitne ka hua bhaiya? chhutta nahi hai, Paytm kar deta hoon", []),  # bonus: nothing asked
]


def squash(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def matches(expected, got):
    """Every expected product must appear (loosely: 'Maggi' matches 'Maggi Masala'), right category, nothing extra."""
    if len(expected) != len(got):
        return False
    for name, cat in expected:
        if not any(squash(name) in squash(g["product"]) and g["category"] == cat for g in got):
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
        print(f"      expected: {describe([{'product': p, 'category': c} for p, c in expected])}")

print(f"\n{passed}/{len(CASES)} passed" + ("  - Phase 3 test passed" if passed == len(CASES) else ""))

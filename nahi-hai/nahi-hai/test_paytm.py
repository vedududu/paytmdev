"""Phase 6 quick test: do the three area stories come out of the data, and does the screen load?

    python test_paytm.py
"""
import os

from paytm_data import FOCUS, area_table, brand_gap, filter_products, load

shops, demand = load()
checks = []


def top_missing(area, n):
    a = demand[demand["area"] == area]
    return a.groupby("product")["lost"].sum().sort_values(ascending=False).head(n).index.tolist()


checks.append(("200 shops + live shop", len(shops) == 201))
checks.append(("Vashi's top gap is Pepsi Black", top_missing("Vashi", 1) == ["Pepsi Black"]))
checks.append(("Kharghar's top 3 are Maggi/Kurkure/Thums Up", set(top_missing("Kharghar", 3)) == {"Maggi", "Kurkure", "Thums Up"}))
checks.append(("Powai's top 3 are Protein Bar/Red Bull/Oat Milk", set(top_missing("Powai", 3)) == {"Protein Bar", "Red Bull", "Oat Milk"}))
for name, (products, *_rest) in FOCUS.items():
    if products:
        area = name.split(":")[0]
        checks.append((f"'{name}' map: {area} is the hottest area",
                       area_table(filter_products(demand, products), shops).iloc[0]["area"] == area))
table, headline = brand_gap(demand, shops, "Pepsi Black")
checks.append(("Brand Gap Report: Pepsi Black worst in Vashi", table.iloc[0]["area"] == "Vashi"))

from streamlit.testing.v1 import AppTest  # noqa: E402
at = AppTest.from_file(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paytm_app.py"), default_timeout=60).run()
checks.append(("Paytm screen loads without errors", not at.exception))
for story in list(FOCUS)[1:]:
    at.radio[0].set_value(story).run()
    checks.append((f"Screen works on story '{story}'", not at.exception))

for name, ok in checks:
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
print(f"\n{headline}")
print(f"\n{sum(ok for _, ok in checks)}/{len(checks)} passed")

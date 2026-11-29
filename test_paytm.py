"""Phase 6 quick test: do the three area stories come out of the data, and does the screen load?

    python test_paytm.py
"""
from paytm_data import FOCUS, area_table, brand_gap, filter_products, load

shops, demand = load()
checks = []


def top_missing(area, n):
    a = demand[demand["area"] == area]
    return a.groupby("product")["lost"].sum().sort_values(ascending=False).head(n).index.tolist()


checks.append(("~1,000 shops across India + live shop", len(shops) > 900 and shops["city"].nunique() > 20))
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
at = AppTest.from_string("import ui, page_paytm\nui.apply_theme()\npage_paytm.render()", default_timeout=60).run()
checks.append(("Paytm screen loads without errors", not at.exception))
checks.append(("No product name shown before a product is picked",
               not any("Pepsi Black" in m.value for m in at.markdown)))
at.selectbox[0].set_value("Pepsi Black").run()
checks.append(("Picking Pepsi Black shows its Brand Gap Report + campaign check", not at.exception
               and any("Brand Gap Report · Pepsi Black" in m.value for m in at.markdown)
               and any("Campaign check" in m.value for m in at.markdown)))
for sector in ["Pharmacy", "Hardware & electricals", "FMCG"]:
    at.get("button_group")[0].set_value(sector).run()
    ok_ = not at.exception and len(at.selectbox[0].options) > 0
    checks.append((f"Sector '{sector}' lists its products", ok_))
at.selectbox[0].set_value("Maggi").run()
checks.append(("Picking a product inside a sector works", not at.exception))

for name, ok in checks:
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
print(f"\n{headline}")
print(f"\n{sum(ok for _, ok in checks)}/{len(checks)} passed")

"""Page 3 - Paytm office: unmet demand on a live map + Brand Gap Report.

Pick a sector and (optionally) one product. The map, the 4 numbers and the area table run in the browser
(assets/map_view.html, Leaflet): zoom, drag or click a shop and the numbers roll to match what is on screen.
No product names are shown until a product is picked.
Fallback if the map misbehaves on stage: in app.py use page_paytm_old instead.
"""
import html
import json
import os

import streamlit as st
import streamlit.components.v1 as components

import config
import fake_shops
import ui
from paytm_data import brand_gap, campaign_check, catalog, load, map_payload, pick

VIEW = os.path.join(os.path.dirname(__file__), "assets", "map_view.html")


def map_html(demand, shops):
    with open(VIEW, encoding="utf-8") as f:
        page = f.read()
    areas = {"Mumbai": [19.075, 72.985]}   # city buttons: Mumbai (zooms to the Navi Mumbai stories) + the rest
    areas.update({c: [lat, lon] for c, (lat, lon, _n) in fake_shops.CITIES.items()})
    return (page.replace("__SHOPS__", json.dumps(map_payload(demand, shops), ensure_ascii=False))
                .replace("__AREAS__", json.dumps(areas)))


def product_picker(demand):
    """Sector buttons + one product dropdown (grouped by category). Returns (sector, product or None)."""
    cat = catalog(demand)
    left, right = st.columns([1.4, 1], gap="medium")
    with left:
        sector = st.segmented_control("Sector", ["All"] + [s for s in config.SECTORS if s in set(cat["sector"])],
                                      default="All", key="paytm_sector") or "All"
    rows = cat if sector == "All" else cat[cat["sector"] == sector]
    labels = {r.product: (f"{r.sector} › {r.category} › {r.product}" if sector == "All"
                          else f"{r.category} › {r.product}") for r in rows.itertuples()}
    with right:
        product = st.selectbox("Product", list(labels), index=None, format_func=labels.get, key=f"paytm_product_{sector}",
                               placeholder=f"All products{'' if sector == 'All' else ' in ' + sector} (pick one)",
                               label_visibility="collapsed")
    return sector, product


def render():
    shops, demand = load()
    ui.hero(3, "Paytm office", f"Where customers ask and can't buy · {len(shops) - 1:,} demo shops in "
                             f"{shops['city'].nunique()} cities + 1 live shop · last {config.DEMO_DAYS} days · "
                             f"area totals only, no customer data")
    sector, product = product_picker(demand)
    d = pick(demand, sector, product)
    what = product or ("all products" if sector == "All" else f"all {sector} products")
    st.caption(f"Map and numbers below: **{what}**")
    components.html(map_html(d, shops), height=720, scrolling=False)

    if not product:
        with st.container(key="card_brand_hint"):
            st.markdown("### 📊 Brand Gap Report")
            st.caption("Pick a product above to see where customers ask for it and can't buy it, area by area. "
                       "This is the report brands and distributors pay for.")
        return

    camp = config.CAMPAIGN
    if product == camp["product"]:
        r = campaign_check(demand, shops)
        times = f"{r['rate_there'] / r['rate_rest']:.0f}x" if r["rate_rest"] else "far"
        with st.container(key="card_campaign"):
            st.markdown(f"### 📣 Campaign check: {camp['brand']} · {camp['product']} in {camp['area']}")
            st.markdown(
                f"{camp['brand']} ran an **{camp['what']}** in {camp['area']} from {camp['since']} (demo). "
                f"Customers there ask for {camp['product']} **{r['rate_there']:.1f} times per shop per day**, "
                f"{times} more than other areas: **the ad worked.** But **{r['unmet']:.0f}% of those asks were "
                f"turned away** ({r['lost']:,} customers, ≈ ₹{r['rupees']:,}): **the stock didn't follow.**  \n"
                f"Paytm can tell the brand this without them putting a single extra bottle in a shop.")

    with st.container(key="card_brand"):
        st.markdown(f"### 📊 Brand Gap Report · {product}")
        st.caption("For brands and distributors: where customers ask for this product and can't get it.")
        table, headline = brand_gap(demand, shops, product)
        st.markdown(f'<div style="background:#E3F7FE;border-left:5px solid {ui.CYAN};border-radius:12px;'
                    f'padding:14px 18px;margin:6px 0 14px 0;color:{ui.NAVY};font-weight:600;font-size:1.05rem;">'
                    f'{html.escape(headline)}</div>', unsafe_allow_html=True)
        if not table.empty:
            st.dataframe(table, hide_index=True, width="stretch", column_config={
                "area": "Area", "asked": "Asked", "missed": "Turned away",
                "pct_unmet": st.column_config.NumberColumn("% unmet", format="%d%%"),
                "shops_missing": "Shops that missed it", "shops": "Shops",
                "rupees_lost": st.column_config.NumberColumn("Untapped revenue", format="₹%d")})
            st.download_button("Download report (.csv)", table.to_csv(index=False),
                               file_name=f"brand_gap_{product.replace(' ', '_')}.csv")

"""OLD Page 3 (pydeck map + story buttons). Kept only as a fallback: in app.py swap page_paytm -> page_paytm_old."""
import html

import pydeck as pdk
import streamlit as st

import config
import ui
from paytm_data import (FOCUS, LIVE_SHOP_ID, area_table, brand_gap, campaign_check, filter_products, load,
                        shop_points)

# One hue, light -> dark = more missed sales (blue sequential ramp)
HEAT_COLORS = [[204, 227, 253], [132, 185, 243], [51, 140, 237], [35, 112, 205], [23, 87, 172], [14, 61, 126]]
SHOP_DOT = [120, 120, 120, 140]     # neutral grey: every shop on the network
LIVE_DOT = [230, 120, 20, 230]      # orange + "LIVE" label: the shop from the Counter page


def render():
    ui.hero(3, "Paytm office", f"Where customers ask and can't buy · 200 demo shops + 1 live shop · "
                             f"last {config.DEMO_DAYS} days · area totals only, no customer data")
    shops, demand = load()

    focus = st.segmented_control("Story", list(FOCUS), default=list(FOCUS)[0], label_visibility="collapsed") \
        or list(FOCUS)[0]
    products, lat, lon, zoom = FOCUS[focus]
    d = filter_products(demand, products)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Shops on network", f"{len(shops):,}")
    c2.metric("Customers turned away", f"{int(d['lost'].sum()):,}")
    c3.metric("Sales lost", f"₹{int(d['rupees_lost'].sum()):,}")
    top = d.groupby("product")["lost"].sum().sort_values(ascending=False)
    c4.metric("Biggest gap", top.index[0] if len(top) else "-")

    camp = config.CAMPAIGN
    if products and camp["product"] in products:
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

    pts = shop_points(d, shops)
    pts["color"] = [LIVE_DOT if s == LIVE_SHOP_ID else SHOP_DOT for s in pts["shop_id"]]
    pts["radius"] = [140 if s == LIVE_SHOP_ID else 70 for s in pts["shop_id"]]
    live = pts[pts["shop_id"] == LIVE_SHOP_ID]
    layers = [
        pdk.Layer("HeatmapLayer", data=pts[pts["lost"] > 0], get_position=["lon", "lat"], get_weight="lost",
                  radius_pixels=45, color_range=HEAT_COLORS, aggregation="SUM"),
        pdk.Layer("ScatterplotLayer", data=pts, get_position=["lon", "lat"], get_fill_color="color",
                  get_radius="radius", pickable=True, stroked=True, get_line_color=[255, 255, 255],
                  line_width_min_pixels=1),
        pdk.Layer("TextLayer", data=live, get_position=["lon", "lat"], get_text="'LIVE'", get_size=14,
                  get_color=[0, 46, 110], get_pixel_offset=[0, -18]),
    ]
    deck = pdk.Deck(layers=layers, map_provider="carto", map_style="light",
                    initial_view_state=pdk.ViewState(latitude=lat, longitude=lon, zoom=zoom),
                    tooltip={"text": "{name}\n{area}\nMissed: {lost}"})

    left, right = st.columns([1.15, 1], gap="medium")
    with left:
        with st.container(key="card_map"):
            st.pydeck_chart(deck, height=460)
            st.caption("Darker blue = more customers turned away · grey dots = shops · orange LIVE = the Counter page's shop")
    with right:
        with st.container(key="card_areas"):
            st.markdown("### By area")
            st.dataframe(area_table(d, shops), hide_index=True, width="stretch", height=420,
                         column_config={
                             "area": "Area", "shops": "Shops",
                             "missed": st.column_config.NumberColumn("Missed", format="%d"),
                             "pct_unmet": st.column_config.NumberColumn("% unmet", format="%d%%"),
                             "rupees_lost": st.column_config.NumberColumn("₹ lost", format="₹%d"),
                             "top_missing": "Top missing item"})

    with st.container(key="card_brand"):
        st.markdown("### 📊 Brand Gap Report")
        st.caption("For brands and distributors: where customers ask for your product and can't get it.")
        by_lost = demand.groupby("product")["lost"].sum().sort_values(ascending=False).index.tolist()
        default = by_lost.index("Pepsi Black") if "Pepsi Black" in by_lost else 0
        product = st.selectbox("Product", by_lost, index=default)
        table, headline = brand_gap(demand, shops, product)
        st.markdown(f'<div style="background:#E3F7FE;border-left:5px solid {ui.CYAN};border-radius:12px;'
                    f'padding:14px 18px;margin:6px 0 14px 0;color:{ui.NAVY};font-weight:600;font-size:1.05rem;">'
                    f'{html.escape(headline)}</div>', unsafe_allow_html=True)
        if not table.empty:
            st.dataframe(table, hide_index=True, width="stretch", column_config={
                "area": "Area", "asked": "Asked", "missed": "Missed",
                "pct_unmet": st.column_config.NumberColumn("% unmet", format="%d%%"),
                "shops_missing": "Shops that missed it", "shops": "Shops",
                "rupees_lost": st.column_config.NumberColumn("₹ lost", format="₹%d")})
            st.download_button("Download report (.csv)", table.to_csv(index=False),
                               file_name=f"brand_gap_{product.replace(' ', '_')}.csv")

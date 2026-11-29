"""Phase 6: numbers for the Paytm view - 200 simulated shops + your live shop, area totals, Brand Gap Report."""
import os
import sqlite3
from datetime import date, timedelta

import pandas as pd

import config
import fake_shops
from outcome import load_all, price_of

LIVE_SHOP_ID = 0

# The three stories, as quick "focus" picks for the map: (products, lat, lon, zoom)
FOCUS = {
    "All areas": (None, 19.085, 72.985, 11),
    "Vashi: Pepsi Black gap": (["Pepsi Black"], *fake_shops.AREAS["Vashi"][:2], 13),
    "Kharghar: snacks run out": (["Maggi", "Kurkure", "Thums Up"], *fake_shops.AREAS["Kharghar"][:2], 13),
    "Powai: premium items": (["Protein Bar", "Red Bull", "Oat Milk"], *fake_shops.AREAS["Powai"][:2], 13),
}


def _live_shop():
    """Your real counter (data/nahi_hai.db) as one more shop on the map, in Vashi."""
    lat, lon, _ = fake_shops.AREAS["Vashi"]
    shop = pd.DataFrame([{"shop_id": LIVE_SHOP_ID, "name": f"{config.SHOP_NAME} (LIVE)", "area": "Vashi",
                          "lat": lat, "lon": lon, "city": "Mumbai"}])
    try:
        log = load_all()
    except Exception:
        log = pd.DataFrame()
    if log.empty:
        return shop, pd.DataFrame(columns=["day", "shop_id", "product", "category", "asked", "lost"])
    log["day"] = log["time"].dt.date.astype(str)
    log["is_lost"] = (log["outcome"] == "LOST").astype(int)
    d = log.groupby(["day", "product", "category"]).agg(asked=("id", "count"), lost=("is_lost", "sum")).reset_index()
    d["shop_id"] = LIVE_SHOP_ID
    first_day = (date.today() - timedelta(days=config.DEMO_DAYS - 1)).isoformat()
    return shop, d[d["day"] >= first_day]


def load():
    """-> (shops, demand). demand has one row per day x shop x product, with area and rupees_lost."""
    if not os.path.exists(config.PAYTM_DB):
        fake_shops.build()
    con = sqlite3.connect(config.PAYTM_DB)
    shops = pd.read_sql_query("SELECT * FROM shops", con)
    demand = pd.read_sql_query("SELECT * FROM demand", con)
    con.close()
    live_shop, live_demand = _live_shop()
    shops = pd.concat([shops, live_shop], ignore_index=True)
    demand = pd.concat([demand, live_demand], ignore_index=True)
    demand = demand.merge(shops[["shop_id", "area"]], on="shop_id")
    prices = {(p, c): price_of(p, c) for p, c in demand[["product", "category"]].drop_duplicates().itertuples(index=False)}
    demand["rupees_lost"] = [l * prices[(p, c)] for p, c, l in zip(demand["product"], demand["category"], demand["lost"])]
    return shops, demand


def filter_products(demand, products):
    return demand if not products else demand[demand["product"].isin(products)]


def area_table(demand, shops):
    """Per area: shops, missed asks, % unmet, rupees lost, top missing item."""
    g = demand.groupby("area").agg(asked=("asked", "sum"), missed=("lost", "sum"), rupees_lost=("rupees_lost", "sum"))
    top = (demand.groupby(["area", "product"])["lost"].sum().reset_index()
           .sort_values("lost", ascending=False).drop_duplicates("area").set_index("area")["product"])
    g["top_missing"] = top
    g["shops"] = shops.groupby("area")["shop_id"].count()
    g["pct_unmet"] = (100 * g["missed"] / g["asked"].where(g["asked"] > 0)).round(0)
    return g.reset_index().sort_values("missed", ascending=False)[
        ["area", "shops", "missed", "pct_unmet", "rupees_lost", "top_missing"]]


def shop_points(demand, shops):
    """One row per shop with how many asks it missed (for the map)."""
    lost = demand.groupby("shop_id")["lost"].sum()
    s = shops.copy()
    s["lost"] = s["shop_id"].map(lost).fillna(0).astype(int)
    return s


def sector_of(category):
    for sector, cats in config.SECTORS.items():
        if category in cats:
            return sector
    return "Other"


def catalog(demand):
    """All products as rows (sector, category, product), sorted sector -> category -> product."""
    t = demand[["category", "product"]].drop_duplicates().copy()
    t["sector"] = t["category"].map(sector_of)
    order = {s: i for i, s in enumerate(config.SECTORS)}
    cat_order = {c: i for i, c in enumerate(config.CATEGORIES)}
    t["_s"], t["_c"] = t["sector"].map(order), t["category"].map(cat_order).fillna(99)
    return t.sort_values(["_s", "_c", "product"])[["sector", "category", "product"]].reset_index(drop=True)


def pick(demand, sector=None, product=None):
    """Demand rows for one sector and/or one product (None = all)."""
    d = demand
    if sector and sector != "All":
        d = d[d["category"].isin(config.SECTORS.get(sector, []))]
    if product:
        d = d[d["product"] == product]
    return d


def map_payload(demand, shops):
    """One dict per shop (for the in-browser map): where it is + asked / missed / rupees for the current pick."""
    g = demand.groupby("shop_id").agg(asked=("asked", "sum"), lost=("lost", "sum"), rupees=("rupees_lost", "sum"))
    s = shops.merge(g, left_on="shop_id", right_index=True, how="left").fillna({"asked": 0, "lost": 0, "rupees": 0})
    return [{"id": int(r.shop_id), "name": r.name, "area": r.area, "lat": round(float(r.lat), 5),
             "lon": round(float(r.lon), 5), "asked": int(r.asked), "lost": int(r.lost), "rupees": int(r.rupees),
             "city": r.city, "live": int(r.shop_id) == LIVE_SHOP_ID} for r in s.itertuples()]


def campaign_check(demand, shops, c=None):
    """Did the brand's campaign create demand in its area? Asks per shop per day there vs. everywhere else."""
    c = c or config.CAMPAIGN
    d = demand[demand["product"] == c["product"]]
    n = shops.groupby("area")["shop_id"].count()
    there = d[d["area"] == c["area"]]
    rest = d[d["area"] != c["area"]]
    rate_there = there["asked"].sum() / max(n.get(c["area"], 1), 1) / config.DEMO_DAYS
    rate_rest = rest["asked"].sum() / max(n.drop(c["area"], errors="ignore").sum(), 1) / config.DEMO_DAYS
    unmet = 100 * there["lost"].sum() / max(there["asked"].sum(), 1)
    return {"rate_there": rate_there, "rate_rest": rate_rest, "unmet": unmet,
            "lost": int(there["lost"].sum()), "rupees": int(there["rupees_lost"].sum())}


def brand_gap(demand, shops, product):
    """Brand Gap Report for one product: per-area table + one headline sentence."""
    d = demand[demand["product"] == product]
    if d.empty:
        return pd.DataFrame(), f"No data for {product}."
    per_shop = d.groupby(["area", "shop_id"])["lost"].sum().reset_index()
    t = d.groupby("area").agg(asked=("asked", "sum"), missed=("lost", "sum"), rupees_lost=("rupees_lost", "sum"))
    t["shops_missing"] = per_shop[per_shop["lost"] > 0].groupby("area")["shop_id"].count()
    t["shops"] = shops.groupby("area")["shop_id"].count()
    t = t.fillna(0).astype({"shops_missing": int})
    t["pct_unmet"] = (100 * t["missed"] / t["asked"]).round(0)
    t = t.reset_index().sort_values("missed", ascending=False)
    w = t.iloc[0]
    headline = (f"{product}: {int(t['missed'].sum()):,} customers turned away in the last {config.DEMO_DAYS} days "
                f"(about ₹{int(t['rupees_lost'].sum()):,} of sales). Worst in {w['area']}: {int(w['missed']):,} missed, "
                f"{int(w['pct_unmet'])}% of asks unmet, {int(w['shops_missing'])} of {int(w['shops'])} shops couldn't sell it.")
    return t[["area", "asked", "missed", "pct_unmet", "shops_missing", "shops", "rupees_lost"]], headline

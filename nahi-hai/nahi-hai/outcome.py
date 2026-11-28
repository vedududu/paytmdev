"""Phase 4: for each item a customer asked for, decide SOLD or LOST and save it.

Rule (kept simple on purpose): a payment during the visit = SOLD, no payment = LOST.

See the log:   python outcome.py
"""
import os
import sqlite3
from datetime import datetime

import config


def _connect():
    os.makedirs(os.path.dirname(config.DB_PATH) or ".", exist_ok=True)
    con = sqlite3.connect(config.DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS asks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        visit_start TEXT, visit_end TEXT, heard TEXT,
        product TEXT, category TEXT, outcome TEXT, paid_amount REAL)""")
    return con


def decide(paid_amount):
    return "SOLD" if paid_amount > 0 else "LOST"


def save_visit(start, end, heard, items, paid_amount):
    """One row per product asked for. Returns "SOLD" or "LOST"."""
    result = decide(paid_amount)
    iso = lambda t: datetime.fromtimestamp(t).isoformat(timespec="seconds")
    rows = [(iso(start), iso(end), heard, i["product"], i["category"], result, paid_amount) for i in items]
    con = _connect()
    with con:
        con.executemany("INSERT INTO asks (visit_start, visit_end, heard, product, category, outcome, paid_amount)"
                        " VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
    con.close()
    return result


def price_of(product, category):
    """Rough shelf price in rupees: name match from config.PRICES, else the category's usual price."""
    name = product.lower()
    for key in sorted(config.PRICES, key=len, reverse=True):
        if key.lower() in name:
            return config.PRICES[key]
    return config.CATEGORY_PRICES.get(category, config.CATEGORY_PRICES["Other"])


def load_all():
    """The whole log as a pandas table (for the screens)."""
    import pandas as pd
    con = _connect()
    df = pd.read_sql_query("SELECT * FROM asks ORDER BY id", con)
    con.close()
    df["time"] = pd.to_datetime(df["visit_start"])
    df["price"] = [price_of(p, c) for p, c in zip(df["product"], df["category"])]
    return df


def recent(limit=10):
    con = _connect()
    rows = con.execute("SELECT visit_start, product, category, outcome, paid_amount FROM asks"
                       " ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    con.close()
    return rows


if __name__ == "__main__":
    rows = recent(20)
    if not rows:
        print("No rows yet. Run visit_detector.py and talk to the counter.")
    for start, product, category, result, paid in rows:
        print(f"{start}  {result:4}  {product}  ({category})" + (f"  paid ₹{paid:g}" if paid else ""))

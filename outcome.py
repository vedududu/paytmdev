"""Phase 4 (+ Phase 8): for each item a customer asked for, decide SOLD or LOST and save it.

Rule, per item (Phase 8):
  shopkeeper said "nahi hai" for it  -> LOST   (even if the customer paid for something else)
  otherwise                          -> SOLD   (paid on Paytm, or cash if no Paytm payment came)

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
    cols = {r[1] for r in con.execute("PRAGMA table_info(asks)")}
    if "qty" not in cols:   # logs made before Phase 8 get the new columns
        con.execute("ALTER TABLE asks ADD COLUMN qty INTEGER DEFAULT 1")
    if "refused" not in cols:
        con.execute("ALTER TABLE asks ADD COLUMN refused INTEGER DEFAULT 0")
    return con


def decide(refused):
    """The shopkeeper's "nahi hai" decides, not the payment (cash sales are not lost sales)."""
    return "LOST" if refused else "SOLD"


def save_visit(start, end, heard, items, paid_amount):
    """One row per product asked for. Returns the items, each with its "outcome" added."""
    iso = lambda t: datetime.fromtimestamp(t).isoformat(timespec="seconds")
    done = [dict(i, outcome=decide(i.get("refused")), qty=i.get("qty", 1)) for i in items]
    rows = [(iso(start), iso(end), heard, i["product"], i["category"], i["outcome"], paid_amount,
             i["qty"], int(bool(i.get("refused")))) for i in done]
    con = _connect()
    with con:
        con.executemany("INSERT INTO asks (visit_start, visit_end, heard, product, category, outcome, paid_amount,"
                        " qty, refused) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
    con.close()
    return done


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
    df["qty"] = df["qty"].fillna(1).astype(int)
    df["price"] = [price_of(p, c) for p, c in zip(df["product"], df["category"])]   # one piece
    df["amount"] = df["price"] * df["qty"]                                          # the whole ask
    return df


def recent(limit=10):
    con = _connect()
    rows = con.execute("SELECT visit_start, product, category, outcome, paid_amount, qty FROM asks"
                       " ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    con.close()
    return rows


if __name__ == "__main__":
    rows = recent(20)
    if not rows:
        print("No rows yet. Run visit_detector.py and talk to the counter.")
    for start, product, category, result, paid, qty in rows:
        how = "" if result == "LOST" else (f"  paid ₹{paid:g} on Paytm" if paid else "  cash")
        print(f"{start}  {result:4}  {qty or 1}x {product}  ({category}){how}")

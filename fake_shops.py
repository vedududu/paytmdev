"""Phase 6: make 200 pretend kirana shops with 7 days of "asked / not available" data.

    python fake_shops.py      # (re)builds data/paytm_demo.db

Same numbers every time (fixed random seed). Three stories are built in:
  Vashi    - Pepsi Black: lots of people ask, most shops don't have it (brand distribution gap)
  Kharghar - Maggi, Kurkure, Thums Up run out (students + young families)
  Powai    - Protein Bar, Red Bull, Oat Milk: office crowd wants premium items small shops don't stock
Everywhere else: normal demand, few misses.
"""
import os
import sqlite3
from datetime import date, timedelta

import numpy as np

import config

# area: (latitude, longitude, number of shops)
AREAS = {
    "Vashi": (19.0771, 72.9986, 35), "Kharghar": (19.0473, 73.0699, 35), "Powai": (19.1176, 72.9060, 30),
    "Nerul": (19.0330, 73.0197, 15), "CBD Belapur": (19.0177, 73.0389, 12), "Airoli": (19.1590, 72.9986, 14),
    "Ghansoli": (19.1197, 73.0050, 12), "Kopar Khairane": (19.1033, 73.0108, 14),
    "Chembur": (19.0522, 72.9005, 16), "Ghatkopar": (19.0860, 72.9081, 17),
}

# The rest of India (demo scale-up): city -> (latitude, longitude, number of shops). Shops spread across the city.
CITIES = {
    "Delhi": (28.6139, 77.2090, 90), "Bengaluru": (12.9716, 77.5946, 80), "Hyderabad": (17.3850, 78.4867, 60),
    "Chennai": (13.0827, 80.2707, 60), "Kolkata": (22.5726, 88.3639, 60), "Pune": (18.5204, 73.8567, 50),
    "Ahmedabad": (23.0225, 72.5714, 45), "Jaipur": (26.9124, 75.7873, 35), "Lucknow": (26.8467, 80.9462, 35),
    "Surat": (21.1702, 72.8311, 30), "Kanpur": (26.4499, 80.3319, 25), "Nagpur": (21.1458, 79.0882, 25),
    "Indore": (22.7196, 75.8577, 25), "Patna": (25.5941, 85.1376, 25), "Bhopal": (23.2599, 77.4126, 20),
    "Chandigarh": (30.7333, 76.7794, 20), "Kochi": (9.9312, 76.2673, 20), "Guwahati": (26.1445, 91.7362, 15),
    "Bhubaneswar": (20.2961, 85.8245, 15), "Visakhapatnam": (17.6868, 83.2185, 15),
    "Coimbatore": (11.0168, 76.9558, 15), "Varanasi": (25.3176, 82.9739, 15),
}

# What every shop sees: (product, category, asks per day, share not available)
BASKET = [
    ("Maggi", "Instant food", 6, 0.08), ("Parle-G", "Biscuits", 5, 0.05), ("Amul Taaza", "Dairy", 6, 0.08),
    ("Bread", "Staples", 4, 0.10), ("Eggs", "Dairy", 3, 0.08), ("Pepsi", "Cold drinks", 3, 0.08),
    ("Thums Up", "Cold drinks", 3, 0.08), ("Kurkure", "Snacks", 3, 0.08), ("Lays", "Snacks", 3, 0.08),
    ("Dairy Milk", "Chocolates", 2, 0.08), ("Surf Excel", "Home care", 1, 0.10), ("Tata Salt", "Staples", 1, 0.05),
    ("Colgate", "Personal care", 1, 0.08), ("Pepsi Black", "Cold drinks", 0.5, 0.30),
    ("Red Bull", "Cold drinks", 0.3, 0.30),
    # kiranas also get asked for basic medicines and small hardware
    ("Dolo 650", "Medicines", 1.0, 0.25), ("Crocin", "Medicines", 0.8, 0.20), ("ORS", "Medicines", 0.6, 0.30),
    ("Vicks VapoRub", "Medicines", 0.4, 0.15), ("Band-Aid", "Medicines", 0.4, 0.20),
    ("LED Bulb", "Electricals", 0.4, 0.35), ("AA Batteries", "Electricals", 0.6, 0.20),
    ("Extension Board", "Electricals", 0.15, 0.60), ("Fevikwik", "Hardware", 0.3, 0.30),
]

# The stories: area -> {product: (category, asks per day, share not available)} (replaces the basket line)
STORIES = {
    "Vashi": {"Pepsi Black": ("Cold drinks", 7, 0.72)},
    "Kharghar": {"Maggi": ("Instant food", 11, 0.45), "Kurkure": ("Snacks", 8, 0.45),
                 "Thums Up": ("Cold drinks", 7, 0.40)},
    "Powai": {"Protein Bar": ("Snacks", 4, 0.80), "Red Bull": ("Cold drinks", 4, 0.70),
              "Oat Milk": ("Dairy", 3, 0.85)},
    # fever season: everyone asks the corner shop for Dolo and ORS, most have run out
    "Delhi": {"Dolo 650": ("Medicines", 4, 0.55), "ORS": ("Medicines", 3, 0.50)},
}

FIRST = ["Shree Ganesh", "Om Sai", "Jai Ambe", "Balaji", "Sai Krupa", "Mahalaxmi", "New Gupta", "Patel",
         "Sharma", "Jai Hind", "Shiv Shakti", "Krishna", "Annapurna", "Siddhivinayak", "Raj", "Navkar"]
LAST = ["Kirana", "General Stores", "Provision Store", "Mart", "Super Shop", "Daily Needs"]


def build(path=config.PAYTM_DB, seed=42):
    rng = np.random.default_rng(seed)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if os.path.exists(path):
        os.remove(path)
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE shops (shop_id INTEGER PRIMARY KEY, name TEXT, area TEXT, lat REAL, lon REAL, city TEXT)")
    con.execute("CREATE TABLE demand (day TEXT, shop_id INTEGER, product TEXT, category TEXT, asked INTEGER, lost INTEGER)")

    days = [date.today() - timedelta(days=d) for d in range(config.DEMO_DAYS - 1, -1, -1)]
    shop_id = 1
    places = [(a, "Mumbai", lat, lon, n, 0.006) for a, (lat, lon, n) in AREAS.items()] + \
             [(c, c, lat, lon, n, 0.035) for c, (lat, lon, n) in CITIES.items()]
    for area, city, lat, lon, n, spread in places:
        for _ in range(n):
            name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
            size = float(rng.lognormal(0, 0.3))   # busy shops vs quiet shops
            slat, slon = lat + rng.normal(0, spread), lon + rng.normal(0, spread)
            con.execute("INSERT INTO shops VALUES (?, ?, ?, ?, ?, ?)", (shop_id, name, area, slat, slon, city))
            lines = {p: (c, m, r) for p, c, m, r in BASKET}
            lines.update(STORIES.get(area, {}))
            # each shop is a bit different: some stock the story item, most don't
            shop_rate = {p: float(np.clip(r + rng.normal(0, 0.12), 0, 1)) for p, (c, m, r) in lines.items()}
            rows = []
            for d in days:
                for p, (c, m, r) in lines.items():
                    asked = int(rng.poisson(m * size))
                    if asked:
                        rows.append((d.isoformat(), shop_id, p, c, asked, int(rng.binomial(asked, shop_rate[p]))))
            con.executemany("INSERT INTO demand VALUES (?, ?, ?, ?, ?, ?)", rows)
            shop_id += 1
    con.commit()
    con.close()
    return shop_id - 1


if __name__ == "__main__":
    n = build()
    print(f"Made {n} shops x {config.DEMO_DAYS} days -> {config.PAYTM_DB}")

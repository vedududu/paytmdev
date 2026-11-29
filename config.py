"""All the knobs for BlindSpot in one place. Change numbers here, not inside the code."""

# --- Phase 1: visit detection ---
import os
CLOUD = os.getenv("BLINDSPOT_CLOUD") is not None   # set by deploy/streamlit_app.py: no camera/mic, typed visits
CLOUD_MAX_VISITS = 10       # online demo: typed visits per browser session (caps Sarvam spend from the public link)
CAMERA_INDEX = int(os.getenv("NAHI_HAI_CAMERA", "-1" if CLOUD else "0"))   # 0 = webcam, 1 = external, -1 = off
YOLO_MODEL = "yolov8n.pt"   # small + fast; downloads automatically the first time
PERSON_CONFIDENCE = 0.45    # how sure YOLO must be that it's a person (0 to 1)
YOLO_IMGSZ = 320            # in-app counter: smaller = faster (320 is ~3x faster than 640 on this laptop)
STREAM_PORT = 8765          # in-app counter: camera video is streamed from http://localhost:8765/stream
STREAM_FPS = 15
START_PAUSED = True         # in-app counter starts paused (camera + mic off) until you press Start

# Counter zone, as fractions of the frame (0 = left/top edge, 1 = right/bottom edge)
ZONE_X1, ZONE_X2 = 0.25, 0.75
ZONE_Y1, ZONE_Y2 = 0.10, 1.00

# A person must look "close" (big on screen) to count as at the counter.
# Fraction of the frame their box must cover. Lower it if you sit far from the webcam.
MIN_PERSON_AREA = 0.06

ENTER_SECONDS = 1.0   # must stay in the zone this long before a visit starts
EXIT_SECONDS = 2.0    # must be gone this long before a visit ends

VISITS_LOG = "data/visits.csv"

# --- Phase 2: listening during a visit ---
MIC_NAME = "realme"         # part of the mic's name (your earbuds). None = Windows default mic
SAMPLE_RATE = 16000         # 16 kHz mono is what speech models like
STT_MODEL = "saaras:v4"     # PLAN said v3; Sarvam now marks v3 "legacy". v4 also supports PRODUCT_KEYTERMS below
STT_MODE = "translit"       # Roman letters: "bhaiya pepsi black hai?"  ("codemix" = Hindi script + English words)
STT_LANGUAGE = "unknown"    # auto-detect (Hindi, Marathi, English...). Set "hi-IN" to force Hindi
SPEECH_LEVEL = 0.008        # sound louder than this counts as talking. Only talking is sent to Sarvam (never silence)
MAX_AUDIO_SECONDS = 28      # at most this many seconds of talking per visit (Sarvam's quick API takes up to 30 s)
MAX_VISIT_RECORD_SECONDS = 600   # safety cap: the mic stops recording after 10 min in one visit

# Brand names Sarvam should listen out for (max 50). Helps it hear "Pepsi Black", not "Pepsi Blake".
PRODUCT_KEYTERMS = [
    "Pepsi", "Pepsi Black", "Coca-Cola", "Diet Coke", "Coke Zero", "Thums Up", "Sprite", "Limca", "Maaza", "Frooti", "Red Bull", "Sting",
    "Maggi", "Yippee", "Parle-G", "Good Day", "Hide & Seek", "Oreo", "Bourbon", "Marie Gold",
    "Lays", "Kurkure", "Bingo", "Haldiram", "Dairy Milk", "KitKat", "5 Star", "Munch",
    "Amul", "Amul Taaza", "Mother Dairy", "Nandini", "Britannia",
    "Surf Excel", "Tide", "Rin", "Vim", "Lifebuoy", "Dettol", "Colgate", "Clinic Plus", "Parachute",
    "Aashirvaad", "Fortune", "Tata Salt", "Tata Tea", "Red Label", "Bru", "Nescafe", "Gold Flake",
]

TRANSCRIPTS_LOG = "data/transcripts.csv"

# --- Phase 3: understand (text -> products) ---
LLM_MODEL = "sarvam-105b"
UNDERSTAND_CACHE = "data/understand_cache.json"   # same sentence twice = no second API call
# Fixed list so the merchant screen and Paytm map can group items cleanly
CATEGORIES = ["Cold drinks", "Snacks", "Biscuits", "Chocolates", "Dairy", "Instant food",
              "Tea & coffee", "Staples", "Personal care", "Home care", "Medicines", "Electricals", "Hardware",
              "Other"]
# Categories grouped into sectors (Paytm office product picker)
SECTORS = {
    "FMCG": ["Cold drinks", "Snacks", "Biscuits", "Chocolates", "Dairy", "Instant food", "Tea & coffee",
             "Staples", "Personal care", "Home care"],
    "Pharmacy": ["Medicines"],
    "Hardware & electricals": ["Electricals", "Hardware"],
    "Other": ["Other"],
}

# --- Phase 4: outcome (payment yes/no -> SOLD / LOST) ---
DB_PATH = "data/nahi_hai.db"   # the sales log (SQLite file, one row per item asked for)
DEMO_PAYMENT_AMOUNT = 20       # rupees for one press of "p" (stands in for the Paytm Soundbox payment signal)
PAYMENT_GRACE_SECONDS = 5      # a payment up to 5 s after the customer leaves still counts for that visit

# --- Phase 5: merchant screen ---
SHOP_NAME = "Apna Kirana Store, Vashi"
DISTRIBUTOR_NAME = "Ramesh bhai (Paytm partner supplier)"
DISTRIBUTOR_WHATSAPP = ""      # e.g. "919812345678". Empty = WhatsApp asks who to send to
REFRESH_SECONDS = 3            # merchant screen updates itself this often
LIVE_UPDATES = os.getenv("NAHI_HAI_STATIC") is None   # set NAHI_HAI_STATIC=1 to freeze screens (for screenshots)
ORDER_MULTIPLIER = 2           # order 2x what customers asked for...
ORDER_MIN_QTY = 6              # ...but at least 6 pieces

# Rough shelf prices (rupees) for "₹ lost". Matched by name, longest match first ("Pepsi Black" before "Pepsi").
PRICES = {
    "Pepsi Black": 40, "Pepsi": 40, "Coca-Cola": 40, "Diet Coke": 40, "Coke Zero": 40, "Thums Up": 40, "Sprite": 40, "Limca": 40,
    "Maaza": 35, "Frooti": 20, "Red Bull": 125, "Sting": 20,
    "Maggi": 14, "Yippee": 14, "Parle-G": 10, "Good Day": 30, "Hide & Seek": 30, "Oreo": 30, "Bourbon": 30,
    "Lays": 20, "Kurkure": 20, "Bingo": 20, "Haldiram": 50, "Dairy Milk": 50, "KitKat": 30, "5 Star": 20,
    "Amul Taaza": 28, "Amul": 30, "Milk": 28, "Bread": 45, "Eggs": 42,
    "Surf Excel": 60, "Tide": 55, "Vim": 30, "Lifebuoy": 35, "Dettol": 45, "Colgate": 55, "Parachute": 90,
    "Aashirvaad": 290, "Fortune": 180, "Tata Salt": 28, "Tata Tea": 150, "Red Label": 150, "Bru": 95,
    "Protein Bar": 60, "Oat Milk": 99,
    "Dolo 650": 30, "Crocin": 30, "ORS": 25, "Vicks VapoRub": 50, "Band-Aid": 20,
    "LED Bulb": 99, "AA Batteries": 40, "Extension Board": 250, "Fevikwik": 10,
}
# --- Phase 6: Paytm view ---
PAYTM_DB = "data/paytm_demo.db"   # 200 simulated shops (made by fake_shops.py; rebuilt if missing)
DEMO_DAYS = 7

# --- Phase 7: event alert ---
# A fixed demo event (real event search = "Phase 2 idea", not building now)
EVENT = {
    "title": "IPL match", "venue": "DY Patil Stadium, Nerul", "when": "tomorrow, 7:30 PM", "crowd": 45000,
    "voice_intro": "नमस्ते! कल शाम डी वाई पाटिल स्टेडियम में आई पी एल मैच है, पैंतालीस हज़ार लोग आएँगे।",
    "area": "Vashi",                                # usual demand is taken from shops in this area
    "boost": {"Cold drinks": 3, "Snacks": 3},       # demand multiplier on match day, per category
    "top_n": 6,                                     # how many items to suggest
}
TTS_MODEL = "bulbul:v3"
TTS_SPEAKER = "shubh"          # tried priya; shubh sounded better. Others: rahul, neha, amit, ritu, ...
ALERTS_DIR = "data/alerts"     # voice made once and saved here: replays cost nothing and work offline

# --- Phase 9: "How Paytm earns" tab ---
PAYTM_DEVICE_MERCHANTS = "1.64 crore"   # merchants paying for a Paytm device, Q2 FY27 results (Sep 2026)
CAPTURE_RATE = 0.5          # we assume we catch only half the real misses (mic, noise, mumbling) -> estimate = counted / 0.5
# API cost per talking customer (Sarvam prices checked 29 Nov 2026 - newest changelog rates, the higher ones)
STT_RUPEES_PER_HOUR = 30            # Saaras speech-to-text, charged per second
LLM_RUPEES_PER_M_INPUT = 29.28      # sarvam-105b, per 1M tokens
LLM_RUPEES_PER_M_OUTPUT = 73.2
AVG_TALK_SECONDS = 8                # talking sent per customer (silence is cut out)
LLM_TOKENS_IN, LLM_TOKENS_OUT = 1000, 300   # our instructions + the sentence in; the product list out
TALKING_CUSTOMERS_PER_DAY = 60      # a busy kirana; customers who say something at the counter

# --- Phase 10: small money touches (demo offers, not real ones) ---
PARTNER_DISCOUNT_PCT = 5    # the restock order goes to a Paytm partner supplier: shop gets 5% off
LOAN_REPAY_DAYS = 7         # stock loan repaid automatically from Soundbox payments
CAMPAIGN = {"brand": "Pepsi", "product": "Pepsi Black", "area": "Vashi",
            "what": "Instagram + hoarding campaign", "since": "22 Nov"}   # made-up campaign for the demo

# Used when an item isn't in PRICES
CATEGORY_PRICES = {
    "Cold drinks": 40, "Snacks": 20, "Biscuits": 20, "Chocolates": 30, "Dairy": 30, "Instant food": 14,
    "Tea & coffee": 100, "Staples": 80, "Personal care": 50, "Home care": 50, "Medicines": 30,
    "Electricals": 80, "Hardware": 50, "Other": 30,
}

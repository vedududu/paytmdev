# BlindSpot

Sees the sales a shop never knew it missed. Catches every "nahi hai" at a kirana counter (camera + voice + Paytm payments) and turns it into
restock tips for the merchant and a demand map for Paytm. Built for the Paytm Build for India AI Hackathon.

See `PLAN.md` for the phases and `DEMO.md` for the demo run-through.

## Run the demo
```
.venv\Scripts\python.exe reset_demo.py     (clean screens; old data goes to data/backup_*)
start_demo.bat                             (or double-click it)
```
One app in the browser (`app.py`), 3 tabs: **1 · Counter** (live camera + step-by-step result),
**2 · Merchant** (what to stock, Order karo, match alert with Hindi voice), **3 · Paytm view** (map + Brand Gap Report).
Camera off / no webcam: set `NAHI_HAI_CAMERA=-1` and use the **Simulate customer** button.
`python test_app.py` checks the whole app (camera off, no credits).

The phase sections below are how each part was built and tested on its own.

## Setup (Windows)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      (then open .env and paste your Sarvam key)
python check_setup.py
```

## Phase 1: visit detection
```
python visit_detector.py
```
Walk up to the webcam → `VISIT START`. Walk away → `VISIT END` after ~2 seconds.
Press `s` to simulate a customer, `q` to quit. Visits are saved to `data/visits.csv`.
If it doesn't notice you, lower `MIN_PERSON_AREA` in `config.py`.

## Phase 2: listen during a visit
```
python listener.py          (mic only: speak, press Enter, see the text)
python visit_detector.py    (mic turns on at VISIT START, text prints after VISIT END)
```
Audio is deleted right after Sarvam reads it. Text is saved to `data/transcripts.csv`.
Only the talking parts are sent (silence is cut out, max 28 s per visit). If your speech isn't picked up,
lower `SPEECH_LEVEL` in `config.py`. `python test_speech_only.py` checks the silence cutting.

## Phase 3: understand (text → products)
```
python test_understand.py                 (10 sample sentences; free after the first run)
python understand.py "black wala Pepsi hai?"
```
`visit_detector.py` now also prints `WANTS: Pepsi Black (Cold drinks)` after each visit.

## Phase 4: SOLD or LOST
Decided **per item** (Phase 8): the shopkeeper said **"nahi hai"** for it → **LOST**. Otherwise → **SOLD**
(paid on Paytm during the visit or up to 5 s after; no Paytm payment = cash sale, still SOLD, not lost).
The 💳 button / `p` key = "Paytm payment received ₹20" (stands in for the Soundbox payment signal).
Quantity is kept too ("do Maggi" = 2), so ₹ lost and order sizes count pieces.
```
python test_outcome.py      (quick check, no camera/mic/credits)
python outcome.py           (show the last 20 rows of the log, data/nahi_hai.db)
```

## Phase 5: merchant screen (now tab 2 of the app)
The screen shows missed items, ₹ lost and a live counter, updating every 3 s.
"Order karo" drafts a distributor message (WhatsApp / download). Prices and shop name are in `config.py`.

## Phase 6: Paytm view (now tab 3 of the app)
```
python test_paytm.py        (checks the 3 stories + that the screen loads)
python fake_shops.py        (rebuild the 200 demo shops; same numbers every time)
```
Story buttons: **Vashi** (Pepsi Black gap), **Kharghar** (snacks run out), **Powai** (premium items).
Your live counter shows on the map as the orange LIVE dot in Vashi. Brand Gap Report at the bottom.

## Phase 7: event alert
The navy banner on the Merchant tab: DY Patil match tomorrow → what to stock extra.
**🔊 Suno** plays the Hindi voice alert (Sarvam Bulbul); **📦 Match ka order** drafts the order.
```
python events.py            (print the alert, make the voice file once)
python test_events.py       (checks card, voice and buttons)
```
The voice is saved in `data/alerts/`, so replays cost no credits and work offline.
Event details and voice settings are in `config.py` (`EVENT`, `TTS_SPEAKER`).

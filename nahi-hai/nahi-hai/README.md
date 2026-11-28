# Nahi Hai

Catches every "nahi hai" at a kirana counter (camera + voice + Paytm payments) and turns it into
restock tips for the merchant and a demand map for Paytm. Built for the Paytm Build for India AI Hackathon.

See `PLAN.md` for the phases.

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
If it says "silent visit" while you spoke, lower `MIN_LOUDNESS` in `config.py`.

## Phase 3: understand (text → products)
```
python test_understand.py                 (6 sample sentences; free after the first run)
python understand.py "black wala Pepsi hai?"
```
`visit_detector.py` now also prints `WANTS: Pepsi Black (Cold drinks)` after each visit.

## Phase 4: SOLD or LOST
In the camera window, press `p` = "Paytm payment received ₹20" (stands in for the Soundbox payment signal).
Payment during the visit (or up to 5 s after) → **SOLD**. No payment → **LOST**.
```
python test_outcome.py      (quick check, no camera/mic/credits)
python outcome.py           (show the last 20 rows of the log, data/nahi_hai.db)
```

## Phase 5: merchant screen
Two terminals:
```
.venv\Scripts\python.exe visit_detector.py
.venv\Scripts\python.exe -m streamlit run merchant_app.py
```
The screen (browser opens itself) shows missed items, ₹ lost and a live counter, updating every 3 s.
"Order karo" drafts a distributor message (WhatsApp / download). Prices and shop name are in `config.py`.

## Phase 6: Paytm view
```
.venv\Scripts\python.exe -m streamlit run paytm_app.py --server.port 8502
python test_paytm.py        (checks the 3 stories + that the screen loads)
python fake_shops.py        (rebuild the 200 demo shops; same numbers every time)
```
Story buttons: **Vashi** (Pepsi Black gap), **Kharghar** (snacks run out), **Powai** (premium items).
Your live counter shows on the map as the orange LIVE dot in Vashi. Brand Gap Report at the bottom.

## Phase 7: event alert
The merchant screen's top card: DY Patil match tomorrow → what to stock extra.
**🔊 Suno** plays the Hindi voice alert (Sarvam Bulbul); **📦 Match ka order** drafts the order.
```
python events.py            (print the alert, make the voice file once)
python test_events.py       (checks card, voice and buttons)
```
The voice is saved in `data/alerts/`, so replays cost no credits and work offline.
Event details and voice settings are in `config.py` (`EVENT`, `TTS_SPEAKER`).

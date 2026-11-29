# BlindSpot: Project Plan

**Hackathon:** Paytm Build for India AI Hackathon, Track: Merchant Growth AI
**Deadline:** Sunday 29 Nov, **3:00 PM** (submit by 2:45 PM). After 3 PM: pitch practice only, no code changes.
**Builder:** Vedant (solo)

## The idea in one line
Camera + Voice + Payments: catch every "nahi hai" (item the customer asked for but the shop didn't have),
turn it into a lost-sale record, tell the merchant what to stock, and show Paytm a live map of unmet demand.

## Golden rule
**We do not start a phase until the previous phase passes its test.**
Keep everything simple. **Feature freeze at 1:30 PM Sunday** (after Phase 10). New ideas go in "Phase 2 ideas" at the bottom.

## Tools
- Sarvam Saaras v3: voice → text (Indian languages, Hinglish)
- Sarvam `sarvam-105b`: picks the product name out of the text (structured JSON)
- Sarvam Bulbul: Hindi voice for the Soundbox alert
- YOLOv8n (ultralytics) + OpenCV: detect a customer at the counter
- Streamlit: the screens
- SerpAPI: real events (bonus only)

## Phases

| # | Phase | Done when (test) | Status |
|---|-------|------------------|--------|
| 0 | Setup: folder, packages, Sarvam key in `.env` | `python check_setup.py` says all OK, incl. one Sarvam call | ✅ passed |
| 1 | Visit detection: webcam + YOLO + counter zone | Walk in → VISIT START, walk away → VISIT END, passer-by ignored | ✅ passed (webcam) |
| 2 | Listen during a visit: record mic only during the visit → Sarvam → text | Say "Bhaiya Pepsi Black hai?" → correct text printed | ✅ passed (earbud mic, saaras:v4) |
| 3 | Understand: text → product name + category (sarvam-105b) | 5 sample sentences → correct products, incl. "black wali Pepsi" → Pepsi Black | ✅ passed (6/6, `test_understand.py`) |
| 4 | Outcome: payment yes/no during visit → lost-sale log | Visit with no payment → row saved as LOST; with payment → SOLD | ✅ passed (live: LOST + SOLD rows) |
| 5 | Merchant screen: missed items, ₹ lost, "Order karo" | Screen shows the log live; button drafts a distributor order | ✅ passed (live update + order draft) |
| 6 | Paytm view: 200 fake shops, heatmap, Brand Gap Report | Map shows Vashi/Kharghar/Powai stories clearly | ✅ passed (`test_paytm.py` 12/12 + checked by eye) |
| 7 | Event alerts: DY Patil match → restock alert + Hindi voice | Alert card + Sarvam voice plays | ✅ passed (Bulbul v3, voice "shubh") |
| 8 | **Honest SOLD/LOST:** per item, the shopkeeper's "nahi hai" decides LOST (not the payment), so cash sales are not counted as lost. Also keep the quantity ("do Maggi" = 2) | `test_understand.py` + `test_outcome.py` pass; live: "Pepsi hai? Nahi hai. Kurkure de do." + ₹20 payment → Pepsi LOST, Kurkure SOLD; "Diet Coke hai? Nahi hai." → LOST | ✅ passed (10/10 + 8/8 tests; live: Pepsi LOST + Kurkure SOLD, Diet Coke LOST) |
| 9 | **Story screens:** tabs named after the story (At the counter → Merchant app → Paytm office → How Paytm earns). New tab 4 = the closing "slide": 4 ways Paytm earns, why Paytm wins (1.64 cr merchants on Paytm devices, AI Soundbox rolling out), privacy, API cost per shop, counted vs. estimated misses | `test_app.py` passes; all 4 tabs checked by eye | ✅ passed (test_app 20/20; 4 tabs checked by eye) |
| 10 | **Small money touches** (skip if late): "Paytm partner supplier · 5% off" on Order karo, "Paytm stock loan" button on the match alert, campaign line on the Vashi Pepsi Black story | `test_app.py` passes; checked by eye | ✅ done (+ plain-English merchant page, live India map, sector/product picker) |
| 11 | **Run-throughs + pitch script:** DEMO.md updated with what to say on each tab + judge Q&A | Full run-through works twice in a row | ⬜ 1:30–2:15 |
| 12 | **Ship:** record one run as a backup video, commit + push, `reset_demo.py`, submit | Submitted by 2:45 PM | ✅ submitted 29 Nov before 3 PM |

## Sunday timeline
- 11:45 → Phase 8 · 12:30 → Phase 9 · 1:15 → Phase 10
- **1:30 PM feature freeze**: only fixes for things that break the demo after this
- 1:30 → run-throughs · 2:15 → video, commit, push · **2:45 submitted** · 3:00 deadline
- After 3 PM: pitch practice only

## Fallbacks
- Camera trouble → "Simulate customer" button (acts as if YOLO saw someone).
- Behind at 6:30 PM → skip payment matching; every requested item counts as a possible lost sale.
- Live demo fails on stage → play the recorded demo video.
- Behind at 1:15 PM → skip Phase 10 (just say those points out loud).

## Privacy (shown on tab 4, and said out loud)
Count people, never recognise faces. Mic is on only while a customer is at the counter.
Audio is deleted after transcription; only product names are kept. Paytm sees area totals only.

## Phase 2 ideas (NOT building now)
Real stock loans, real partner-supplier marketplace, swap tracking ("Pepsi nahi hai, Coke le lo" → Pepsi lost to Coke),
campaign check with real brand campaign dates, start a visit from voice alone (no camera, AI Soundbox only),
multiple customers at once, real news/event scraping.

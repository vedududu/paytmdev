# Nahi Hai: Project Plan

**Hackathon:** Paytm Build for India AI Hackathon, Track: Merchant Growth AI
**Deadline:** Sunday 29 Nov, 6:00 PM (submit by 5:00 PM)
**Builder:** Vedant (solo)

## The idea in one line
Camera + Voice + Payments: catch every "nahi hai" (item the customer asked for but the shop didn't have),
turn it into a lost-sale record, tell the merchant what to stock, and show Paytm a live map of unmet demand.

## Golden rule
**We do not start a phase until the previous phase passes its test.**
Keep everything simple. No new features after Phase 7. New ideas go in "Phase 2 ideas" at the bottom.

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
| 8 | Demo polish + pitch video | Full run-through works twice in a row; video done | ⬜ |

## Checkpoints (Saturday)
- 4:00 PM → Phase 1
- 6:30 PM → Phases 2 + 3
- 8:00 PM → Phase 4
- 11:00 PM → Phases 5–7 → make the video

**Sunday:** polish until 1 PM → feature freeze → backup demo video + slides → submit by 5 PM.

## Fallbacks
- Camera trouble → "Simulate customer" button (acts as if YOLO saw someone).
- Behind at 6:30 PM → skip payment matching; every requested item counts as a possible lost sale.
- Live demo fails on stage → play the recorded demo video.

## Privacy (pitch slide)
Count people, never recognise faces. Mic is on only while a customer is at the counter.
Audio is deleted after transcription; only product names are kept. Paytm sees area totals only.

## Phase 2 ideas (NOT building now)
Stock loans, distributor fee model, cash-sale button, multiple customers at once, real news/event scraping.

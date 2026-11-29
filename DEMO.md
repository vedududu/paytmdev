# BlindSpot: demo + pitch script

**About 4 minutes**, all inside one app with 4 tabs: **1 · At the counter → 2 · Merchant app → 3 · Paytm office → 4 · How Paytm earns**.
No slides: the app is the deck. Tab 4 is the closing slide.

## Before (5 min)
1. Close the app if it's open. Run `.venv\Scripts\python.exe reset_demo.py` (clean screens, fresh dates, India data).
2. Earbuds connected (mic = realme). **Internet on** (Sarvam, map tiles).
3. Double-click **`start_demo.bat`**. First load takes ~15 s.
4. Open tab 3 once and click **All India** (the map remembers its last zoom). Go back to tab 1.
5. Browser full screen (F11). Sit **out of** the camera's view.

## Opening (20 s, on tab 1, before clicking anything)
> "Every kirana in India says **'nahi hai'** many times a day. Each time, a sale walks out of the shop, and
> **nobody writes it down**. Not the shopkeeper, not the brand, not Paytm. That is the shop's **blind spot**.
> BlindSpot catches every 'nahi hai' at the counter, using the Paytm Soundbox that's already there."

## The run

| # | Tab | Do | Say |
|---|-----|----|-----|
| 1 | **1 · At the counter** | Pill says *Paused · camera off · mic off*. Click **▶ Start counter**. | "Nothing records until the shop turns it on." |
| 2 | | Walk up. Pill turns blue: *Customer at counter · mic ON*. | "A customer walks up. The camera counts people, never faces. The mic is on only now." |
| 3 | | Say **"Bhaiya, Pepsi hai? Nahi hai. Kurkure de do."** Click **💳 ₹20 Paytm payment**. Walk away. | "The customer wanted Pepsi and Kurkure. Pepsi wasn't there." |
| 4 | | Watch the tiles: Heard → Wants: Pepsi · "nahi hai", Kurkure → ₹20 received → **❌ MISSED: Pepsi · ₹40 untapped \| ✅ SOLD: Kurkure** | "Sarvam heard Hinglish, understood both items, and split them: Kurkure sold, Pepsi missed. The shopkeeper pressed nothing." |
| 5 | | Click **⏸ Pause counter**. Point at **Audio sent to Sarvam**. | "Only the talking goes to the AI, never the silence. A few seconds per customer." |
| 6 | **2 · Merchant app** | Point at the 4 numbers: **Misses, Untapped revenue, Asks you couldn't serve, Restock first**. | "This is what the shopkeeper sees: what customers wanted that he didn't have, and the money he left on the table." |
| 7 | | Click **Create restock order**. Point at the green line (5% off). | "One tap: an order to a **Paytm partner supplier**, 5% off, paid with Paytm." |
| 8 | | Navy banner, IPL match tomorrow. Click **🔊 Play voice alert (Hindi)**. | "BlindSpot also warns before a rush. The Soundbox says it in Hindi." |
| 9 | | Click **💰 Paytm stock loan**. | "Not enough cash to stock up? A pre-approved stock loan, repaid from his Paytm payments." |
| 10 | **3 · Paytm office** | Map of India. Point at the numbers (~46,000 turned away in a week). | "Now the Paytm office. Every shop's misses, across India. Area totals only." |
| 11 | | Click **Mumbai**. Numbers roll. Point at the orange **LIVE** dot. Click one shop, then **✕ Clear selection**. | "The numbers follow the map. That orange dot is the shop we just used." |
| 12 | | Sector **Pharmacy** → product **Dolo 650**. Click **Delhi**. | "Fever season in Delhi: people ask the corner shop for Dolo and ORS, and most have run out." |
| 13 | | Sector **All** → product **Pepsi Black**. Scroll to **Campaign check** and **Brand Gap Report**. | "Pepsi ran ads in Vashi. Demand is 12x other areas, so the ad worked. But 68% were turned away, so the stock didn't follow. **Pepsi would pay to know this.**" |
| 14 | **4 · How Paytm earns** | Point at the top numbers, then the 4 cards. | "BlindSpot is free for the shop. Paytm earns four ways: brand reports, supplier commission, stock loans, and later, paid alerts." |
| 15 | | Point at **Does it pay for itself?** | "About 12 paise per talking customer, about ₹212 per shop per month. Against about ₹15,000 of missed sales we find per shop per month." |

## Closing (15 s, on tab 4)
> "1.64 crore merchants already pay Paytm for a device at their counter, and the AI Soundbox already listens.
> BlindSpot is a **software update, not new hardware**. Only Paytm sees both what was asked and what was paid.
> Count people, never faces. Mic only during a visit. Audio deleted after reading. **Every shop has a blind spot. We light it up.**"

## Judge questions (short answers)

| Question | Answer |
|---|---|
| What about cash sales? | The shopkeeper's "nahi hai" decides a miss, not the payment. No "nahi hai" = sold, cash or Paytm. |
| What if the shopkeeper just shakes his head? | Then we don't count it, so our numbers are on the low side. That's why tab 4 shows counted vs. estimated (we assume we catch half). |
| PhonePe / Google Pay also have speaker boxes. | They could try. Paytm has 1.64 crore device merchants, an AI Soundbox that already listens, and merchant lending already running. The demand map gets better with every shop, so whoever starts first wins. |
| Privacy / DPDP Act? | Notice sticker at the counter. Mic on only during a visit. Only talk is sent, audio deleted right after. We keep product names only. Paytm sees area totals, never one shop's customers. |
| Why a camera? | Only for the demo, to know when a customer is at the counter. On the AI Soundbox, a voice starts the visit, no camera needed. |
| Noisy shop, two customers at once? | Some misses get lost. We show counted and estimated numbers. Even at half, the map still shows **where** and **what**, which is what brands pay for. |
| Is this data real? | The counter (tab 1) and this shop's numbers are real, live. The ~1,000 other shops on the map are simulated to show scale. |
| Languages? | Sarvam's speech AI handles Hindi, Hinglish, Marathi and more, auto-detected. Product names come out in standard form ("black wala Pepsi" = Pepsi Black). |
| Cost at scale? | About 12 paise per talking customer (8 s of speech + one AI call), about ₹212 per shop per month. Repeated sentences are cached. |
| What's next? | Real loans and supplier marketplace, swap tracking ("Pepsi nahi hai, Coke le lo" = Pepsi lost to Coke), real campaign dates from brands, voice-only start on the AI Soundbox. |

## If something goes wrong
| Problem | Do this |
|---|---|
| Camera doesn't notice you | Click **🧍 Simulate customer**, talk, then **🚶 Customer leaves**. |
| Heard is empty / wrong words | Speak closer to the earbuds, say the product name clearly, do the visit again. |
| Result stays empty | Check internet (Sarvam). Wait 10 s. |
| Map is blank or grey | Map needs internet. The numbers above it still work. Last resort: in `app.py` change `page_paytm` to `page_paytm_old` (old map) and restart. |
| App froze | Close the black `start_demo` window, double-click `start_demo.bat` again. |

## After each practice run
Close the black window, run `reset_demo.py`, start again. Tick: run 1 ☐ run 2 ☐ run 3 ☐

## Backup (old terminal version)
`.venv\Scripts\python.exe visit_detector.py` still works on its own (keys: s, p, q).

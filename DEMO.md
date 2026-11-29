# BlindSpot: demo run-through

About 3 minutes, all inside **one app** with 3 tabs at the top: **1 · Counter → 2 · Merchant → 3 · Paytm view**.
Phase 8 test: it must work **twice in a row**.

## Before (5 min)
1. Close the app if it's open. Run `.venv\Scripts\python.exe reset_demo.py` (clean screens, fresh dates).
2. Earbuds connected (mic = realme). Internet on (Sarvam + map tiles).
3. Double-click **`start_demo.bat`**. The app opens in the browser; the first load takes ~15 s (AI model loading).
4. Browser full screen (F11). Sit **out of** the camera's view.

## The run

| # | Do | Point at / say |
|---|----|----------------|
| 0 | **Counter tab** shows *Paused · camera off · mic off*. Step out of view, click **▶ Start counter**. | "Nothing records until the shop turns it on." |
| 1 | Walk up to the camera. The pill turns blue: *Customer at counter · mic ON*. | "Customer aaya. Camera counts people, never faces." |
| 2 | Say **"Bhaiya, Pepsi Black hai?"**, then as shopkeeper **"Nahi hai."** Walk away. | "Mic is on only while someone is at the counter." |
| 3 | Watch **Last customer** fill in: Heard → Wants: Pepsi Black → No payment → **❌ NAHI THA · ₹40 lost**. | "Sarvam heard it, understood it, no payment came, so it's a lost sale." |
| 4 | Walk up again. Say **"Ek Maggi dena."** Click **💳 ₹20 Paytm payment**. Walk away. | "Paytm payment came in, so it's SOLD. The Soundbox already knows; shopkeeper does nothing." |
| 5 | Result tile: **✅ SOLD**. Click **⏸ Pause counter** (so it doesn't record you while you present). Point at *Audio sent to Sarvam*. | "Only the talking is sent, never silence. A few seconds per customer." |
| 6 | **Merchant tab.** Pepsi Black under *Kya stock karein*, Maggi ✅ in *Live counter*. Click **Order karo**. | "One tap: order for the distributor, on WhatsApp." |
| 7 | Navy banner: click **🔊 Suno** (Hindi voice). Click **📦 Match ka order**. | "Kal DY Patil mein match hai. We tell them before they run out." |
| 8 | **Paytm view tab.** Story **All areas**, then **Vashi**. Point at the orange **LIVE** dot. | "That's the shop we just used. Its misses show up on Paytm's map." |
| 9 | Click **Kharghar**, then **Powai**. | "Every area misses different things." |
| 10 | Scroll to **Brand Gap Report** (Pepsi Black). Read the blue line. | "Pepsi would pay to know this. New revenue for Paytm." |

Close: **"Count people, never faces. Mic only during a visit. Audio deleted after reading. Paytm sees area totals only."**

## If something goes wrong
| Problem | Do this |
|---|---|
| Camera doesn't notice you | Click **🧍 Simulate customer**. Click **🚶 Customer leaves** to end the visit. |
| Heard says "Nobody spoke" / wrong words | Speak closer to the earbuds; say the product name clearly. Do the visit again. |
| Result stays empty | Check internet (Sarvam). Wait 10 s. |
| Map is blank | Map tiles need internet. Tables and Brand Gap Report still work. |
| Camera shows "not found" | Close other camera apps (Zoom/Teams/Camera), close the black window, start again. Or use Simulate. |
| App froze | Close the black `start_demo` window, double-click `start_demo.bat` again. |
| Anything worse on stage | Play the recorded demo video. |

## After each practice run
Close the black window, run `reset_demo.py`, start again. Tick: run 1 ☐ run 2 ☐

## Backup (old terminal version)
`.venv\Scripts\python.exe visit_detector.py` still works on its own (keys: s, p, q).

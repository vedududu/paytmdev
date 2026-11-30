# BlindSpot pitch video: /brag prompts

Built from the interview on 2026-11-29.

## Interview answers
| Question | Answer |
|---|---|
| Audience | Paytm Build for India hackathon judges + Paytm business team |
| Tone | 4 versions: polished, cinematic, yc-parody, desi-fun |
| Format | Landscape 1920x1080, ~30 s |
| Audio | Voice-over (Kokoro, English) + music + SFX |
| Hook (first 3 s) | The "nahi hai" moment |
| Features to show | Counter SOLD vs LOST, Merchant "Order karo", Hindi match alert, Paytm map + Brand Gap Report |
| Privacy | Yes, as the closing line |
| End card | Tagline + hackathon |

## Shared brief (same for all 4)

Make a ~30 second landscape pitch video for BlindSpot, the project in this repo.
Audience: Paytm Build for India AI Hackathon judges and the Paytm business team.
Read README.md, DEMO.md, PLAN.md and the page_*.py / ui.py files for real screen content, labels and numbers. Do not invent features.

Story beats, in order:
1. Hook (0-3 s): a kirana counter. Customer: "Bhaiya, Pepsi Black hai?" Shopkeeper: "Nahi hai." The sale disappears and nobody records it.
2. Problem: shops never know which sales they missed.
3. Counter: camera counts people (never faces), mic listens only during a visit, Sarvam understands the ask. Paytm payment arrives = SOLD. "Nahi hai" = LOST, Rs 40 lost.
4. Merchant: "Kya stock karein" list, one tap "Order karo" drafts a WhatsApp order to the distributor.
5. Event alert: "DY Patil match tomorrow, stock extra", with the Hindi voice alert (Sarvam Bulbul) and "Match ka order".
6. Paytm view: area demand map (Vashi, Kharghar, Powai), the live shop dot, and the Brand Gap Report for Pepsi Black: "Pepsi would pay to know this. New revenue for Paytm."
7. Close: "Count people, never faces. Mic only during a visit. Audio deleted after reading. Paytm sees area totals only."
8. End card: "BlindSpot: sees the sales a shop never knew it missed." + "Built for the Paytm Build for India AI Hackathon".

Narration: English, short lines, matches the beats. Keep the Hindi phrases ("nahi hai", "Order karo", "Kya stock karein") as on-screen text, not spoken, because the Kokoro voice is English-only.

## The 4 commands

```
/brag --format landscape --duration 30 --voice --title "BlindSpot" --tone polished    <shared brief>
/brag --format landscape --duration 30 --voice --title "BlindSpot" --tone cinematic   <shared brief>
/brag --format landscape --duration 30 --voice --title "BlindSpot" --tone yc-parody   <shared brief>
/brag --format landscape --duration 30 --voice --title "BlindSpot" --tone "desi-fun: warm, playful kirana vibe, Hinglish on-screen captions"   <shared brief>
```

Output folders: `brag-output-polished/`, `brag-output-cinematic/`, `brag-output-yc-parody/`, `brag-output-desi-fun/`.

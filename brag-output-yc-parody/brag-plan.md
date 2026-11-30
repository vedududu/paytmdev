# Brag Plan: BlindSpot (yc-parody)

## What is this app?
BlindSpot catches every "nahi hai" at a kirana counter (camera + voice + Paytm payments) and turns it into restock tips for the merchant and a demand map for Paytm.

## The angle
A fake-serious startup pitch. The problem is stated with total deadpan: a shopkeeper loses a sale every day and nobody writes it down. One claim per scene, hard cuts, real screens rebuilt from the app (Paytm navy/cyan), ending on the brand-revenue line.

## Hook (0-4s)
Chat bubbles: "Bhaiya, Pepsi Black hai?" / "Nahi hai." Stamp: "Sale: gone. Recorded: nowhere."

## Key moments
- Counter: step tiles (camera counts people, mic only during a visit, Sarvam wants "Pepsi Black"), then SOLD (Paytm Rs 20) vs "NAHI THA, Rs 40 lost".
- Merchant: "Kya stock karein" -> "Order karo" -> WhatsApp order draft (Pepsi Black x 6, 2x pieces asked, min 6 per order_qty).
- Event: "IPL match, DY Patil Stadium, tomorrow 7:30 PM, 45,000 crowd", Hindi voice alert (Sarvam Bulbul), "Match ka order".
- Paytm: area map (Vashi, Kharghar, Powai), orange LIVE dot, Brand Gap Report: Pepsi Black.

## Outro
Privacy list, then end card: "BlindSpot: sees the sales a shop never knew it missed." + "Built for the Paytm Build for India AI Hackathon".

## User flow worth showing
Customer asks -> "nahi hai" -> LOST Rs 40 -> Order karo -> match alert -> Paytm Brand Gap Report.

## Tone
- Preset: yc-parody
- Direction: deadpan startup pitch for the Paytm Build for India judges
- Interpretation: sentence-case heavy type, mono for data, hard cuts, quiet music, one claim per scene.

## Format: landscape 1920x1080
## Duration: 30s (user-specified; overrides skill's 15-25s guidance)

## Visual identity (from ui.py)
- Background: #F5F8FC (page) / white cards; navy banner #002E6E
- Accent: #00BAF2; good #0E9F6E; bad #D92D20; ink #102A43; muted #5B7083
- Fonts: Segoe UI (display/body), Consolas (data) as system stand-ins

## Share copy (draft)
See share-copy.txt.

## Voiceover script (Kokoro am_michael, speed 1.12; English only, Hindi stays on screen)
1. (0.3s) Every day, a shopkeeper loses a sale. Nobody writes it down.
2. (4.6s) BlindSpot counts people, never faces. Paytm payment: sold. No from the shopkeeper: lost. Forty rupees.
3. (12.2s) One tap, and the order goes to the distributor on WhatsApp.
4. (15.9s) Match tomorrow? It warns the shop in Hindi, before the stock runs out.
5. (20.6s) Paytm gets the area map, and a report Pepsi would pay for.
6. (24.3s) Count people, never faces. Audio deleted after reading.

## Audio direction
- Role: sparse professional accents. Music: Happy Beats Business Moves Vol 9 (114.8 BPM), low bed (~0.13) under voice, rises slightly on end card.
- Music cue guidance: bundled preset; cuts land on beat-grid values 4.23, 12.12, 15.81, 20.54, 24.22; strong cue 4.23.
- Audio-reactive: none (skipped, restraint for yc-parody).
- SFX: sparse clicks on reveals, soft thud on stamp/LOST, bell on end card.

## Storyboard
1. Hook 0-4.23 hard cut. Sequential: bubble 1, bubble 2, stamp.
2. Counter 4.23-12.12. Sequential: 3 tiles, SOLD card, LOST card.
3. Merchant 12.12-15.81. Tap simulated on "Order karo", WhatsApp draft slides in.
4. Event 15.81-20.54. Banner, Hindi line, two buttons.
5. Paytm 20.54-24.22. Map dots then Brand Gap card.
6. Privacy 24.22-28.0. Four lines one by one.
7. End card 28.0-30.

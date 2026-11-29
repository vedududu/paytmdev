"""Check that silence is cut out before audio goes to Sarvam (no mic, no API).

    python test_speech_only.py
"""
import numpy as np

import config
from listener import audio_to_text, speech_only

sr = config.SAMPLE_RATE
rng = np.random.default_rng(0)


def noise(sec, level=0.002):
    return (rng.normal(0, level, int(sec * sr))).astype("float32")


def talk(sec, level=0.08):
    t = np.arange(int(sec * sr)) / sr
    return (level * np.sin(2 * np.pi * 180 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))).astype("float32")


checks = []
# 5-minute visit, customer talks for 4 s in two bursts
visit = np.concatenate([noise(60), talk(2.5), noise(150), talk(1.5), noise(88)])
kept = len(speech_only(visit)) / sr
checks.append((f"5-min visit with 4 s of talking -> {kept:.1f} s sent (expect ~4-6 s)", 3.5 <= kept <= 6.5))
checks.append(("Silent 5-min visit -> nothing sent, no API call", audio_to_text(noise(300)) is None))
quiet_room = noise(30, level=0.0002)
checks.append(("Very quiet room -> nothing sent", len(speech_only(quiet_room)) == 0))
busy = np.concatenate([noise(20, 0.006), talk(2, 0.1), noise(20, 0.006)])
kept_busy = len(speech_only(busy)) / sr
checks.append((f"Noisy shop + 2 s talking -> {kept_busy:.1f} s sent (expect ~2-3 s)", 1.5 <= kept_busy <= 3.5))

for name, ok in checks:
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
print(f"\n{sum(ok for _, ok in checks)}/{len(checks)} passed")

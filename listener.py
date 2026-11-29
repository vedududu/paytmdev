"""Phase 2: record the mic only while a customer is at the counter, then turn the speech into text.

Test it on its own (no camera needed):
    python listener.py        # speak, then press Enter
visit_detector.py uses it automatically during every visit.
"""
import csv
import os
import threading
from datetime import datetime

import numpy as np
from dotenv import load_dotenv

import config

load_dotenv()


def find_mic():
    """Device number of the first mic whose name contains config.MIC_NAME (None = Windows default)."""
    import sounddevice as sd
    if not config.MIC_NAME:
        return None
    for i, d in enumerate(sd.query_devices()):
        if d["max_input_channels"] > 0 and config.MIC_NAME.lower() in d["name"].lower():
            return i
    raise RuntimeError(f"No mic named '{config.MIC_NAME}'. Are your earbuds connected? (or set MIC_NAME = None)")


class MicRecorder:
    """start() when a visit begins; stop() when it ends -> the recorded audio (numpy array)."""

    def __init__(self):
        self.stream = None
        self.chunks = []
        self.lock = threading.Lock()

    def _on_audio(self, data, frames, time_info, status):
        with self.lock:
            if self.samples < config.MAX_VISIT_RECORD_SECONDS * config.SAMPLE_RATE:   # safety cap
                self.chunks.append(data[:, 0].copy())
                self.samples += len(data)

    def start(self):
        import sounddevice as sd
        self.chunks, self.samples = [], 0
        self.stream = sd.InputStream(device=find_mic(), samplerate=config.SAMPLE_RATE, channels=1,
                                     dtype="float32", callback=self._on_audio)
        self.stream.start()

    def stop(self):
        if self.stream is None:
            return np.zeros(0, dtype="float32")
        self.stream.stop()
        self.stream.close()
        self.stream = None
        with self.lock:
            audio = np.concatenate(self.chunks) if self.chunks else np.zeros(0, dtype="float32")
            self.chunks = []
        return audio


def loudness(audio):
    """Loudest 0.1-second slice of the audio (0 = silence, ~0.05+ = normal speech)."""
    step = config.SAMPLE_RATE // 10
    if len(audio) < step:
        return 0.0
    slices = audio[: len(audio) // step * step].reshape(-1, step)
    return float(np.sqrt((slices ** 2).mean(axis=1)).max())


USAGE = {"seconds": 0.0, "calls": 0}   # audio sent to Sarvam since the app started (shown on screen)


def speech_only(audio):
    """Cut out the silence and keep only the parts where someone is talking (+0.3 s around each, so
    words aren't clipped). A 5-minute visit with 10 s of talking becomes ~10 s. Silence is never sent."""
    sr = config.SAMPLE_RATE
    step = int(0.03 * sr)                                  # 30 ms slices
    n = len(audio) // step
    if n == 0:
        return audio[:0]
    slices = audio[: n * step].reshape(n, step)
    level = np.sqrt((slices ** 2).mean(axis=1))
    threshold = max(config.SPEECH_LEVEL, 3 * float(np.percentile(level, 20)))   # adapt to background noise
    talking = level > threshold
    if not talking.any():
        return audio[:0]
    pad = 10                                               # 10 slices = 0.3 s
    keep = np.convolve(talking.astype(int), np.ones(2 * pad + 1, dtype=int), mode="same") > 0
    return slices[keep].reshape(-1)


def audio_to_text(audio):
    """Send only the talking parts to Sarvam and return the text (or None if nobody spoke).
    The audio file is deleted straight after, whatever happens (privacy promise)."""
    import soundfile as sf
    from sarvamai import SarvamAI

    audio = speech_only(audio)
    if len(audio) < 0.4 * config.SAMPLE_RATE:
        return None   # nobody spoke: no API call, no cost

    audio = audio[: int(config.MAX_AUDIO_SECONDS * config.SAMPLE_RATE)]
    USAGE["seconds"] += len(audio) / config.SAMPLE_RATE
    USAGE["calls"] += 1
    os.makedirs("recordings", exist_ok=True)
    path = os.path.join("recordings", datetime.now().strftime("visit_%H%M%S_%f.wav"))
    sf.write(path, audio, config.SAMPLE_RATE, subtype="PCM_16")
    try:
        client = SarvamAI(api_subscription_key=os.getenv("SARVAM_API_KEY"))
        with open(path, "rb") as f:
            r = client.speech_to_text.transcribe(
                file=(os.path.basename(path), f, "audio/wav"),
                model=config.STT_MODEL, mode=config.STT_MODE,
                language_code=config.STT_LANGUAGE, keyterms=config.PRODUCT_KEYTERMS)
        return (r.transcript or "").strip() or None
    finally:
        os.remove(path)


def log_transcript(start, end, text):
    os.makedirs(os.path.dirname(config.TRANSCRIPTS_LOG), exist_ok=True)
    new = not os.path.exists(config.TRANSCRIPTS_LOG)
    with open(config.TRANSCRIPTS_LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["visit_start", "visit_end", "heard"])
        w.writerow([datetime.fromtimestamp(start).isoformat(timespec="seconds"),
                    datetime.fromtimestamp(end).isoformat(timespec="seconds"), text or ""])


if __name__ == "__main__":
    import sounddevice as sd
    rec = MicRecorder()
    dev = find_mic()
    print("Using mic:", sd.query_devices(dev if dev is not None else sd.default.device[0])["name"])
    rec.start()
    input("Recording... say  'Bhaiya Pepsi Black hai?'  then press Enter\n")
    audio = rec.stop()
    print(f"Got {len(audio) / config.SAMPLE_RATE:.1f}s of audio, loudness {loudness(audio):.3f}. Sending to Sarvam...")
    print("HEARD:", audio_to_text(audio))

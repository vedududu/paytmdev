"""Phase 0 test: is everything installed and working?  Run:  python check_setup.py"""
import os
import sys

ok = True


def check(name, fn):
    global ok
    try:
        msg = fn()
        print(f"  OK    {name}" + (f"  ({msg})" if msg else ""))
    except Exception as e:
        ok = False
        print(f"  FAIL  {name}: {e}")


def packages():
    import cv2, ultralytics, sarvamai, dotenv, sounddevice, soundfile, numpy  # noqa
    return f"opencv {cv2.__version__}, ultralytics {ultralytics.__version__}"


def env_key():
    from dotenv import load_dotenv
    load_dotenv()
    k = os.getenv("SARVAM_API_KEY", "")
    if not k or k.startswith("your_"):
        raise RuntimeError("SARVAM_API_KEY missing. Copy .env.example to .env and paste your key")
    return "key found"


def webcam():
    import cv2
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) if sys.platform == "win32" else cv2.VideoCapture(0)
    ok_, frame = cap.read()
    cap.release()
    if not ok_:
        raise RuntimeError("webcam did not give a picture (close Zoom/Teams/Camera app and retry)")
    return f"{frame.shape[1]}x{frame.shape[0]}"


def microphone():
    import sounddevice as sd
    dev = sd.query_devices(kind="input")
    return dev["name"]


def sarvam():
    from sarvamai import SarvamAI
    c = SarvamAI(api_subscription_key=os.getenv("SARVAM_API_KEY"))
    r = c.chat.completions(model="sarvam-105b", messages=[{"role": "user", "content": "Reply with just the word: ready"}],
                           max_tokens=300, reasoning_effort="low")
    return (r.choices[0].message.content or "").strip()[:30]


def yolo():
    from ultralytics import YOLO
    YOLO("yolov8n.pt")
    return "yolov8n loaded"


print("BlindSpot setup check\n")
check("Python packages", packages)
check(".env Sarvam key", env_key)
check("Webcam", webcam)
check("Microphone", microphone)
check("YOLO model", yolo)
check("Sarvam API call", sarvam)
print("\nALL GOOD - Phase 0 passed" if ok else "\nFix the FAIL lines above, then run again")

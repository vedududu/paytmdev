"""The counter: detect a customer (Phase 1), listen (2), understand (3), SOLD / LOST (4).

Run:
    python visit_detector.py                  # laptop webcam
    python visit_detector.py --source demo.mp4   # a video file instead
Keys while running:  q = quit,  s = simulate a customer (toggle, for demos),
                     p = Paytm payment received (stands in for the Soundbox payment signal)
"""
import argparse
import csv
import os
import sys
import threading
import time
from datetime import datetime

import config
from listener import MicRecorder, audio_to_text, log_transcript
from outcome import save_visit
from payments import PaymentFeed
from understand import describe, extract_products


class VisitTracker:
    """Turns 'is someone in the zone right now?' into clean VISIT START / VISIT END events.

    It ignores flicker: someone must stay ENTER_SECONDS to start a visit,
    and be gone EXIT_SECONDS to end it.
    """

    def __init__(self, enter_s=config.ENTER_SECONDS, exit_s=config.EXIT_SECONDS):
        self.enter_s, self.exit_s = enter_s, exit_s
        self.in_visit = False
        self.first_seen = None   # when someone appeared (not yet a visit)
        self.last_seen = None    # last moment someone was in the zone
        self.visit_start = None

    def update(self, present, now):
        """Call once per frame. Returns ("start", t), ("end", start_t, end_t) or None."""
        if present:
            self.last_seen = now
            if not self.in_visit:
                if self.first_seen is None:
                    self.first_seen = now
                elif now - self.first_seen >= self.enter_s:
                    self.in_visit = True
                    self.visit_start = self.first_seen
                    return ("start", self.visit_start)
        else:
            if not self.in_visit:
                self.first_seen = None
            elif now - self.last_seen >= self.exit_s:
                self.in_visit = False
                self.first_seen = None
                return ("end", self.visit_start, self.last_seen)
        return None


def person_at_counter(boxes, frame_w, frame_h):
    """boxes: list of (x1, y1, x2, y2). True if any person is inside the zone and close enough."""
    zx1, zx2 = config.ZONE_X1 * frame_w, config.ZONE_X2 * frame_w
    zy1, zy2 = config.ZONE_Y1 * frame_h, config.ZONE_Y2 * frame_h
    for x1, y1, x2, y2 in boxes:
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        area = (x2 - x1) * (y2 - y1) / (frame_w * frame_h)
        if zx1 <= cx <= zx2 and zy1 <= cy <= zy2 and area >= config.MIN_PERSON_AREA:
            return True
    return False


def log_visit(start, end):
    os.makedirs(os.path.dirname(config.VISITS_LOG), exist_ok=True)
    new = not os.path.exists(config.VISITS_LOG)
    with open(config.VISITS_LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["visit_start", "visit_end", "seconds"])
        w.writerow([datetime.fromtimestamp(start).isoformat(timespec="seconds"),
                    datetime.fromtimestamp(end).isoformat(timespec="seconds"), round(end - start, 1)])


def hhmmss(t):
    return datetime.fromtimestamp(t).strftime("%H:%M:%S")


def print_report(kind, start, text, **data):
    """Default reporter: print to the terminal. The in-app counter passes its own reporter instead."""
    print(f"  {text}")


def process_visit(start, end, audio, payments, report=print_report):
    """Runs in the background after a visit (so the camera doesn't freeze):
    speech -> text -> products -> SOLD / LOST. Each step is sent to report(kind, start, text, **data)."""
    try:   # audio can also be typed text (online demo has no mic)
        text = audio.strip() if isinstance(audio, str) else audio_to_text(audio)
    except Exception as e:
        report("error", start, f"Sarvam error: {e}")
        return
    log_transcript(start, end, text)
    if not text:
        report("silent", start, "Nobody spoke - nothing to log")
        return
    report("heard", start, f"HEARD ({hhmmss(start)} visit): {text}", heard=text)
    try:
        items = extract_products(text)
    except Exception as e:
        report("error", start, f"Could not read products: {e}")
        return
    report("wants", start, f"WANTS: {describe(items)}", items=items)
    if not items:
        return
    # give a late payment a few seconds to arrive before deciding
    grace_end = end + config.PAYMENT_GRACE_SECONDS
    time.sleep(max(0, min(config.PAYMENT_GRACE_SECONDS, grace_end - time.time())))
    paid = payments.total_between(start, grace_end)
    done = save_visit(start, end, text, items, paid)   # per item: "nahi hai" -> LOST, else SOLD
    result = "LOST" if any(i["outcome"] == "LOST" for i in done) else "SOLD"
    names = ", ".join(f"{i['product']} {i['outcome']}" for i in done)
    report("result", start, f"RESULT: {names}" + (f"  (paid ₹{paid:g} on Paytm)" if paid else "  (no Paytm payment)"),
           result=result, paid=paid, items=done)


def start_mic(recorder):
    try:
        recorder.start()
        return True
    except Exception as e:
        print(f"  Mic could not start ({e}) - this visit will have no audio")
        return False


def finish_visit(recorder, mic_on, payments, start, end, background=True, report=print_report):
    log_visit(start, end)
    if not mic_on:
        return
    audio = recorder.stop()
    if background:
        threading.Thread(target=process_visit, args=(start, end, audio, payments, report), name="visit").start()
    else:
        process_visit(start, end, audio, payments, report)


def main():
    import cv2
    from ultralytics import YOLO

    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=None, help="video file path (default: webcam)")
    ap.add_argument("--headless", action="store_true", help="no window, just print events")
    args = ap.parse_args()

    if args.source:
        cap = cv2.VideoCapture(args.source)
    elif sys.platform == "win32":
        cap = cv2.VideoCapture(config.CAMERA_INDEX, cv2.CAP_DSHOW)  # opens faster on Windows
    else:
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
    if not cap.isOpened():
        sys.exit("Could not open the camera/video. Close other apps using the webcam, or try CAMERA_INDEX = 1 in config.py")

    model = YOLO(config.YOLO_MODEL)
    tracker = VisitTracker()
    recorder = MicRecorder()
    payments = PaymentFeed()
    mic_on = False
    simulate = False
    video_fps = cap.get(cv2.CAP_PROP_FPS) if args.source else 0
    frame_no = 0
    t0 = time.time()
    print("Watching the counter... (q = quit, s = simulate customer, p = Paytm payment received)")

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame_no += 1
        # For a video file use the video's own clock, so timings match the footage
        now = t0 + frame_no / video_fps if video_fps else time.time()
        h, w = frame.shape[:2]

        result = model(frame, classes=[0], conf=config.PERSON_CONFIDENCE, verbose=False)[0]
        boxes = [tuple(b) for b in result.boxes.xyxy.tolist()]
        present = simulate or person_at_counter(boxes, w, h)

        event = tracker.update(present, now)
        if event and event[0] == "start":
            print(f"VISIT START  {hhmmss(event[1])}   (mic on)")
            mic_on = start_mic(recorder)
        elif event and event[0] == "end":
            print(f"VISIT END    {hhmmss(event[2])}   ({event[2] - event[1]:.1f}s)   (mic off, sending to Sarvam...)")
            finish_visit(recorder, mic_on, payments, event[1], event[2])
            mic_on = False

        if not args.headless:
            color = (80, 200, 80) if tracker.in_visit else (150, 150, 150)
            zx1, zx2 = int(config.ZONE_X1 * w), int(config.ZONE_X2 * w)
            zy1, zy2 = int(config.ZONE_Y1 * h), int(config.ZONE_Y2 * h)
            cv2.rectangle(frame, (zx1, zy1), (zx2, zy2), color, 3)
            for x1, y1, x2, y2 in boxes:
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 186, 242), 2)
            label = "CUSTOMER AT COUNTER" if tracker.in_visit else "counter empty"
            if simulate:
                label += "  (simulated)"
            cv2.putText(frame, label, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 2)
            paid_now = payments.total_between(tracker.visit_start, now) if tracker.in_visit else 0
            if paid_now:
                cv2.putText(frame, f"PAID Rs {paid_now:g} (Paytm)", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (80, 200, 80), 2)
            cv2.imshow("BlindSpot - counter camera", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("s"):
                simulate = not simulate
            if key == ord("p"):
                payments.record(config.DEMO_PAYMENT_AMOUNT, now)
                print(f"  PAYMENT  ₹{config.DEMO_PAYMENT_AMOUNT} received on Paytm  {hhmmss(now)}")

    # close an open visit when the video/camera ends
    if tracker.in_visit:
        print(f"VISIT END    {hhmmss(tracker.last_seen)}   (stream ended) - finishing this last visit, a few seconds...")
        finish_visit(recorder, mic_on, payments, tracker.visit_start, tracker.last_seen, background=False)
    cap.release()
    if not args.headless:
        cv2.destroyAllWindows()
    if any(t.name == "visit" and t.is_alive() for t in threading.enumerate()):
        print("Waiting for the last visit's result...")
    print("Stopped.")


if __name__ == "__main__":
    main()

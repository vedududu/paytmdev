"""The counter, running inside the app: camera + YOLO + mic in a background thread.

The app reads snapshot() a few times a second to show the camera and the visit pipeline.
Buttons in the app call toggle_simulate() and pay() (they replace the old s / p keys).
Phases 1-4 logic is reused from visit_detector.py, listener.py, understand.py, outcome.py.
"""
import os
import sys
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np

import config
from listener import MicRecorder
from outcome import price_of
from payments import PaymentFeed
from visit_detector import VisitTracker, finish_visit, hhmmss, person_at_counter

CYAN_BGR, NAVY_BGR, GREY_BGR = (242, 186, 0), (110, 46, 0), (190, 190, 190)


class CounterEngine:
    def __init__(self, camera_index=None):
        self.camera_index = config.CAMERA_INDEX if camera_index is None else camera_index
        self.lock = threading.Lock()
        self.payments = PaymentFeed()
        self.events = deque(maxlen=40)   # (time, kind, text), newest first
        self.visits = {}                 # visit start time -> what we know about that visit
        self.latest_start = None
        self.frame_jpeg = None
        self.in_visit = False
        self.simulate = False
        self.paused = config.START_PAUSED   # starts paused: camera + mic off until you press Start
        self.camera_note = ""
        self._stop = threading.Event()
        self.stream_port = self._start_stream()
        self.thread = threading.Thread(target=self._run, daemon=True, name="counter")
        self.thread.start()

    def _start_stream(self):
        """Serve the camera as an MJPEG video stream on localhost, so the browser plays it smoothly
        (the app just shows <img src=".../stream">, no page refreshes needed). Local only, never the network."""
        engine = self

        class Stream(BaseHTTPRequestHandler):
            def do_GET(self):
                if not self.path.startswith("/stream"):
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
                self.end_headers()
                last = None
                try:
                    while not engine._stop.is_set():
                        with engine.lock:
                            jpg = engine.frame_jpeg
                        if jpg is not None and jpg is not last:
                            self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(jpg))
                            self.wfile.write(jpg + b"\r\n")
                            last = jpg
                        time.sleep(1 / config.STREAM_FPS)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                    pass   # browser tab closed

            def log_message(self, *args):
                pass

        for port in range(config.STREAM_PORT, config.STREAM_PORT + 10):
            try:
                server = ThreadingHTTPServer(("127.0.0.1", port), Stream)
            except OSError:
                continue   # port busy (e.g. an old run), try the next one
            server.daemon_threads = True
            threading.Thread(target=server.serve_forever, daemon=True, name="stream").start()
            return port
        return None

    # ---------- called from the app ----------
    def toggle_simulate(self):
        if not self.paused:
            self.simulate = not self.simulate

    def toggle_pause(self):
        self.paused = not self.paused
        self._event("info", "Counter paused · camera and mic off" if self.paused else "Counter started")

    def pay(self, amount=config.DEMO_PAYMENT_AMOUNT):
        now = time.time()
        self.payments.record(amount, now)
        with self.lock:
            v = self.visits.get(self.latest_start)
            if v and (self.in_visit or now - v.get("end", now) <= config.PAYMENT_GRACE_SECONDS):
                v["paid"] = v.get("paid", 0) + amount
        self._event("payment", f"₹{amount} received on Paytm")

    def snapshot(self):
        with self.lock:
            visit = dict(self.visits[self.latest_start]) if self.latest_start in self.visits else None
            return {"jpeg": self.frame_jpeg, "in_visit": self.in_visit, "simulate": self.simulate, "paused": self.paused,
                    "camera_note": self.camera_note, "visit": visit, "events": list(self.events)}

    def stop(self):
        self._stop.set()

    # ---------- inside ----------
    def _event(self, kind, text):
        with self.lock:
            self.events.appendleft((time.time(), kind, text))

    def _report(self, kind, start, text, **data):
        """Receives each step of a finished visit (from visit_detector.process_visit)."""
        with self.lock:
            v = self.visits.get(start)
            if v is not None:
                if kind == "heard":
                    v.update(heard=data["heard"], stage="understanding")
                elif kind == "wants":
                    v.update(items=data["items"], stage="deciding" if data["items"] else "done")
                    if not data["items"]:
                        v["note"] = "No product asked for"
                elif kind == "result":
                    lost = sum(price_of(i["product"], i["category"]) * i.get("qty", 1)
                               for i in data["items"] if i["outcome"] == "LOST")
                    v.update(result=data["result"], paid=data["paid"], stage="done",
                             items=data["items"], rupees_lost=lost)
                else:   # silent / error
                    v.update(stage="done", note=text)
        self._event(kind, text)

    def _open_camera(self):
        import cv2
        if self.camera_index is None or self.camera_index < 0:
            self.camera_note = "Camera off. Use 'Simulate customer'."
            return None
        cap = (cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW) if sys.platform == "win32"
               else cv2.VideoCapture(self.camera_index))
        if not cap.isOpened():
            self.camera_note = "Camera not found. Close other camera apps, or use 'Simulate customer'."
            return None
        self.camera_note = ""
        return cap

    def _placeholder(self, text=""):
        import cv2
        frame = np.full((480, 640, 3), 245, dtype=np.uint8)
        if text:
            (tw, _), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 2)
            cv2.putText(frame, text, ((640 - tw) // 2, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (131, 112, 91), 2,
                        cv2.LINE_AA)
        return frame

    def _publish(self, frame):
        import cv2
        ok, jpg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
        if ok:
            with self.lock:
                self.frame_jpeg = jpg.tobytes()

    def _start_visit(self, start, recorder):
        try:
            recorder.start()
            mic_on = True
        except Exception as e:
            mic_on = False
            self._event("error", f"Mic could not start: {e}")
        with self.lock:
            self.visits[start] = {"start": start, "stage": "listening", "paid": 0, "mic": mic_on}
            self.latest_start = start
            self.in_visit = True
        self._event("start", f"Customer at counter {hhmmss(start)}" + (" · mic on" if mic_on else ""))
        return mic_on

    def _end_visit(self, start, end, recorder, mic_on):
        with self.lock:
            self.in_visit = False
            v = self.visits.get(start)
            if v:
                v.update(end=end, stage="hearing" if mic_on else "done")
                if not mic_on:
                    v["note"] = "No audio for this visit"
        self._event("end", f"Customer left ({end - start:.0f}s visit) · mic off")
        finish_visit(recorder, mic_on, self.payments, start, end, report=self._report)

    def _run(self):
        import cv2
        cap, model, tried_camera = None, None, False
        tracker, recorder, mic_on = VisitTracker(), MicRecorder(), False

        while not self._stop.is_set():
            # ---- paused: camera released (light off), mic can't start ----
            if self.paused:
                if cap is not None:
                    cap.release()
                    cap = None
                if tracker.in_visit:   # pausing mid-visit ends that visit properly
                    self._end_visit(tracker.visit_start, time.time(), recorder, mic_on)
                    mic_on = False
                tracker, tried_camera, self.simulate = VisitTracker(), False, False
                self._publish(self._placeholder("Counter paused - press Start"))
                time.sleep(0.25)
                continue

            # ---- running: open the camera + load YOLO the first time ----
            if cap is None and not tried_camera:
                tried_camera = True
                self.camera_note = "Starting camera..."
                cap = self._open_camera()
                if cap is not None and model is None:
                    import torch
                    from ultralytics import YOLO
                    torch.set_num_threads(max(1, (os.cpu_count() or 4) // 2))   # leave CPU for the app itself
                    model = YOLO(config.YOLO_MODEL)

            frame, boxes = None, []
            if cap is not None:
                ok, frame = cap.read()
                if not ok:
                    frame = None
            if frame is None:
                frame = self._placeholder("Camera off - use Simulate customer" if cap is None else "")
                time.sleep(0.1)
            else:
                result = model(frame, imgsz=config.YOLO_IMGSZ, classes=[0], conf=config.PERSON_CONFIDENCE,
                               verbose=False)[0]
                boxes = [tuple(b) for b in result.boxes.xyxy.tolist()]
            h, w = frame.shape[:2]
            now = time.time()
            present = self.simulate or person_at_counter(boxes, w, h)
            event = tracker.update(present, now)

            if event and event[0] == "start":
                mic_on = self._start_visit(event[1], recorder)
            elif event and event[0] == "end":
                self._end_visit(event[1], event[2], recorder, mic_on)
                mic_on = False

            # draw: counter zone (cyan during a visit) + a box around each person
            zx1, zx2 = int(config.ZONE_X1 * w), int(config.ZONE_X2 * w)
            zy1, zy2 = int(config.ZONE_Y1 * h), int(config.ZONE_Y2 * h)
            cv2.rectangle(frame, (zx1, zy1), (zx2, zy2), CYAN_BGR if tracker.in_visit else GREY_BGR, 3)
            for x1, y1, x2, y2 in boxes:
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), NAVY_BGR, 2)
            self._publish(frame)

        if cap is not None:
            cap.release()

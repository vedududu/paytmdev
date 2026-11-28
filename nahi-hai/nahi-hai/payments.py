"""Phase 4: where payments come in.

Demo today: pressing "p" in the camera window calls record().
Real product: Paytm's payment notification (the same signal that makes the Soundbox say
"₹20 received") would call record(). Nothing else in the code needs to change.
"""
import threading
import time


class PaymentFeed:
    def __init__(self):
        self._payments = []   # list of (time, amount)
        self._lock = threading.Lock()

    def record(self, amount, t=None):
        with self._lock:
            self._payments.append((time.time() if t is None else t, amount))

    def total_between(self, start, end):
        """Rupees paid between two moments (0 = no payment)."""
        with self._lock:
            return sum(a for t, a in self._payments if start <= t <= end)

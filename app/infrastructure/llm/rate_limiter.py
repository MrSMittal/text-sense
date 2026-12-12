import threading, time

class RateLimiter:
    """Spaces out requests. The limit applies per process."""

    def __init__(self, per_minute: int):
        self.interval = 60 / per_minute
        self.next_at = 0.0
        self.lock = threading.Lock()

    def acquire(self):
        with self.lock:
            now = time.monotonic()
            start = max(now, self.next_at)
            self.next_at = start + self.interval
        time.sleep(start - now)
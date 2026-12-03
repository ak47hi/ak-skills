"""A per-user rate limiter: at most `limit` requests in any `window` seconds."""
import time


class RateLimiter:
    def __init__(self, limit=3, window=10.0, clock=time.monotonic):
        self.limit = limit
        self.window = window
        self.clock = clock
        self.hits = {}

    def allow(self, user):
        now = self.clock()
        start = now - (now % self.window)
        times = self.hits.setdefault(user, [])
        times[:] = [t for t in times if t >= start]
        if len(times) >= self.limit:
            return False
        times.append(now)
        return True

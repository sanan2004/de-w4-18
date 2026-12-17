"""Retry məntiqinin deterministik testi (API lazım deyil): python -m tests.test_extract"""
import requests
from src import extract as ex

class Resp:
    def __init__(self, status, headers=None, body=None): self.status_code, self.headers, self._b = status, headers or {}, body
    def json(self):
        if self._b is None: raise ValueError("bad json")
        return self._b
class Fake:
    def __init__(self, seq): self.seq = list(seq); self.calls = 0
    def get(self, *a, **k):
        self.calls += 1; x = self.seq.pop(0)
        if isinstance(x, Exception): raise x
        return x

waits = []; ex.sleep = waits.append
OK = Resp(200, body={"items": [1]})

# 1) 429 -> Retry-After (2 san + jitter <= 0.5), 503 -> backoff, sonra 200
s = Fake([Resp(429, {"Retry-After": "2"}), Resp(503), OK]); assert ex.fetch_page(s, "d", 1) == {"items": [1]}
assert s.calls == 3 and 2 <= waits[0] <= 2.5 and 1.0 <= waits[1] <= 2.0   # 2-ci cəhd: tavan 2 san, waits
# 2) timeout və qoşulma xətası təkrarlanır
waits.clear(); s = Fake([requests.Timeout(), requests.ConnectionError(), OK]); ex.fetch_page(s, "d", 1); assert s.calls == 3
# 3) 404 -> təkrar cəhd YOX
s = Fake([Resp(404)])
try: ex.fetch_page(s, "d", 1); raise SystemExit("404 retry olunmamalı idi")
except ex.PermanentError: assert s.calls == 1
# 4) hamısı 503 -> MAX_ATTEMPTS-dən sonra RuntimeError, backoff artır
waits.clear(); s = Fake([Resp(503)] * ex.MAX_ATTEMPTS)
try: ex.fetch_page(s, "d", 1); raise SystemExit("istisna gözlənilirdi")
except RuntimeError: assert s.calls == ex.MAX_ATTEMPTS and len(waits) == ex.MAX_ATTEMPTS - 1
assert all(waits[i] <= waits[i + 1] * 2 for i in range(len(waits) - 1)); assert waits[-1] <= ex.BACKOFF_CAP
# 5) korlanmış JSON təkrarlanır
waits.clear(); s = Fake([Resp(200), OK]); ex.fetch_page(s, "d", 1); assert s.calls == 2
print("OK: 5 test keçdi; gözləmələr:", [round(w, 2) for w in waits])

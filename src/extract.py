"""Extract: API-dən bir günün bütün səhifələrini oxuyur, xam cavabları bronze/<tarix>/page_<n>.json kimi saxlayır."""
import json, os, random, time
import requests
from .config import BACKOFF_BASE, BACKOFF_CAP, BASE_URL, BRONZE, MAX_ATTEMPTS, PER_PAGE, TIMEOUT
from .log import get_logger

log = get_logger()

class PermanentError(Exception):
    """Təkrar cəhd mənasızdır (məs. 404): dərhal dayandırılır."""

sleep = time.sleep   # testdə əvəz olunur

def backoff_delay(attempt):
    """Eksponensial backoff + 'equal jitter': yarısı sabit, yarısı təsadüfi.
    Minlərlə klient eyni anda təkrar etməsin deyə gözləmələr səpələnir."""
    ceiling = min(BACKOFF_CAP, BACKOFF_BASE * 2 ** (attempt - 1))
    return ceiling / 2 + random.uniform(0, ceiling / 2)

def retry_after_seconds(resp):
    v = resp.headers.get("Retry-After", "")
    return float(v) if v.replace(".", "", 1).isdigit() else None

def fetch_page(session, date, page):
    """Bir səhifə. 200 → qaytarır; 429 → Retry-After-ə hörmət; 5xx/timeout → backoff; digər 4xx → PermanentError."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        t0 = time.perf_counter()
        try:
            r = session.get(BASE_URL, params={"date": date, "page": page, "per_page": PER_PAGE}, timeout=TIMEOUT)
            status, reason = r.status_code, str(r.status_code)
        except (requests.Timeout, requests.ConnectionError) as e:
            r, status, reason = None, 0, type(e).__name__
        ms = (time.perf_counter() - t0) * 1000
        log.info("HTTP date=%s page=%d attempt=%d status=%d ms=%.0f", date, page, attempt, status, ms)
        if status == 200:
            try:
                return r.json()
            except ValueError:
                reason = "bad_json"           # yarımçıq/korlanmış cavab: təkrar cəhd
        elif status and status != 429 and status < 500:
            raise PermanentError(f"status {status} date={date} page={page}")
        if attempt == MAX_ATTEMPTS:
            log.error("GIVEUP date=%s page=%d attempts=%d last=%s", date, page, attempt, reason)
            raise RuntimeError(f"page {page} of {date} failed after {attempt} attempts (last: {reason})")
        ra = retry_after_seconds(r) if status == 429 else None
        wait = (ra + random.uniform(0, 0.5)) if ra is not None else backoff_delay(attempt)
        log.warning("RETRY date=%s page=%d attempt=%d reason=%s wait=%.2f retry_after=%s", date, page, attempt, reason, wait, ra)
        sleep(wait)

def save_bronze(date, page, payload):
    d = BRONZE / date; d.mkdir(parents=True, exist_ok=True)
    tmp = d / f"page_{page}.json.tmp"
    tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, d / f"page_{page}.json")       # atomik yazma: yarımçıq fayl qalmır

def iter_pages(session, date):
    """Generator: boş səhifəyə və ya qısa səhifəyə qədər oxuyur."""
    page = 1
    while True:
        payload = fetch_page(session, date, page)
        items = payload["items"]
        if not items:
            return
        save_bronze(date, page, payload)
        yield page, payload
        if len(items) < PER_PAGE:
            return
        page += 1

def extract(date):
    with requests.Session() as s:
        pages = rows = 0
        for page, payload in iter_pages(s, date):
            pages += 1; rows += len(payload["items"])
    log.info("EXTRACT_DONE date=%s pages=%d rows=%d", date, pages, rows)
    return pages, rows

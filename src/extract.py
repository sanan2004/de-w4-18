"""Extract: API-dən bir günün bütün səhifələrini oxuyur, xam cavabları bronze/<tarix>/page_<n>.json kimi saxlayır."""
import json, os
import requests
from .config import BASE_URL, BRONZE, PER_PAGE, TIMEOUT
from .log import get_logger

log = get_logger()

def fetch_page(session, date, page):
    r = session.get(BASE_URL, params={"date": date, "page": page, "per_page": PER_PAGE}, timeout=TIMEOUT)
    log.info("HTTP date=%s page=%d status=%d", date, page, r.status_code)
    r.raise_for_status()
    return r.json()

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

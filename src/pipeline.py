"""CLI: python -m src.pipeline 2026-11-03 [--stage extract|transform|load|all]"""
import argparse, datetime as dt, sys
from .extract import extract
from .load import load
from .log import get_logger
from .transform import transform

log = get_logger()

def run(date, stage="all"):
    dt.date.fromisoformat(date)                        # yanlış tarix formatını erkən tutur
    log.info("RUN_START date=%s stage=%s", date, stage)
    if stage in ("extract", "all"):
        extract(date)
    if stage in ("transform", "load", "all"):
        gold = transform(date)
        if stage in ("load", "all"):
            load(gold)
    log.info("RUN_OK date=%s", date)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("date"); ap.add_argument("--stage", default="all", choices=["extract", "transform", "load", "all"])
    a = ap.parse_args()
    try:
        run(a.date, a.stage)
    except Exception:
        log.exception("RUN_FAILED date=%s", a.date); sys.exit(1)

"""Load: gold cədvəlinə (sensor, day) açarı ilə UPSERT. Eyni gün neçə dəfə işləsə də sətir sayı dəyişmir."""
import sqlite3
from .config import DB_PATH
from .log import get_logger

log = get_logger()

DDL = """CREATE TABLE IF NOT EXISTS gold_daily (
    sensor TEXT NOT NULL, day TEXT NOT NULL,
    avg_temp_c REAL NOT NULL, max_pm25 REAL NOT NULL, hours_pm25_gt35 INTEGER NOT NULL,
    loaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (sensor, day))"""
UPSERT = """INSERT INTO gold_daily (sensor, day, avg_temp_c, max_pm25, hours_pm25_gt35)
VALUES (?, ?, ?, ?, ?)
ON CONFLICT (sensor, day) DO UPDATE SET
    avg_temp_c = excluded.avg_temp_c, max_pm25 = excluded.max_pm25,
    hours_pm25_gt35 = excluded.hours_pm25_gt35, loaded_at = CURRENT_TIMESTAMP"""

def load(gold, db_path=DB_PATH):
    rows = [(r.sensor, r.day, float(r.avg_temp_c), float(r.max_pm25), int(r.hours_pm25_gt35)) for r in gold.itertuples()]
    with sqlite3.connect(db_path) as con:           # with: uğurlu olduqda commit, xətada rollback
        con.execute(DDL)
        before = con.execute("SELECT COUNT(*) FROM gold_daily").fetchone()[0]
        con.executemany(UPSERT, rows)
        after = con.execute("SELECT COUNT(*) FROM gold_daily").fetchone()[0]
    log.info("LOAD day=%s upserted=%d count_before=%d count_after=%d", rows[0][1], len(rows), before, after)
    return before, after

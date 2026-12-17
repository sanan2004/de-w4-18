"""Eyni günü təkrar işə salıb COUNT(*)-un dəyişmədiyini göstərir: python -m src.prove_idempotency 2026-11-03"""
import sqlite3, sys
from .config import DB_PATH
from .pipeline import run

day = sys.argv[1]
def count():
    with sqlite3.connect(DB_PATH) as c:
        return c.execute("SELECT COUNT(*) FROM gold_daily").fetchone()[0]
print("COUNT(*) əvvəl      :", count())
for i in (1, 2):
    run(day)
    print(f"{i}-ci təkrardan sonra:", count())

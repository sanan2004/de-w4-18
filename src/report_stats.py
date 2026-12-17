"""logs/pipeline.log-dan REPORT.md üçün rəqəmləri çıxarır: python -m src.report_stats"""
import re, sqlite3
from collections import Counter
from .config import DB_PATH, LOG_FILE

http = Counter(); retries = 0; waits = []; runs = Counter(); gave_up = 0
for line in LOG_FILE.read_text(encoding="utf-8").splitlines():
    if m := re.search(r" HTTP .* status=(\d+)", line): http[int(m[1])] += 1
    if m := re.search(r"RETRY .* wait=([\d.]+)", line): retries += 1; waits.append((float(m[1]), line[:19], re.search(r"date=(\S+) page=(\d+)", line).groups()))
    if "RUN_START" in line: runs["start"] += 1
    if "RUN_OK" in line: runs["ok"] += 1
    if "GIVEUP" in line: gave_up += 1
total = sum(http.values())
print(f"cəmi HTTP sorğu: {total}")
for k in sorted(http): print(f"  status {k}: {http[k]}")
print(f"429: {http[429]} | 503: {http[503]} | timeout/qoşulma xətası (status 0): {http[0]}")
print(f"təkrar cəhd (RETRY): {retries} | imtina (GIVEUP): {gave_up}")
w = max(waits); print(f"ən uzun gözləmə: {w[0]:.2f} san ({w[1]}, tarix={w[2][0]}, səhifə={w[2][1]})")
print(f"run: {runs['start']} başladı, {runs['ok']} uğurlu")
con = sqlite3.connect(DB_PATH)
print("gold sətir sayı:", con.execute("SELECT COUNT(*) FROM gold_daily").fetchone()[0])
print("PM2.5 > 35 olan saatların sayına görə ilk 3:")
for r in con.execute("SELECT sensor, day, hours_pm25_gt35, max_pm25 FROM gold_daily ORDER BY hours_pm25_gt35 DESC, max_pm25 DESC LIMIT 3"): print("  ", r)
print("ən yüksək max PM2.5:", con.execute("SELECT sensor, day, max_pm25 FROM gold_daily ORDER BY max_pm25 DESC LIMIT 1").fetchone())

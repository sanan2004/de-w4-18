# de-w4-18 — Həftə 4, ID 18

## Quraşdırma (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

## İşə salma
Bir terminalda API (ID 18):
```powershell
.\.venv\Scripts\python src\mock_api_w4.py 18
```
İkinci terminalda pipeline (bir gün və ya 7 gün):
```powershell
.\.venv\Scripts\python -m src.pipeline 2026-11-03
1..7 | ForEach-Object { .\.venv\Scripts\python -m src.pipeline ("2026-11-0{0}" -f $_) }
.\.venv\Scripts\python -m src.prove_idempotency 2026-11-03   # COUNT(*) dəyişmir
.\.venv\Scripts\python -m src.report_stats                   # REPORT üçün rəqəmlər
.\.venv\Scripts\python -m tests.test_extract                 # retry testləri
```
Müdafiədə retry/xəta ehtimalını dəyişmək: `$env:MAX_ATTEMPTS=3; $env:BACKOFF_BASE=0.5` (`src/config.py`), xəta ehtimalı üçün `mock_api_w4.py`-də `FAIL`.

## Airflow
Airflow Windows-da yerli işləmir: WSL2 (Ubuntu) və ya Docker lazımdır. WSL-də:
```bash
export AIRFLOW_HOME=~/airflow; pip install apache-airflow
ln -s /mnt/c/Users/User/Desktop/task/de-w4-18/dags/week4_18.py $AIRFLOW_HOME/dags/
airflow dags test week4_18 2026-11-03
airflow dags backfill week4_18 -s 2026-11-01 -e 2026-11-07
```

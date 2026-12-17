"""Həftə 4 — ID 18: etibarsız API-dən idempotent pipeline (extract → transform → load).

Hər run bir gün üçündür: {{ ds }} məntiqi tarix kimi ötürülür, ona görə backfill hər günü ayrıca və təkrarlana bilən şəkildə işlədir.
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.python import PythonOperator

PROJECT = str(Path(__file__).resolve().parent.parent)   # src/ paketi tapılsın
if PROJECT not in sys.path:
    sys.path.insert(0, PROJECT)

from src.extract import extract          # noqa: E402
from src.load import load                # noqa: E402
from src.transform import read_gold, transform  # noqa: E402

default_args = {
    "owner": "student-18",
    "retries": 3,                          # task səviyyəsində əlavə təhlükəsizlik şəbəkəsi
    "retry_delay": timedelta(seconds=30),
    "retry_exponential_backoff": True,
}

def _extract(ds, **_):
    extract(ds)

def _transform(ds, **_):
    transform(ds)

def _load(ds, **_):
    load(read_gold(ds))

with DAG(
    dag_id="week4_18",
    description="API → bronze → silver → gold → SQLite upsert (ID 18)",
    start_date=datetime(2026, 11, 1),
    end_date=datetime(2026, 11, 7),        # backfill dövrü: 2026-11-01 … 2026-11-07
    schedule="@daily",
    catchup=True,
    max_active_runs=1,                     # API-ni yükləməmək üçün günlər ardıcıl
    default_args=default_args,
    tags=["week4", "id18"],
) as dag:
    t_extract = PythonOperator(task_id="extract", python_callable=_extract)
    t_transform = PythonOperator(task_id="transform", python_callable=_transform)
    t_load = PythonOperator(task_id="load", python_callable=_load)
    t_extract >> t_transform >> t_load

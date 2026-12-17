"""Pipeline parametrləri. Müdafiədə dəyişmək üçün mühit dəyişənləri ilə də verilə bilər."""
import os
from pathlib import Path

SID = 18
ROOT = Path(__file__).resolve().parent.parent
# 127.0.0.1: Windows-da "localhost" əvvəl IPv6 (::1) sınayır və hər sorğuya ~2 san əlavə edir
BASE_URL = os.getenv("API_URL", "http://127.0.0.1:8000/v1/readings")
PER_PAGE = 20
TIMEOUT = (3.05, 10)          # (qoşulma, oxuma) saniyə
BRONZE = ROOT / "bronze"
SILVER = ROOT / "silver"
GOLD = ROOT / "gold"
DB_PATH = ROOT / "gold.db"
LOG_FILE = ROOT / "logs" / "pipeline.log"
PM25_LIMIT = 35.0

# retry siyasəti
MAX_ATTEMPTS = int(os.getenv("MAX_ATTEMPTS", 6))      # bir səhifə üçün maksimum cəhd
BACKOFF_BASE = float(os.getenv("BACKOFF_BASE", 1.0))  # 1, 2, 4, 8, 16 san ...
BACKOFF_CAP = float(os.getenv("BACKOFF_CAP", 30.0))

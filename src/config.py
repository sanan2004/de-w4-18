"""Pipeline parametrləri. Müdafiədə dəyişmək üçün mühit dəyişənləri ilə də verilə bilər."""
import os
from pathlib import Path

SID = 18
ROOT = Path(__file__).resolve().parent.parent
BASE_URL = os.getenv("API_URL", "http://localhost:8000/v1/readings")
PER_PAGE = 20
TIMEOUT = (3.05, 10)          # (qoşulma, oxuma) saniyə
BRONZE = ROOT / "bronze"
SILVER = ROOT / "silver"
DB_PATH = ROOT / "gold.db"
LOG_FILE = ROOT / "logs" / "pipeline.log"
PM25_LIMIT = 35.0

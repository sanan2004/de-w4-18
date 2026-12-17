"""Transform: bronze (xam JSON) -> silver (Parquet, düzgün tiplər) -> gold (sensor × gün aqreqatı)."""
import json
import pandas as pd
from .config import BRONZE, GOLD, PM25_LIMIT, SILVER
from .log import get_logger

log = get_logger()

def read_bronze(date):
    files = sorted((BRONZE / date).glob("page_*.json"), key=lambda p: int(p.stem.split("_")[1]))
    if not files:
        raise FileNotFoundError(f"bronze/{date} boşdur: əvvəl extract işləməlidir")
    rows = []
    for f in files:
        rows += json.loads(f.read_text(encoding="utf-8"))["items"]
    return pd.DataFrame(rows)

def to_silver(date):
    df = read_bronze(date); n0 = len(df)
    df = df.astype({"sensor": "string", "city": "string"})
    df["ts"] = pd.to_datetime(df["ts"], format="%Y-%m-%dT%H:%M:%S")
    df["temp_c"] = pd.to_numeric(df["temp_c"], errors="coerce").astype("float64")
    df["pm25"] = pd.to_numeric(df["pm25"], errors="coerce").astype("float64")
    nulls = int(df[["temp_c", "pm25"]].isna().any(axis=1).sum()); df = df.dropna(subset=["temp_c", "pm25"])
    wrong_day = int((df["ts"].dt.strftime("%Y-%m-%d") != date).sum()); df = df[df["ts"].dt.strftime("%Y-%m-%d") == date]
    dups = int(df.duplicated(["sensor", "ts"]).sum()); df = df.drop_duplicates(["sensor", "ts"]).sort_values(["sensor", "ts"]).reset_index(drop=True)
    out = SILVER / f"date={date}"; out.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out / "readings.parquet", index=False)       # üstünə yazır: təkrar işə salma eyni nəticə verir
    log.info("SILVER date=%s rows_in=%d rows_out=%d null_dropped=%d wrong_day=%d duplicates=%d", date, n0, len(df), nulls, wrong_day, dups)
    return df

def to_gold(df, date):
    g = (df.assign(over=df["pm25"] > PM25_LIMIT).groupby("sensor", as_index=False)
           .agg(avg_temp_c=("temp_c", "mean"), max_pm25=("pm25", "max"), hours_pm25_gt35=("over", "sum")))
    g["avg_temp_c"] = g["avg_temp_c"].round(2); g["hours_pm25_gt35"] = g["hours_pm25_gt35"].astype(int)
    g.insert(1, "day", date)
    log.info("GOLD date=%s rows=%d", date, len(g))
    return g

def transform(date):
    gold = to_gold(to_silver(date), date)
    out = GOLD / f"date={date}"; out.mkdir(parents=True, exist_ok=True)
    gold.to_parquet(out / "gold.parquet", index=False)      # Airflow task-ları arasında ötürmə üçün
    return gold

def read_gold(date):
    return pd.read_parquet(GOLD / f"date={date}" / "gold.parquet")

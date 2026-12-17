# Həftə 4 — Hesabat (ID 18)

**Şəhər:** Şəki · **Sensorlar:** S18-1 … S18-5 (5 sensor) · **API xəta ehtimalı:** 23% (15% + 18 % 10 · 1%)

Bütün rəqəmlər [`logs/pipeline.log`](logs/pipeline.log) faylından `python -m src.report_stats` ilə çıxarılıb.
Log faylı bütün işə salmaları əhatə edir: 7 günün ilk yüklənməsi (2026-11-01 … 11-07), 03-ün 4 dəfə təkrarı (idempotentlik sübutu) və DAG task-larının 05-ə qarşı yoxlanması.

## API kəşfi (Tapşırıq 1)
- `per_page=20` ilə bir gün **6 səhifədir** (5 sensor × 24 saat = 120 sətir); 7-ci səhifə boşdur — generator bunu dayanma siqnalı kimi istifadə edir.
- Gördüyüm status kodları: **200**, **429** (`Retry-After: 2` başlığı ilə), **503**; səhv yol üçün **404**.

## Log statistikası (Tapşırıq 6)
| Göstərici | Dəyər |
|---|---|
| Cəmi HTTP sorğu | **108** |
| Uğurlu (200) | 84 |
| 429 (Too Many Requests) | **6** |
| 503 (Service Unavailable) | **18** |
| Timeout / qoşulma xətası | 0 |
| Təkrar cəhd (RETRY sətirləri) | **24** (hər xətalı cavab = 1 təkrar) |
| İmtina (bütün cəhdlər bitdi) | 0 |
| Ən uzun gözləmə | **2,39 san** — 2026-11-02, səhifə 1 (429 cavabı: `Retry-After` 2 san + jitter) |
| Uğurlu run (pipeline) | 11 / 11 |

Faktiki xəta nisbəti 24/108 ≈ 22%, API-nin nəzəri 23% ehtimalına uyğundur.

## Gold nəticələri
`gold_daily` cədvəlində **35 sətir** var (5 sensor × 7 gün).
- PM2.5 > 35 olan **saatların sayına görə ən çox həddi aşan:** **S18-1, 2026-11-01 — 10 saat** (maks. 52,2 µg/m³). Sonrakılar: S18-4 / 11-06 (7 saat), S18-1 / 11-03 (7 saat).
- Ən yüksək PM2.5 qiyməti: S18-1, 2026-11-07 — 58,7 µg/m³.

## İdempotentlik sübutu (Tapşırıq 4)
`python -m src.prove_idempotency 2026-11-03` ([`logs/idempotency_proof.txt`](logs/idempotency_proof.txt)):
```
COUNT(*) əvvəl      : 35
1-ci təkrardan sonra: 35
2-ci təkrardan sonra: 35
```
Log sətirləri: `LOAD day=2026-11-03 upserted=5 count_before=35 count_after=35`.

## Airflow (Tapşırıq 5)
`dags/week4_18.py`: DAG `week4_18`, `extract >> transform >> load`, `ds` ilə günlük partisiya, `retries=3`, `catchup=True`, 2026-11-01 – 2026-11-07.
> **Qeyd:** Airflow Windows-da yerli işləmir (WSL/Docker bu kompüterdə yoxdur). DAG faylı sintaksis və quruluş baxımından yoxlanıb və task funksiyaları `ds` ilə icra edilib; real `airflow dags backfill` və UI ekranları üçün `README.md`-dəki addımlara bax.

## Maraqlı məsləhətlər
- İstifadə etdim: `curl -i` ilə başlıqlara baxmaq (`Retry-After`), `mock_api_w4.py` kodunu oxumaq.
- **Nə öyrəndim (bir cümlə):** _TODO — öz sözlərinlə yaz_

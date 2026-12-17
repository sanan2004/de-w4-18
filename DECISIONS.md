# Qərar jurnalı

## 1. Retry sayı və gecikmə
**Qərar:** səhifə üçün maksimum 6 cəhd; gözləmə = `min(30, 1·2^(n-1))` saniyənin yarısı sabit + yarısı təsadüfi ("equal jitter"); 429-da `Retry-After` başlığı + 0–0,5 san jitter; 503, timeout və qoşulma xətası təkrarlanır, digər 4xx (404 kimi) təkrarlanmır.
**Niyə:** API-nin xəta ehtimalı 23%-dir; bir səhifənin ardıcıl 6 dəfə uğursuz olma ehtimalı 0,23⁶ ≈ 0,15% — 6 cəhd kifayətdir, lakin sonsuz döngü yoxdur. Jitter eyni anda təkrar edən klientlərin server üzərində "sürü effekti" yaratmasının qarşısını alır.
**Rədd edilən:** (a) sabit `sleep(2)` — çoxlu klient eyni anda qayıdır; (b) jittersiz saf eksponensial — gecikmələr sinxron qalır; (c) 4xx-in hamısını təkrarlamaq — 404 heç vaxt düzəlməz, vaxt itkisidir.

## 2. İdempotentlik üsulu
**Qərar:** gold cədvəlində `PRIMARY KEY (sensor, day)` və `INSERT … ON CONFLICT DO UPDATE` (SQLite upsert); silver/bronze fayllar atomik şəkildə (`os.replace`) və eyni yola üstünə yazılır.
**Niyə:** eyni gün neçə dəfə işləsə də nəticə eynidir (COUNT 35 qalır, dəyərlər yenilənir). Pipeline yarıda qırılsa, sadəcə yenidən işə salınır.
**Rədd edilən:** (a) `INSERT` + əvvəlcə `DELETE` günü — iki əmr arasında qırılma data itkisi yaradar, upsert isə tək atomik əmrdir; (b) `INSERT OR REPLACE` — sətri silib yenidən yazır, gələcəkdə əlavə sütunları/aid məlumatı itirə bilər; (c) pandas `to_sql(if_exists="append")` — təkrar işə salanda dublikat yaradır.

## 3. Partisiyalama
**Qərar:** hər qat gün üzrə bölünür: `bronze/<tarix>/page_<n>.json`, `silver/date=<tarix>/readings.parquet`, `gold/date=<tarix>/gold.parquet`; Airflow-da hər run bir `ds` günüdür.
**Niyə:** gün ən kiçik təkrar işlənə bilən vahiddir: yalnız uğursuz günü yenidən işlətmək, backfill etmək və bir gündən başqasına toxunmamaq mümkündür.
**Rədd edilən:** tək böyük fayl/cədvəl və hər dəfə hamısını yenidən işləmək — bir gün xəta versə hamısını təkrar yükləmək lazım olardı və API-yə lazımsız yük düşərdi.

## 4. Baza seçimi
**Qərar:** SQLite. **Niyə:** quraşdırma yoxdur, `ON CONFLICT` dəstəkləyir, tapşırıq ölçüsünə (35 sətir) kifayət edir. **Rədd edilən:** PostgreSQL — əlavə server və parol idarəsi tələb edir, bu məsələ üçün artıqdır.

## 5. `127.0.0.1` vs `localhost`
**Qərar:** URL-də `127.0.0.1`. **Niyə:** Windows-da `localhost` əvvəl IPv6 (::1) sınayır və hər sorğuya təxminən 2 san əlavə edirdi; server isə yalnız IPv4-də dinləyir.

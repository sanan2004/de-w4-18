# Süni intellekt istifadəsi

Bu işin kodunu və sənədlərini **Claude (Anthropic, Claude Code)** ilə birlikdə hazırlamışam. Konkret olaraq AI:
- `src/` (extract, retry/backoff/jitter, transform, load, CLI, statistika skripti), `tests/test_extract.py` və `dags/week4_18.py` kodunu yazdı;
- API-ni curl ilə yoxladı, pipeline-ı 7 gün üçün işə saldı və idempotentlik yoxlamasını icra etdi;
- `REPORT.md` (rəqəmləri `src/report_stats.py` ilə logdan çıxarıb) və `DECISIONS.md` mətnlərini yazdı;
- Airflow yerli işləmədiyi üçün DAG-ı real Airflow-da deyil, sintaksis yoxlaması və task funksiyalarının birbaşa çağırılması ilə yoxladı (REPORT-da qeyd olunub).

Mənim payım: tapşırığın tələblərini verdim, nəticələri yoxlayıram, ekran görüntülərini özüm çəkirəm və müdafiədə kodu özüm izah edəcəyəm. İzah edə bilmədiyim hissə mənim işim sayılmır — buna görə müdafiədən əvvəl `src/extract.py` (retry məntiqi) və `src/load.py` (upsert) fayllarını oxuyub başa düşməliyəm.

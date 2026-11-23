# PROCESS_RULES (D-134/D-135 dersleri)
1. Verifier izin/limit listesini ELLE degil, brief'in allowlist JSON'undan okur.
2. Verifier PASS + gate ALLOW sonrasi COMMIT ayni turda yapilir; commit'siz yama birakilmaz.
3. Commit'siz calisma agacinda `git checkout -- <dosya>` YASAK (yamayi siler).
4. Teshis doctor ciktisi olmadan konulmaz; tek-sinyal cikarim yasak.
5. Resume brief'leri olcum-first ve idempotent; iterasyon tavani 3.
6. Limit supersession DECISION_LOG'a beyan edilir (ornek: D-134 260 -> D-135 280).
7. Runtime jsonl (office_events/verify) "kirli agac" sayilmaz; kaynak M sayilir.
8. Pano durum kanali degildir; token karsilastirmasini doktor yapar (AGENTS.md eski §10'dan tasindi, D-150).
9. Uzun oturumda (>150k token) kucuk modeller gorevi karistirir -> yeni oturum + kisa kapanis brief'i (AGENTS.md eski §10'dan tasindi, D-150).

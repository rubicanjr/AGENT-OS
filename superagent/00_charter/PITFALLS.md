# PITFALLS — Gecmisten bilinen tuzaklar

Kaynak: `AGENTS.md` §10 (`master @ 29095fb`), D-150 ile BIREBIR tasindi (silme yok). `AGENTS.md` bu dosyaya atif yapar; her brief'te okunur.
Asagidaki maddeler tasinan metnin bayt-esit kopyasidir; yeni tuzak eklenirse sona, kendi karar numarasiyla eklenir.

## 10. Gecmisten bilinen tuzaklar

- Commit'siz yamanin `git checkout` ile kaybi (clip.exe) -> PROCESS_RULES #3.
- Verifier izin listesini elle kopyalamak -> sahte FAIL -> allowlist JSON zorunlu.
- Bir ajan donmus dosyaya dokundu (D-124 Cowork) -> donmus liste her turda kontrol.
- Pano durum kanali degildir; token karsilastirmasini doktor yapar.
- Testlerin gercek journal'a yazmasi (D-129'da yakalandi) -> gecici journal repo icinde.
- Uzun oturumda (>150k token) kucuk modeller gorevi karistirir -> yeni oturum + kisa kapanis brief'i.
- BUILDER'in verifier'i kendisi kosmasi (D-129 errata) -> olcumu CI (GitHub Actions) kosar; BUILDER'in yerel kosumu kanit SAYILMAZ.

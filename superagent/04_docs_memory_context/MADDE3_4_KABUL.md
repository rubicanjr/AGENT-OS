# Madde 3 ve 4 kabul kayitlari — olcumler (2026-12-23)

Olculen surum: `af03c293691463cfc6cd6808f75d46d308ffb059` (operatorun Windows 11 bilgisayari, `AGENT-OS-MAIN`).
Olcen: Devin (BUILDER). Kabul karari operatorundur; bu kaydin merge'i kabul sayilir.

## Madde 4 — Tek tikla konsol baglantisi

| Olcut | Olcum | Sonuc |
|---|---|---|
| Soguk acilis | Uc servis kapatildi (8765/8767/8899 yanitsiz), masaustu `OFIS_AC.lnk` calistirildi; Chrome'da BRIDGE ONLINE + KONSOL ONLINE | GECTI |
| Servis yeniden baslatma | `ofis_servis.py --kapat` + `--baslat`; ayni sekmede ikisi de ONLINE (D-244) | GECTI |
| Ham token URL'de yok | Adres cubugu `127.0.0.1:8899`; `#pair=` parcasi kalmiyor | GECTI |
| Sayfa kaynaginda yok | `/` ve `office3d_console.js` icinde token bicimli dizi 0 | GECTI |
| Tarayici depolamasinda yok | `office3d/` kodunda depolama API'si 0; localStorage/sessionStorage/cookie 0 (eslesmemis sekmede olculdu) | GECTI |
| Loglarda yok | Uc logda `pair=` 0; 32+ karakterlik eslesmelerin tamami ayrac cizgisi | GECTI |
| Gecersiz oturum reddi | Gecersiz oturum 401, oturumsuz 401, gecersiz bilet 401 | GECTI |

Token dosyasi okunmadi; sizinti taramasi bicim uzerinden yapildi.
Acik: [CAPABILITY_GAP: sayfa_yenileme_kapsam_disi] sayfa yenilenince konsol duser, `OFIS_AC` yeniden baglar.

## Madde 3 — Referans ofis duzeni

| Olcut | Olcum (izometrik gorunum, varsayilan kamera) | Sonuc |
|---|---|---|
| Cam toplanti odalari, calisma adalari, oturma alani, mutfak, resepsiyon | Hepsi ayni karede secilir (ekran goruntusu olcumu) | GECTI |
| Gorev panosu korunur | Pano sutunlari ve gorevler canli, BRIDGE ONLINE | GECTI |
| Etkilesim korunur | VERIFIER karakterine tiklama (sentetik isaretci olayi): kart `WAITING_DECISION · T-3D-3 · D-123`, gorev secici `T-3D-3` | GECTI |
| Ozel modeller korunur | Kart modeli `AGENT_OS_KADIN_TEKNIK_UZMAN.glb` | GECTI |

Acik: ofis Klasik gorunumle acilir, izometrik dugmeyle secilir. Izometrik gorunumde karakter hareketi yok (madde 5).

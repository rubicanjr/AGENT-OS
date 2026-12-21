# D-223 · Doğal karakter hareketi: bacak döngüsü, kol rigi ve klavye kullanımı

## KARAR ID
D-223 · FULL_SECURE değil (güvenlik/kontrol düzlemi dışı; yalnız görüntü katmanı) · 21 Aralık 2026

## ROL
Devin ARCHITECT ve BUILDER. GitHub Actions VERIFIER. Rubi operatör ve COMMITTER.

## HEDEF
Roadmap madde 5 (doğal karakter hareketi) ilk dilimi: prosedürel karakter yürürken bacaklar
anti-faz salınır, dizler savunma fazında kıvrılır, kalça yarım döngüde iner; kollar bacakların
ters fazında sallanır. Oturma/ayakta durma ani değil 0.4 sn blend ile geçer. IN_PROGRESS'te
eller klavye üstüne iner ve vuruş salınımı yapar. GLB avatarlar iskeletsiz statik mesh olduğu
için (ölçüldü: skins=0, animations=[]) yalnız bütün-gövde yürüme ofseti uygulanır.

## KANIT
Taban 7c0cf05 (PR #67 merge). FK ölçümü: ayak y ∈ [0, 0.16], her yarım döngüde temas <0.06.
El FK: z=0.521 (klavye 0.52), y=0.779 (klavye üstü 0.77). node office3d_d223_test.mjs 15/15 PASS.
Regresyon: harness 70 OK / 0 FAIL, astar 33/33, d213 57 PASS — değişiklik sonrası birebir.
Scope Ladder 2 (mevcut rig genişletme) yeterli; yeni varlık, paket, CDN YOK.

## DONDURULMUS
İzin dışındaki tüm yollar. Son üç yol (INDEPENDENT_REVIEW, review.json, DECISION_LOG) yalnız operatör.

## TRAP LISTESI
T1–T6 kapsam, QA 5/3/0, mutlak yollar, iç kanıt, limit payı, CI rol ayrımı.
T7–T11 izole günlük, yetki genişletme yok, tam regresyon, iç kanıt, ayrı betikler.
T12–T16 yeni varlık/lisans/paket/CDN yok; kalıcı oturum yok; sır çıktısı yok.
Determinizm: pozisyon ve poz yalnız olay+tick'ten; vuruş/idle salınımı rotasyon-only display (mevcut desen).

## LIMIT + HEDEF
D-223_allowlist.json limits üst sınırdır. anim.js 193→236 ölçüldü, sınır 260 (supersession beyanı:
önceki karar limiti yoktu, D-124 çıkışlı dosya ilk kez bu kararda ölçülü sınıra bağlanır).

## ARTEFAKT LISTESI
| Yol | Mevcut | Hedef / sınır | İzin verilen değişiklik |
|---|---:|---:|---|
| `office3d/office3d_anim.js` | 193 | 236 / 260 | Bacak döngüsü, poz blend state'i (posePrev/posing), kol salınımı, klavye pozu, GLB ofset. |
| `office3d/office3d_assets.js` | 166 | 179 / 210 | Omuz+dirsek menteşeli kol rigi (makeCharacter içinde). |
| `scripts/office3d_d223_test.mjs` | yeni | 133 / 160 | FK ayak teması, klavye hizası, blend monotonluğu, determinizm, GLB ofset testleri. |
| `scripts/ci_verify.sh` | 73 | 74 / 80 | Tek satır: d223 node testi sub kaydı (d213_tests_ci_disi gap'i bu karar için kapanır). |
| `scripts/office_verifier_d223.ps1` | yeni | 113 / 135 | D-139 şablonu, yalnız karar kimliği değişir. |

## SELF-TEST TANIMI
R1 uyluklar anti-faz (thighL.x === -thighR.x her tick).
R2 ayak FK y ∈ [-0.02, 0.30]; her yarım döngüde en az bir ayak <0.06.
R3 otururken el z klavye bandında (±0.09), y ∈ [0.68, 0.88], x klavye genişliğinde.
R4 oturma blendi monoton azalan, son kalça y = 0.45, ara değer var (ani geçiş yok).
R5 aynı olay dizisi iki koşuda birebir aynı mover snapshot'ı (determinizm 1e-12).
R6 mevcut harness (70 OK), astar (33/33), d213 (57) birebir geçer.
R7 GLB avatar yürürken y ofseti ≤0 değişken, durunca 0.
R8 verifier bayt-kopya COPY_CHECK PASS; CI windows dry-run PASS.

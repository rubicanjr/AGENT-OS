# D-248 · GLB karaktere çalışma anında iskelet (tek karakter denemesi)

## KARAR ID
D-248 · FULL_SECURE (korunan yol `office3d/**`) · taban `origin/master`. D-247 başka bir konu için aday yazıldığından atlandı.

## ROL
Devin ARCHITECT ve BUILDER. İnceleme bağımsız, merge kullanıcıda.

## HEDEF
Yol haritası madde 5: özel GLB modelli karakter çalışırken sandalyeye otursun, klavye kullansın, kalksın ve yürüsün.
İlk dilim yalnız BUILDER rolü. Diğer dört rol bugünkü gibi kalır. Kullanıcı bu seçeneği (A) 2026-12-23'te onayladı.

## KANIT
- `office3d/office3d_layout.js` `bindActor`: prosedürel iskelet `rig.hips.visible = false` ile gizlenir, GLB rijit eklenir.
- `office3d/office3d_layout.js` `liveTarget`: `IN_PROGRESS` için `pose: "stand"`, sandalyenin yanı.
- `office3d/office3d_anim.js` `applyPose`: oturma, klavye, yürüme ve kalkma açıları prosedürel rig üzerinde hazır (D-223).
- `superagent/03_briefs/D-223_REPORT.md`: GLB'lerde skins=0, animations=[].

## TASARIM
1. Yeni varlık, paket, rota ya da ağ isteği yok. GLB dosyaları ve `serve.py` özetleri değişmez; iskelet bellekte kurulur.
2. `office3d_layout.js` içinde `buildSkin(avatar)`: mesh köşelerini karakter uzayına taşır, boy ve genişliğe göre
   kalça, uyluk, diz, gövde, omuz, dirsek kemikleri kurar, köşe ağırlıklarını hesaplar, `THREE.SkinnedMesh` üretir.
   Eklem çevresinde ağırlık iki kemik arasında yumuşak geçer; ağırlık toplamı her köşede 1.
3. Açılar tek kaynaktan gelir: `applyPose` rig'i günceller, `rig.sync()` aynı açıları kemiklere kopyalar.
   `office3d_anim.js` değişmez.
4. `office3d.js` `tick`: iskeletli karakterde bütün gövdeyi eğmek yerine `rig.sync()` çağrılır.
5. `liveTarget`: yalnız iskeleti kurulmuş rolde `IN_PROGRESS` hedefi sandalyenin kendisi ve `pose: "sit"`.
6. Uygun olmayan modelde (köşe yok, sonlu olmayan değer, beklenmeyen boy oranı, köşe üst sınırı aşımı)
   iskelet kurulmaz, bugünkü rijit davranış sürer. Hata sahneyi düşürmez.
7. Tıklama, durum halkası, balon ve malzeme korunur; yeni mesh `userData.role` taşır ve `rig.targets` içine girer.

## DONDURULMUS
İzin listesi dışındaki her yol. Özellikle `office3d/serve.py`, `office3d_anim.js`, `office3d_isometric.js`, günlük, başlatıcılar, Bridge.

## TRAP LISTESI
`superagent/00_charter/TRAP_LIST.md` T1-T16 geçerlidir. Tehditler:
- Bozuk ya da çok büyük modelle tarayıcı kilitlenmesi: köşe üst sınırı ve rijit davranışa dönüş.
- Yanlış role bağlama, tıklamanın bozulması: rol ve hedef testi.
- Yarım kurulumda sahnede çift ya da kayıp karakter: kurulum bitmeden sahne değişmez.
- Sahte kabul: sentetik model sonucu gerçek model sonucu gibi yazılmaz.

## LIMIT + HEDEF
Sınırlar `D-248_allowlist.json` içindedir.

## ARTEFAKT LISTESI (tek tek sayili)
1. `office3d/office3d_layout.js` · iskelet kurma, eşitleme, hedef seçimi
2. `office3d/office3d.js` · yalnız `tick` içindeki avatar satırları
3. `scripts/office3d_d248_test.mjs` · yeni test, gerçek `vendor/three.module.min.js` ile
4. `scripts/ci_verify.sh` · tek test satırı
5. `scripts/office_verifier_d248.ps1` · D-139 kopyası
6. `superagent/03_briefs/D-248_BRIEF.md`, `D-248_allowlist.json`, `D-248_REPORT.md`
7. `superagent/04_docs_memory_context/qa_reports/D-248.json`

## SELF-TEST LISTESI
R1 Her köşede ağırlık toplamı 1 ve tüm değerler sonlu.
R2 Dinlenme pozunda köşeler özgün konumda (sapma < 1 mm).
R3 Otururken kalça sandalye yüksekliğinde, ayak zeminde; ayak ile zemin farkı < 3 cm.
R4 Klavye pozunda eller klavye hizasında; sapma < 6 cm.
R5 Yürürken ayak zemine girmez, her yarım döngüde temas < 6 cm.
R6 Kalkma bitmeden karakter yer değiştirmez.
R7 Uygun olmayan modelde rijit davranış ve eski hedef sürer.
R8 Diğer dört rolün hedefi ve pozu öncekiyle aynı.
R9 Mevcut sahne, A*, D-213 ve D-223 testleri geçer.
R10 Tarayıcıda çekilen video: sentetik modelle bulutta, gerçek modelle PC geldiğinde.

## CAPABILITY GAPS
- [CAPABILITY_GAP: gercek_glb_bulutta_yok] Modeller Git dışında, yalnız kullanıcının PC'sinde. R1-R9 sentetik insan mesh'iyle
  ölçülür. Kolların gövdeden ayrılması, omuz ve diz bozulması ve GLB sandalye hizası gerçek modelle ölçülmeden PR açılmaz.
- [CAPABILITY_GAP: izometrik_hareket_yok] İzometrik görünümde karakterler sabit kalır; ayrı karar.
- [CAPABILITY_GAP: parmak_animasyonu_yok] Eller tek parça hareket eder.

## REDDEDILENLER
- Beş role birden uygulama: yol haritası tek karakterle başlamayı ister.
- GLB dosyalarını yeniden yazma: `serve.py` özetleri ve kullanıcı varlıkları değişirdi.
- İskeletli yeni modeller (B) ve çalışırken basit karakter (C): kullanıcı A'yı seçti.

## CIKTI
Rapor, QA öz değerlendirmesi, video. Verify kaydı yazılmaz; bağımsız inceleme ayrı oturumdadır.

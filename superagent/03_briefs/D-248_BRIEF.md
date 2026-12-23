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
3. Poz tek kaynaktan gelir: `applyPose` rig'i günceller, `rig.sync()` bacak, gövde ve yürüme açılarını VE kalça
   yüksekliğini kemiklere taşır (O-1). Kemikler `rig.group` altındadır, avatar kökü 0'da tutulur: çift dönüşüm yok.
   Klavye pozunda kol açıları modelin kendi kol boyundan iki eklemli çözümle bulunur; el hedefi D-223 ile aynıdır.
   Gövdenin dikey sallanması iskeletli karaktere uygulanmaz (elleri klavyeden kaldırırdı). `office3d_anim.js` değişmez.
4. `office3d.js` `tick`: iskeletli karakterde bütün gövdeyi eğmek yerine `rig.sync()` çağrılır.
5. `liveTarget`: yalnız iskeleti kurulmuş rolde `IN_PROGRESS` hedefi sandalyenin kendisi ve `pose: "sit"`.
   Oturma sırası (O-2): `applyPose` yürürken `sitFr = 0` kullanır, `step` varışta `posing = 0` yapar; karakter ayakta
   yürür, varınca oturur. İncelemenin "oturmuş pozda yürür" senaryosu R6 ile ölçülür.
   Kurulum `bindActor` içinde, `makeMover(liveTarget(...))` çağrısından ÖNCE ve eşzamanlı biter; geç yüklemede hedef doğru olur (O-3).
6. Uygun olmayan modelde (köşe yok, sonlu olmayan değer, boy 1,2-2,3 m dışında, 200.000 köşeden fazla)
   iskelet kurulmaz, bugünkü rijit davranış sürer. Hata sahneyi düşürmez.
7. Tıklama, durum halkası, balon ve malzeme korunur; yeni mesh `userData.role` taşır. Eski mesh'ler gruptan
   çıkar, `rig.targets` yalnız yeni mesh'lerden oluşur (O-4). Durum rengi bugünkü gibi yalnız halkadadır (D-1).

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
R6 Kalkma bitmeden yer değişmez; yürürken kalça ayakta yüksekliğinde, oturma yalnız varıştan sonra.
R7 Uygun olmayan modelde rijit davranış ve eski hedef sürer; tıklama hedefleri sahnedeki mesh'lerdir.
R8 Diğer dört rolün hedefi ve pozu öncekiyle aynı.
R9 Mevcut sahne, A*, D-213 ve D-223 testleri geçer.
R1-R9 yalnız ubuntu işinde koşar (D-2).

## OPERATOR KABUL ADIMI (PR öncesi, kullanıcı PC'sindeki modellerle)
Gerçek modelle video: ayak, sandalye, klavye hizası ve eklem bozulması. Ölçülene kadar `UNVERIFIED`.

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

## UYGULAMA NOTLARI (ön incelemeden sonra)
- Limit artışı: `office3d_layout.js` 260 -> 310 satır; O-1..O-4 düzeltmeleri, kol çözümü ve gerçek model hizası 260'a pay bırakmadı.
- D-223'te bulunan hata: oturmuş rol yürüyüp varınca bir an yeniden oturup kalkıyor (`posePrev` eski kalıyor).
  Yalnız iskeletli rolde `sync()` içinde düzeltildi; `office3d_anim.js` donmuş, diğer rollerde bu hata sürer.
- Gerçek modelle ölçüm sonrası: GLB sandalye prosedürel sandalyeden geride, bu yüzden oturma yeri 0,2 m geri alınır.
  GLB masada klavye yok; iskeletli rolün masasına kutu geometrili klavye eklenir. Kollar açık duruştan aşağı indirilir,
  yazarken avuç aşağı döner ve dirsek masa üstünde kalır.
- Uygulama incelemesi r1 (yüksek 0, orta 2, düşük 4): O-1 el omza çok yakınsa ya da ağırlık sonlu değilse, O-2 bağlama hatasında,
  D-4 konumsuz mesh'te sahne değişmeden rijit davranışa dönülür; üçü de R7'ye eklendi.
- Kabul notu (D-1): iskeletli rolde avatar rengi değişmez, durum yalnız halkadan okunur. Diğer rollerde de bugün böyledir.

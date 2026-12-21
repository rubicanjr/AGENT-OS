# D-226 · Pilot collect() tamamlanma tespiti — waiting_for_user

## KARAR ID
D-226 · FULL_SECURE (kontrol düzlemi: sağlayıcı durum makinesi) · 21 Aralık 2026

## ROL
Devin ARCHITECT ve BUILDER. GitHub Actions VERIFIER. Rubi operatör ve COMMITTER.

## HEDEF
İkinci canlı pilot (D205-7CE806A6-CD6) ölçümü: builder işi ~1 dakikada bitirdi, structured
output harness evidence.verify'dan verified/14-dosya aldı — ama harness ON_HOLD builder_stopped
yazdı çünkü collect() yalnız `running/finished` bekliyor; üretimde biten oturum
`running/waiting_for_user` gösteriyor (ölçüldü: iki ayrı builder oturumunda da aynı).
Düzeltme: `waiting_for_user` tur sonu demektir — çıktı geçerliyse verified akışı,
geçersiz/yoksa builder_stopped.

## KANIT
Üretim ölçümü (21 Aralık): oturum 0dc4b052c53b4e9796be4fca021c120a status running,
detail waiting_for_user, structured output blobs_match=True, verify=verified, 14 dosya.
Oturum hiçbir noktada running/finished göstermedi; ilk pilot çıktısı da aynı desende
(suspended/inactivity'ye geçti). waiting_for_user yapışkan bir durum (kullanıcı girdisi
bekler), 5 sn'lik poll pencereyi kaçırmaz — suspended/exit kapsam dışı.

## DONDURULMUS
İzin dışındaki tüm yollar. Son üç yol (INDEPENDENT_REVIEW, review.json, DECISION_LOG) yalnız operatör.

## TRAP LISTESI
T1–T6 kapsam, QA 5/3/0, mutlak yollar, iç kanıt, limit payı, CI rol ayrımı.
T7–T11 izole günlük, yetki genişletme yok, tam regresyon, iç kanıt, ayrı betikler.
T12–T16 yeni varlık/lisans/paket/CDN yok; kalıcı oturum yok; sır çıktısı yok.
transition() kısıtları değişmez: VERIFIER/DELIVERY ve SYSTEM rol desenleri aynen korunur.

## TEHDITLER (FULL_SECURE)
1. Erken verified: builder turu bitirmeden waiting_for_user'a düşerse — çıktı yok/eksik ->
   builder_stopped (verified DEĞİL); verified yalnız blobs_match+verify geçerse.
2. Soru soran builder: pilot kulvarı tam otomatik, operatör yanıtlamaz — ON_HOLD dürüst kayıt.
3. Journal geçiş kısıtı: aynı rol/verdict desenleri; yeni durum eklenmiyor.

## TESTLER
Yeni: waiting_for_user + geçerli çıktı -> WAITING_DECISION/verified;
waiting_for_user + çıktısız -> ON_HOLD/builder_stopped. Mevcut self-test tamamı PASS.

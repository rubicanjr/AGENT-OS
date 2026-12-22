# D-230 — bulut toplayici T1 gece bulgulari: shallow-checkout + suspend-pencere

## Baglam
T1 bilgisayar-kapali kabul testi ilk gece kosusunda iki uretim bulgusu cikti (ikisi de olcumlu):

1. **Shallow-checkout cakilmasi:** pilot_collect.yml `actions/checkout` varsayilan `fetch-depth: 1` ile
   kosar; scan() icinde `evidence.reference()` kart `source_sha`'sinin git objelerini `cat-file` ile okur.
   Tek-commit checkout'ta obje yok -> exit 128 -> toplayici adimi <1 saniyede FAILURE.
   Reproduce: `/tmp/simshallow` depth-1 clone, `CalledProcessError 128` (aynı traceback).
2. **Suspend-pencere:** builder oturumu turu bitirince dakikalar icinde `suspended/inactivity`'ye duser
   (olcum: 18:48 acilis, ~18:54 bitis+suspend). 10 dk cron cadence'i `running/waiting_for_user`
   penceresini neredeyse hic yakalayamaz; mevcut evaluate() bu durumu yanlislikla `builder_stopped`
   sayardi — basarili bir is yanlis kararla ON_HOLD yazilirdi.

## Tasarim
1. Workflow: `fetch-depth: 0` (repo kucuk; maliyet ihmal edilebilir). Kod degisikligi alternatifi
   (istege bagli sha fetch) reddedildi: daha fazla kod, daha fazla risk.
2. evaluate(): `status == "suspended"` VE `detail == "inactivity"` VE structured_output
   `blobs_match`'i geciyorsa verify akisi calisir. Gerekce (review O-2 duzeltmesi): blobs_match
   yalniz delivery'yi source_sha'ya baglar (blob id'leri herkesce turetilebilir, kimlik kaniti degil);
   asil dogrulama verify()'in kaynaktan turettigi satirlardir — uydurma files satiri verified olamaz.
   detail sinirlamasi fail-closed: kota/hata/kullanici suspend'i verify akisina girmez.
   Cikti yoksa/bozuksa eski fail-closed `builder_stopped` davranisi aynen kalir.

## Kabul testleri
- depth-1 clone'da eski kod coker (reproduce edildi), full-depth'te scan OK (olculdu).
- 3 yeni test: suspended+gecerli -> WAITING_DECISION/verified; suspended+ciktisiz -> ON_HOLD;
  suspended+uydurma -> verified OLAMAZ. 33/33 OK.
- Workflow degisikligi yalniz CI'da dogrulanir (merge sonrasi ilk collect run).

## Riskler / TRAP
- fetch-depth:0 buyuk repoda maliyetli olurdu — bu repo icin degil.
- evaluate genislemesi sahte pozitif riski: blobs_match zorunlu oldugundan yok; test ile sabitlendi.
- Korunan yollar: pilot_collect.yml + office_pilot.py -> bagimsiz review zorunlu.

## Limitler
allowlist json'da. Iterasyon tavani 3.

## FULL_SECURE
Bagimsiz on-inceleme: iki bulgu da yuzeyi daraltan nitelikte; evaluate genislemesinin tek yeni
yuzeyi "suspended + gecerli cikti"nin verify edilmesi — ancak cikti zaten ayni dogrulamadan
geciyor, ek guvenlik genislemesi yok. (On-inceleme notu: bu analiz architect tarafindan;
delta review'da bagimsiz dogrulanir.)

## Gap beyanlari
- [CAPABILITY_GAP: review_provenance] review kaydinin yazim yuzeyi builder'da; mekanik kontrol
  yalniz reviewer!=builder metni. Kayit operator commit'iyle kapanir (D-220 yetkisi).
- [CAPABILITY_GAP: gha_collect_canli_dogrulama_merge_sonrasi]

## ACU
~0 (builder zaten tamamladi; bu karar yalniz toplayici duzeltmesi).

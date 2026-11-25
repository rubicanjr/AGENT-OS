# HARNESS DENETIMI — D-178

Metin ARCHITECT ciktisidir (D-178 brief §5); yeniden yazilmadi, yapilandirildi.

Yeni bir builder harness'i devreye almadan once, sirayla:

1. **Talimat teslimi** — AGENTS.md ajana ulasiyor mu? Ajana dosyadan tek bir satiri sor, cevabi kontrol et.
2. **Yapilandirma taramasi** — config dosyalarinda duz metin anahtar var mi (`grep -i 'key\|token\|secret'`). Sonucu bayt sayisiyla raporla.
3. **Izin katmani** — hangi araclar etkin? Yazma yetkisi hangi kapsamda?
4. **Kacis yollari** — ajanin kendi yapilandirmasini degistirebildigi araclar (plugin yoneticisi, alt ajan, workflow) kapatildi mi? **Promptla yasaklamak mekanik koruma degildir**; beyan et.
5. **Model kimligi** — hangi model, hangi efor seviyesi? Saglayici modeli oturum icinde degistirebiliyor mu?
   *Dogdugu olay:* D-174'te harness modeli **sormadan uc kez** takas etti; biri `:free` proxy idi. Atif yalniz dosya mtime'i ile takas saati karsilastirilarak kurtarildi.
6. **Gizli degerlendirme seti** — ajanin baglamina girmedigini dogrula. `hidden_manifest.json` ACILMAZ.
7. **Alt ajan mirasi** — alt ajanlar ayni izin preset'ini devraliyor mu? Olculmediyse `[CAPABILITY_GAP]` beyan et.

Her maddenin sonucu komut + cikis koduyla yazilir (R1).

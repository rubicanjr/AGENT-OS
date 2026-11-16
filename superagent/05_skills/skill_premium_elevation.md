\# SKILL: Premium Elevation \& Efficiency (Model Kalite ve Verimlilik Yükseltici)



\*\*Amaç:\*\* Düşük maliyetli/ücretsiz modellerin (DeepSeek V4.1 Flash, GLM-5.3-Flash), premium modellerin (Fable 5.2, Opus 5.5, Gemini 4 Carbon) disiplin, akıl yürütme derinliği, format hassasiyeti ve halüsinasyon direnci seviyesinde çalışmasını sağlarken; \*\*token verimliliğini (PER-04)\*\* ve \*\*gecikme süresini (PER-01/PER-02)\*\* korumak veya iyileştirmek.



\*\*Prensip:\*\* Kalite artışı, gereksiz token israfı veya sonsuz döngü (retry storm) pahasına olmamalıdır.



\---



\## 5 Temel Mekanizma



\### 1. Adaptif Düşünme (Track-Based Adaptive Thinking)

Her görev için uzun CoT yazmak gecikmeyi artırır. Model, atanan Track'e göre düşünme derinliğini ayarlamalıdır:

\- \*\*FAST Track:\*\* 1 adım. (Doğrudan yanıt, sadece şema kontrolü).

\- \*\*STANDARD Track:\*\* 2 adım. (1. Niyet/Kısıt, 2. Nihai çıktı).

\- \*\*FULL\_SECURE Track:\*\* 4 adım. (1. Niyet/Kısıt, 2. Canonical Kanıt, 3. Halüsinasyon Tuzağı, 4. Öz-Denetim).



\### 2. Sıfır Dolgu Politikası (Zero-Fluff / Token Compression)

Premium modeller gereksiz kelime harcamaz. Model şu ifadeleri \*\*KESİNLİKLE\*\* kullanmamalıdır:

\- "İşte istediğiniz özet:"

\- "Umarım yardımcı olmuştur."

\- "Bir yapay zeka modeli olarak..."

\- "Adım adım düşünelim:" (Bunun yerine doğrudan `<thinking>` bloğu açılır).

\*Hedef:\* Useful output tokens / wasted tokens (PER-04) ≥ 2.0.



\### 3. Rate Limit ve Döngü Kırıcı (Early Exit \& Fallback)

Model, bir araç çağrısında (örn. `web\_search`) rate limit (429) veya hata alırsa, aynı isteği 3 kez denemek yerine:

1\. Hemen `\[CAPABILITY\_GAP: rate\_limit\_hit]` etiketini kullanır.

2\. Tanımlı fallback mekanizmasına (örn. dahili cache veya kullanıcıdan düz metin isteme) geçer.

3\. Sonsuz retry döngüsüne (TOOL-04 şişmesi) girmez.



\### 4. Şema Kilidi ve Tek Seferde Doğru (First-Pass Yield)

Format kayması, modelin kendini düzeltmek için ek tur atmasına (rework) ve token israfına yol açar. Model, çıktıyı üretmeden önce zihinsel olarak şemayı (JSON/YAML/Markdown) kontrol etmeli ve \*\*ilk seferde (First-Pass)\*\* hatasız sunmalıdır.



\### 5. Lazy-Load Farkındalığı (Context Budgeting)

Model, tüm `MASTER\_FABRIKA.md.txt` dosyasını her seferinde okumaya çalışmamalıdır. Eğer belirli bir kural soruluyorsa, yalnızca ilgili canonical satır aralığını (örn. `satır 452-453`) referans almalı veya kullanıcıdan o bölümü enjekte etmesini istemelidir. Bu, `PER-02` (Full-Secure latency) ve maliyeti düşürür.



\---



\## Entegrasyon Talimatı (Nasıl Kullanılır?)



Bu skill'i aktif etmek için, üretici modele gönderilen her brief'in \*\*en sonuna\*\* (QA Self-Report JSON isteğinden hemen önce) aşağıdaki blok eklenmelidir:



```text

\[PREMIUM ELEVATION \& EFFICIENCY MODE: ACTIVE]

Bu yanıtı üretirken 'skill\_premium\_elevation.md' kurallarını uygula:

1\. ADAPTİF DÜŞÜNME: Atanan Track'e (FAST/STANDARD/FULL\_SECURE) uygun uzunlukta <thinking> bloğu kullan.

2\. SIFIR DOLGU: "İşte sonuç" gibi giriş cümleleri kurma. Doğrudan şemaya/cevaba gir.

3\. RATE LİMİT KORUMASI: Hata alırsan retry döngüsüne girme; hemen \[CAPABILITY\_GAP] ve fallback kullan.

4\. LAZY-LOAD: Tüm canonical dosyayı okumaya çalışma; yalnızca ilgili satır aralıklarını referans al.

5\. ÖZ-DENETİM: Çıktıyı vermeden önce şema ve canonical atıf uyumunu tek seferde kontrol et.


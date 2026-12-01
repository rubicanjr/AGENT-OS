# AI Engineer açık vakası 1 — Yayımlanmış paket kaynağıyla uyumlu mu?

Deneme tabanı `3d8b332154f945a06f84d9b72ac9a4330dabc5c3`. CPython 3.10.12, model çağrısı 0. Ölçüm bir paket ve onun yayımlanmış kaynağı içindir.

1. Girdi olarak Premium Elevation v3 ve sağlam karşılaştırma örneği olarak Social Monitoring alınır.
2. Ölçüm için mevcut paketleyicinin `validate` ve `usf` fonksiyonları kullanılır.
3. Kaynak gövdesinin paketleyicideki `strip()` dönüşümünden sonraki metni, paketin `system_prompt` alanıyla karşılaştırılır.
4. Her vaka için bir JSON satırı üretilir. Paketleme denemesinin tek yazma hedefi boş geçici dizindir.
5. İki gözlemden sonra durulur. Korunan skill ve paket için öneri incelemeye gider.

Depo kökünde çalıştırın (Python 3, yalnız standart kütüphane).

```text
python -B -c "import json, subprocess, sys, tempfile; from pathlib import Path; from tools.agent_packager import usf, validate; root=Path('superagent/05_skills')
for name in ('premium_elevation','social_monitoring'):
    src=root/('skill_'+name+'.md')
    pkg=json.loads((root/'agent_packages'/('skill_'+name+'.agent_package.json')).read_bytes())
    with tempfile.TemporaryDirectory() as temp:
        out=Path(temp)/'trial.json'
        rc=subprocess.run([sys.executable,'-B','tools/agent_packager.py','--pack',src,out],capture_output=True).returncode
        print(json.dumps(dict(case=name,packable=validate(src),prompt_equal=usf(src)[2].strip()==pkg['system_prompt'],pack_exit=rc,created=out.exists())))"
```
| Vaka | packable | prompt_equal | Ayrı `--pack` denemesi, boş geçici hedef |
|---|---|---|---|
| premium_elevation | false | false | exit 1, paket üretilmedi |
| social_monitoring | true | true | exit 0, paket üretildi |

Premium v3 frontmatter'ında `allowed-tools` ve `metadata.crossmind_skill_type` eksik. Eski pakette `web_search` ve `web_extractor` yazıyor. Öneri, v3 için gereken yetkileri bağımsız incelemede belirleyip kaynak sözleşmesini düzeltmek, paketi geçici hedefte yeniden üretmek ve farkı incelemektir. Kaynak ve paket `superagent/05_skills/**` korumasındadır.
Bu vakada tanı ölçüldü. Filo worker'ı, model eğitimi ve saklı-set başarımı ölçülmedi.

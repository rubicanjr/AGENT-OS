# FAZ RUNBOOK — D-178

Metin ARCHITECT ciktisidir (D-178 brief §3); yeniden yazilmadi, yapilandirildi.

## Faz A (ARCHITECT)

1. Guncel taban (R5 blogu, aynen):

```
git fetch origin
git checkout master && git pull --ff-only
git checkout -b d-NNN-<ad>
git merge-base --is-ancestor origin/master HEAD && echo TABAN_OK
```

2. Kapsam yaz: uretilecek dosyalar, limitler, kapsam disi.
3. Donmus dosyalar icin R7 taramasi yap ve **sonucu brief'e yaz**.
4. TRAP listesi yaz.
5. Durma kosullari yaz (asagida).
6. Allowlist uret.

## Faz B (BUILDER)

1. `git branch --show-current` ile dali dogrula.
2. Brief'i oku. Kapsam disi hicbir dosyaya dokunma.
3. Brief yanlis ya da eksikse **DUR ve sor**. Tahmin etme, genisletme.
4. Her iddiayi komut + cikis koduyla raporla.
5. Model kimligini rapora yaz. Oturum icinde model degisirse **DUR**.
6. Push et, PR ac. **DECISION_LOG'a dokunma** — o Faz C.

## Faz C (COMMITTER = insan)

1. CI yesil mi.
2. Bagimsiz review kaydi var mi, `reviewed_sha` HEAD'e esit mi.
3. DECISION_LOG satirini yaz.
4. Merge. **Merge yalniz insanda** (D-139 C-1).

## Durma kosullari (BUILDER icin, tamami)

- Brief ile depo celisiyor
- Kapsam disi bir dosyaya dokunmak gerekiyor
- Limit asilacak
- Model kimligi degisti
- Donmus dosya degismeden test gecmiyor
- Korunan yola dokunmak gerekiyor

Durmak basarisizlik degildir. **Bu projede builder'in durdugu her sefer brief yanlisti.**

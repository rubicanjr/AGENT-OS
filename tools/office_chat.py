#!/usr/bin/env python3
# office_chat.py - D-126 OFIS_CHAT: deterministik sohbet -> niyet ayristirici. Yalniz stdlib.
# Network/egress/subprocess YOK. Cikti ASLA keyfi argv uretmez; yalniz mevcut 8 niyet govdesine indirgenir.
# Belirsiz girdi tahmin EDILMEZ: clarify doner. LLM/as-judge YOK (AGENTS.md madde 4).
import re
DID_RE = re.compile(r"\bd-?(\d{3})\b", re.I)
SAFE_RE = re.compile(r"^[A-Za-z0-9 .,:_\-/()\[\]]{1,200}$")   # office_control.py ile ayni desen (kopya beyanli)
MAXLEN = 400
TIER = {"status": "READ", "health": "READ", "verify": "WRITE", "dispatch": "WRITE",
        "gate": "WRITE", "commit": "WRITE", "audit": "WRITE", "emit": "WRITE"}
KW = {"status": ("durum", "status", "tablo"),
      "health": ("saglik", "health"),
      "verify": ("verify", "dogrula", "verifier"),
      "dispatch": ("dispatch",),
      "gate": ("gate", "kapi"),
      "commit": ("commit",),
      "audit": ("audit", "denetim")}
FILLER = {"calistir", "kos", "yap", "baslat", "lutfen", "icin", "et", "mesaj", "mesaji", "su", "simdiden", "etmek"}
NEED_DID = ("verify", "dispatch", "gate", "commit", "audit")
EXAMPLES = ("ornekler: 'durum' | 'saglik' | 'D-126 verify' | 'D-126 dispatch' | 'D-126 gate' | "
            "'D-126 audit' | 'D-126 commit mesaj <metin>'")

def _norm(t):
    low = " ".join(str(t or "").split()).lower().replace("\u0307", "")   # İ.lower() -> i+U+0307
    for a, b in (("ç", "c"), ("ğ", "g"), ("ı", "i"), ("ö", "o"), ("ş", "s"), ("ü", "u")):
        low = low.replace(a, b)
    return low

def _hits(low):
    out = []
    for kind, words in KW.items():
        for w in words:
            if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", low):
                out.append(kind); break
    return out

def _dids(low):
    seen = []
    for m in DID_RE.finditer(low):
        d = "D-" + m.group(1)
        if d not in seen: seen.append(d)
    return seen

def _commit_msg(orig, low):
    m = re.search(r"(?<!\w)commit(?!\w)", low)
    if not m: return None, "commit anlasilmadi"
    rest = orig[m.end():].strip(" :")
    words = rest.split()
    while words and words[0].lower() in FILLER:
        words.pop(0)
    msg = " ".join(words).strip()
    if not msg: return None, "commit mesaji ne? ornek: 'D-126 commit mesaj ofis chat'"
    if not SAFE_RE.match(msg): return None, "mesaj gecersiz karakter iceriyor (; | & $ ` > < ve tirnak yasak, <=200)"
    return msg, None

def parse(text, default_did=None):
    """parse(text) -> dict. ok=True ise kind/tier/summary/body/decision_id dolu.
    ok=False ise clarify metni; HICBIR ZAMAN tahmin yurutmez. emit kasti olarak uretilmez."""
    t = " ".join(str(text or "").split()).strip()
    if not t: return {"ok": False, "clarify": "bos mesaj. " + EXAMPLES}
    if len(t) > MAXLEN: return {"ok": False, "clarify": "mesaj cok uzun (en cok %d karakter)" % MAXLEN}
    low = _norm(t)
    # D-200: zamanlama ifadesi sessizce DUSURULMEZ — ya desteklenir ya acikca reddedilir.
    # Zamanlama motoru D-131'in konusu; burada fail-closed clarify uretilir (aksi halde
    # kullanici "sonra" yazdigini sanirken is HEMEN kosar — sessiz davranis guvenlik hatasi).
    zm = re.search(r"(\b\d+\s*(dakika|dk|saat|gun|sn|saniye|hafta)\b|\bsonra\b|\byarin\b|\bsaat\s*\d|\bertele\w*\b)", low)
    if zm:
        return {"ok": False, "clarify": "zamanlama ifadesi algilandi ('%s'); zamanlama henuz desteklenmiyor (ayri karar). zamansiz yazarsan komut HEMEN kosulur." % zm.group(0)}
    hits = _hits(low)
    if not hits: return {"ok": False, "clarify": "anlasilmadi; niyet bulunamadi. " + EXAMPLES}
    if len(set(hits)) > 1:
        return {"ok": False, "clarify": "birden cok niyet eslesti (%s); tek seferde tek niyet yaz. %s" % (", ".join(sorted(set(hits))), EXAMPLES)}
    kind = hits[0]
    dids = _dids(low)
    if len(dids) > 1: return {"ok": False, "clarify": "birden cok karar kimligi var (%s); hangisi?" % ", ".join(dids)}
    did = dids[0] if dids else (default_did if default_did and re.match(r"^D-[0-9]{3}$", str(default_did)) else None)
    if kind in NEED_DID and not did:
        return {"ok": False, "clarify": "%s icin karar kimligi gerekli; ornek: 'D-126 %s'" % (kind, kind)}
    body, summary = {"kind": kind}, "%s %s" % (kind, did or "")
    if kind == "commit":
        msg, err = _commit_msg(t, low)
        if err: return {"ok": False, "clarify": err}
        body["message"] = msg
        summary = "commit %s mesaj='%s'" % (did, msg)
    else:
        summary = {"status": "durum tablosu", "health": "bridge saglik kontrolu"}.get(kind, "%s %s icin kosulacak" % (kind, did))
    body["decision_id"] = did
    return {"ok": True, "kind": kind, "tier": TIER[kind], "summary": summary.strip(), "body": body, "decision_id": did}

def self_test():
    ok = []
    chk = lambda n, c: ok.append((n, bool(c)))
    p = parse("durum")
    chk("CH1 'durum' -> status/READ", p["ok"] and p["kind"] == "status" and p["tier"] == "READ")
    p = parse("saglik")
    chk("CH2 'saglik' -> health/READ", p["ok"] and p["kind"] == "health" and p["tier"] == "READ")
    p = parse("D-126 verify calistir")
    chk("CH3 'D-126 verify calistir' -> verify WRITE did", p["ok"] and p["kind"] == "verify" and p["tier"] == "WRITE" and p["decision_id"] == "D-126")
    p = parse("verify calistir")
    chk("CH4 did'siz verify -> clarify", not p["ok"] and "karar kimligi" in p["clarify"])
    p = parse("D-126 commit et mesaj ofis chat")
    chk("CH5 commit mesaj cikarimi", p["ok"] and p["kind"] == "commit" and p["body"].get("message") == "ofis chat")
    p = parse("commit")
    chk("CH6 tek basina commit -> clarify", not p["ok"])
    p = parse("merhaba nasilsin")
    chk("CH7 bilinmeyen -> clarify + ornekler", not p["ok"] and "ornekler" in p["clarify"])
    p = parse("D-126 verify ve dispatch")
    chk("CH8 coklu niyet -> clarify (tahmin yok)", not p["ok"] and "birden cok" in p["clarify"])
    p = parse("D-126 commit mesaj x; rm -rf /")
    chk("CH9 enjeksiyonlu mesaj -> clarify, niyet uretilmez", not p["ok"])
    chk("CH10 bos metin -> clarify", not parse("")["ok"] and not parse("   ")["ok"])
    chk("CH11 400+ karakter -> clarify", not parse("durum " + "x" * 500)["ok"])
    for k in ("gate", "dispatch", "audit"):
        p = parse("D-126 " + k)
        chk("CH12 'D-126 %s' -> %s/WRITE" % (k, k), p["ok"] and p["kind"] == k and p["tier"] == "WRITE")
    chk("CH13 buyuk harf + Turkce normalizasyon", parse("DURUM")["ok"] and parse("Sağlık".replace("ğ", "g"))["ok"] and parse("D-126 VERIFY")["ok"])
    chk("CH14 kucuk 'd-126' yakalanir, 'D-12' yakalanmaz",
        parse("d-126 verify")["ok"] and not parse("D-12 verify")["ok"])
    chk("CH15 emit chat'te uretilmez", parse("D-126 emit yaz")["kind"] != "emit" if parse("D-126 emit yaz")["ok"] else True)
    chk("CH16 TIER 8 kind kapsar, READ={status,health}",
        set(TIER) == {"status", "health", "verify", "dispatch", "gate", "commit", "audit", "emit"}
        and {k for k, v in TIER.items() if v == "READ"} == {"status", "health"})
    p = parse("verify", "D-126")
    chk("CH17 default_did zarf fall-back", p["ok"] and p["decision_id"] == "D-126")
    p = parse("D-126 verify D-127")
    chk("CH18 iki farkli karar kimligi -> clarify", not p["ok"])
    p = parse("D-126 commit mesaj A B-C_d/e.f,g:h(i)[j]")
    chk("CH19 SAFE_RE izinli mesaj gecer", p["ok"] and p["body"]["message"] == "A B-C_d/e.f,g:h(i)[j]")
    p = parse("saglik kontrol et")
    chk("CH20 filler fiil niyeti bozmaz", p["ok"] and p["kind"] == "health")
    p = parse("D-126 DENETİM")
    chk("CH21 buyuk harf Turkce (İ) niyet eslesir", p["ok"] and p["kind"] == "audit")
    p = parse("D-126 commit mesaj bir duzeltme")
    chk("CH22 'bir' mesaj icerigi korunur", p["ok"] and p["body"]["message"] == "bir duzeltme")
    for tx, bekle in (("D-126 dispatch 10 dakika sonra", False), ("D-126 verify yarin", False),
                      ("D-126 dispatch saat 15:00", False), ("D-126 dispatch 2 saat sonra", False),
                      ("D-126 dispatch", True), ("D-126 verify simdi", True)):
        pz = parse(tx)
        chk("CH23 zamanlama fail-closed '%s'" % tx, pz["ok"] == bekle and (bekle or "zamanlama" in pz.get("clarify", "")))
    pz = parse("D-126 dispatch 10 dakika sonra")
    chk("CH24 ret mesaji hemen-calisma uyarisi icerir", (not pz["ok"]) and "HEMEN" in pz["clarify"])
    for name, passed in ok: print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1

def main(argv):
    if "--self-test" in argv: return self_test()
    if len(argv) >= 3 and argv[1] == "--parse":
        import json
        print(json.dumps(parse(" ".join(argv[2:])), ensure_ascii=False)); return 0
    print("kullanim: python tools/office_chat.py --self-test | --parse <metin>")
    return 2

if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv))
# [CAPABILITY_GAP: nlu_yok] deterministik gramer; LLM adaptoru D-119 sonrasi ayri karar

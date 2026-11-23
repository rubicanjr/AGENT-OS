#!/usr/bin/env python3
# office_binding_check.py - D-151 UI baglama denetimi (stdlib-only, STATIK; tarayici / ag / sunucu YOK).
# Kural: office3d UI'sindaki her kontrol (button / input / select / textarea) bir HANDLER'a ve o handler uzerinden
# sunucunun GERCEKTEN sundugu bir yola (kontrol duzlemi /intents, /intent ya da bridge olay yollari) bagli olmali.
#   dugme : en az bir dinleyici; dinleyicinin cagri kapanisi sunulan bir yola fetch eder
#   girdi : dugme kurali YA DA degeri (.value/.checked/.files), yola ulasan bir handler'in kapanisindaki kodda okunur
#   yol   : sunucu o yolu ISTEGIN HTTP yontemiyle (GET / POST) sunmali; yontem cozulemiyorsa FAIL
#   modul : kontrolun bulundugu .js, index.html'den (script src / import zinciri) yuklenmeli
# Fail-closed: cozulemeyen ya da fonksiyon OLMAYAN handler (`f()` cagri sonucu), dinamik yol / yontem / etiket, isimsiz kontrol, HTML icinde inline handler, ayristirma hatasi = FAIL.
# Kullanim: python3 scripts/office_binding_check.py [--json] | --self-test      exit: 0 PASS, 1 FAIL, 2 kullanim hatasi
# [CAPABILITY_GAP: statik_ad_tabanli] calisma ani davranisi OLCULMEZ; ad cozumleme dosya ici + `import * as` / `import {}` ile sinirli.
# [CAPABILITY_GAP: taban_url_denetlenmez] yolun hangi porta (8765 / 8767) gittigi denetlenmez; yalniz yol adi.
import ast, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI_DIR, HTML = "office3d", "index.html"
CONTROL_TAGS = ("button", "input", "select", "textarea")
ID = r"[A-Za-z_$][\w$]*"
KEYWORDS = frozenset("if for while switch catch function return typeof await new throw else do in of delete void yield "
                     "async super import export class const let var case try finally".split())
ROUTE_RE = re.compile(r"/[A-Za-z0-9_/-]*")
DYN = "<dinamik>"

class ParseError(Exception): pass

def mask(src):
    """(code, nc): ayni uzunlukta iki metin. code = yorumlar + string/sablon/regex ICERIGI boslukla ortulu; nc = yalniz yorumlar ortulu."""
    code, nc, i, n, last = list(src), list(src), 0, len(src), ""
    def blank(buf, a, b):
        for k in range(a, b):
            if buf[k] != "\n": buf[k] = " "
    while i < n:
        c, d = src[i], src[i + 1] if i + 1 < n else ""
        if c == "/" and d == "/":
            j = src.find("\n", i); j = n if j < 0 else j
            blank(code, i, j); blank(nc, i, j); i = j; continue
        if c == "/" and d == "*":
            j = src.find("*/", i + 2)
            if j < 0: raise ParseError("kapanmayan yorum @%d" % i)
            blank(code, i, j + 2); blank(nc, i, j + 2); i = j + 2; continue
        if c in "\"'`":
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == "\\": j += 1
                elif src[j] == "\n" and c != "`": raise ParseError("kapanmayan string @%d" % i)
                j += 1
            if j >= n: raise ParseError("kapanmayan string @%d" % i)
            blank(code, i + 1, j); i = j + 1; last = '"'; continue
        if c == "/" and (last == "" or last in "(,=:[!&|?{};+-*%<>~^" or last == "kw"):
            j, cls = i + 1, False
            while j < n and (src[j] != "/" or cls):
                if src[j] == "\\": j += 1
                elif src[j] == "[": cls = True
                elif src[j] == "]": cls = False
                elif src[j] == "\n": raise ParseError("kapanmayan regex @%d" % i)
                j += 1
            if j >= n: raise ParseError("kapanmayan regex @%d" % i)
            blank(code, i + 1, j); blank(nc, i + 1, j); i = j + 1; last = '"'; continue
        if not c.isspace():
            m = re.compile(ID).match(src, i) if (c.isalpha() or c in "_$") else None
            if m: last = "kw" if m.group(0) in ("return", "typeof", "case", "in", "of", "delete", "void", "throw") else "a"; i = m.end(); continue
            last = c
        i += 1
    return "".join(code), "".join(nc)

DATA_SCRIPT = ("importmap", "application/json")        # calistirilmayan veri bloklari
RUN_SCRIPT = ("", "module", "text/javascript", "application/javascript")   # tarayicinin CALISTIRDIGI script turleri (src yukleme kaniti yalniz bunlar)

def close(code, i):
    """code[i] acan parantez; eslesen kapananin indeksi."""
    pairs, stack = {"(": ")", "[": "]", "{": "}"}, []
    for j in range(i, len(code)):
        ch = code[j]
        if ch in pairs: stack.append(pairs[ch])
        elif ch in ")]}":
            if not stack or stack.pop() != ch: raise ParseError("dengesiz parantez @%d" % j)
            if not stack: return j
    raise ParseError("kapanmayan parantez @%d" % i)

def expr_end(code, i):
    """i'den baslayan ifadenin sonu: derinlik 0'da ',' / ';' ya da kapanan parantez."""
    j, n = i, len(code)
    while j < n:
        ch = code[j]
        if ch in "([{": j = close(code, j)
        elif ch in ",;)]}": return j
        j += 1
    return n

def args(code, lp):
    """lp = '(' indeksi -> [(bas, son)] arguman araliklari."""
    rp, out, a = close(code, lp), [], lp + 1
    while a < rp:
        b = expr_end(code, a); out.append((a, b)); a = b + 1
    return out

class Unit:
    def __init__(self, f, name, params, a, b, kind="fn"): self.f, self.name, self.params, self.a, self.b, self.kind = f, name, params, a, b, kind
    @property
    def key(self): return (self.f, self.name)

BASE = r"%s(?:\.%s)*" % (ID, ID)                    # yol oncesi taban: CTL, cfg.base
FN_RE = re.compile(r"\bfunction\s+(%s)\s*\(" % ID)
ARROW_RE = re.compile(r"(?:\b(?:const|let|var)\s+|,\s*)(%s)\s*=\s*(?:async\s+)?(?:\(([^()]*)\)|(%s))\s*=>\s*" % (ID, ID))
CALL_RE = re.compile(r"(?<![\w$.])(%s)(?:\.(%s))?\s*\(" % (ID, ID))
LISTEN_RE = re.compile(r"(?<![\w$.])((?:%s\.)*)addEventListener\s*\(" % ID)
ONPROP_RE = re.compile(r"(?<![\w$.])((?:%s\.)+)on[a-z]+\s*=(?!=)" % ID)

class JS:
    def __init__(self, name, src):
        self.name, self.src = name, src
        self.code, self.nc = mask(src)
        self.fns, self.handlers, self.ns, self.named, self.imports = [], [], {}, {}, set()
        c = self.code
        for m in re.finditer(r"(?<![\w$.])(?:import|export)\s*(?:[\w$*{},\s]+?\s*from\s*)?([\"'])|(?<![\w$.])import\s*\(\s*([\"'])", c):
            self.imports.add(os.path.basename(self.nc[m.end():c.index(m.group(1) or m.group(2), m.end())]))
        for m in FN_RE.finditer(c):
            lp = m.end() - 1; rp = close(c, lp); lb = c.find("{", rp)
            if lb < 0 or c[rp + 1:lb].strip(): raise ParseError("%s: function govdesi bulunamadi @%d" % (name, m.start()))
            self.fns.append(Unit(name, m.group(1), re.findall(ID, re.sub(r"=[^,]*", "", c[lp + 1:rp])), lb, close(c, lb)))
        for m in ARROW_RE.finditer(c):
            a = m.end(); b = close(c, a) if c[a:a + 1] == "{" else expr_end(c, a)
            self.fns.append(Unit(name, m.group(1), re.findall(ID, re.sub(r"=[^,]*", "", m.group(2) or m.group(3) or "")), a, b))
        for m in re.finditer(r"\bimport\s*\*\s*as\s+(%s)\s+from\s*([\"'])" % ID, c):
            self.ns[m.group(1)] = os.path.basename(self.nc[m.end():c.index(m.group(2), m.end())])
        for m in re.finditer(r"\bimport\s*\{([^}]*)\}\s*from\s*([\"'])", c):
            tgt = os.path.basename(self.nc[m.end():c.index(m.group(2), m.end())])
            for part in m.group(1).split(","):
                w = part.split()
                if w: self.named[w[-1]] = (tgt, w[0])
        for m in LISTEN_RE.finditer(c):
            ar = args(c, m.end() - 1)
            ev = self.nc[ar[0][0]:ar[0][1]].strip().strip("\"'") if ar else ""
            if len(ar) < 2: raise ParseError("%s: addEventListener handler'siz @%d" % (name, m.start()))
            self.handlers.append((m.group(1).rstrip("."), ev, Unit(name, "<handler:%s@%d:%d>" % (ev, self.line(m.start()), m.start()), [], ar[1][0], ar[1][1], "handler"), m.start()))
        for m in ONPROP_RE.finditer(c):
            a = m.end(); b = expr_end(c, a); ev = c[m.start():m.end()].rstrip("= ").rsplit(".", 1)[-1]
            self.handlers.append((m.group(1).rstrip("."), ev, Unit(name, "<handler:%s@%d:%d>" % (ev, self.line(m.start()), m.start()), [], a, b, "handler"), m.start()))
    def line(self, pos): return self.src.count("\n", 0, pos) + 1
    def enclosing(self, pos, units):
        best = None
        for u in units:
            if u.a <= pos < u.b and (best is None or u.b - u.a < best.b - best.a): best = u
        return best

def served(root=ROOT):
    """({yol: {yontem}}, intents): sunucu kaynaklarindan ast ile. office_bridge.ROUTES anahtarlari (ROUTES'u okuyan do_* yontemleri)
    + office_control Handler do_GET / do_POST karsilastirmalari."""
    routes, intents, DO = {}, None, ("do_GET", "do_POST")
    with open(os.path.join(root, "tools", "office_bridge.py"), encoding="utf-8") as f: tb = ast.parse(f.read())
    with open(os.path.join(root, "tools", "office_control.py"), encoding="utf-8") as f: tc = ast.parse(f.read())
    bm = {n.name[3:] for n in ast.walk(tb) if isinstance(n, ast.FunctionDef) and n.name in DO
          and any(isinstance(x, ast.Name) and x.id == "ROUTES" for x in ast.walk(n))}
    for node in tb.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "ROUTES" for t in node.targets):
            for k in ast.literal_eval(node.value):
                if isinstance(k, str): routes.setdefault(k, set()).update(bm)
    for node in ast.walk(tc):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "INTENTS" for t in node.targets):
            intents = tuple(ast.literal_eval(node.value))
        if isinstance(node, ast.FunctionDef) and node.name in DO:
            for cmp_ in (x for x in ast.walk(node) if isinstance(x, ast.Compare)):
                for k in [cmp_.left] + list(cmp_.comparators):
                    if isinstance(k, ast.Constant) and isinstance(k.value, str) and ROUTE_RE.fullmatch(k.value): routes.setdefault(k.value, set()).add(node.name[3:])
    if not routes or not intents: raise ParseError("sunucu yollari / INTENTS okunamadi")
    return routes, intents

def check(files, routes, intents):
    """files: {ad: metin} (bir .html + .js'ler). routes: {yol: {yontem}} (kume verilirse her yontem serbest). Donus: (satirlar, hatalar). hatalar bos = PASS."""
    rows, errs, js = [], [], {}
    methods = routes if isinstance(routes, dict) else {r: ("GET", "POST") for r in routes}
    routes = set(methods)
    def bad(code, where, msg): errs.append("%s %s: %s" % (code, where, msg))
    try:
        for name, src in sorted(files.items()):
            if name.endswith(".js"): js[name] = JS(name, src)
    except ParseError as e:
        return rows, ["parse_error %s" % e]
    table = {u.key: u for j in js.values() for u in j.fns}
    def resolve(j, a, b=None):
        if b is None:
            if (j.name, a) in table: return (j.name, a)
            return j.named[a] if a in j.named and j.named[a] in table else None
        return (j.ns[a], b) if a in j.ns and (j.ns[a], b) in table else None
    def own(j, u):
        """u'nun KENDI kodu: ic ice adli fonksiyonlar ve (fn icin) dinleyici govdeleri haric aralik listesi."""
        holes = [v for v in j.fns if v is not u and u.a <= v.a and v.b <= u.b]
        if u.kind == "fn": holes += [h[2] for h in j.handlers if u.a <= h[2].a and h[2].b <= u.b]
        return lambda pos: not any(v.a <= pos < v.b for v in holes)
    calls, direct, net = {}, {}, {("*", "fetch"): (0, 1, "GET")}   # ag cagrisi -> (yol arg indeksi, init arg indeksi | None, varsayilan yontem)
    units = [(j, u) for j in js.values() for u in j.fns] + [(j, h[2]) for j in js.values() for h in j.handlers]
    def method_of(j, u, rng, dflt):
        """init argumani -> (yontem | "?", yontemi cagri yerine birakan parametrenin indeksi | None). Cozulemeyen = "?" (fail-closed)."""
        raw = j.nc[rng[0]:rng[1]] if rng else ""
        txt = raw.strip()
        if not txt: return dflt, None
        a = rng[0] + len(raw) - len(raw.lstrip()); end = a + len(txt)
        st = {"m": None, "ops": [], "unk": False}
        def obj(lb):                                       # ust duzey anahtarlar: sonraki `method` sabiti onceki yayilimi ezer
            for x, y in args(j.code, lb):
                e = j.nc[x:y].strip()
                if e.startswith("..."): st["ops"].append(e[3:].strip()); continue
                if e.startswith("["): st["unk"] = True; continue
                km = re.match(r"(?:method|([\"'])method\1)\s*(?::(.*))?$", e, re.S)
                if not km: continue
                lm = re.fullmatch(r"([\"'])(\w+)\1", (km.group(2) or "").strip())
                if lm: st["m"], st["ops"] = lm.group(2).upper(), []
                else: st["unk"] = True
        oa = re.match(r"Object\.assign\s*\(", txt)
        if txt[0] == "{" and close(j.code, a) == end - 1: obj(a)
        elif re.fullmatch(BASE, txt): st["ops"].append(txt)
        elif oa and close(j.code, a + oa.end() - 1) == end - 1:
            for x, y in args(j.code, a + oa.end() - 1):
                e = j.nc[x:y].strip(); x0 = x + len(j.nc[x:y]) - len(j.nc[x:y].lstrip())
                if e.startswith("{") and close(j.code, x0) == x0 + len(e) - 1: obj(x0)
                elif re.fullmatch(BASE, e): st["ops"].append(e)
                else: st["unk"] = True
        else: st["unk"] = True
        if st["unk"] or len(set(st["ops"])) > 1 or any(o not in u.params for o in st["ops"]): return "?", None   # birden fazla opak kaynak: hangisinin yontemi gecerli, cozulemez
        return st["m"] or dflt, (u.params.index(st["ops"][-1]) if st["ops"] else None)
    def scan(j, u):
        mine, cs, rs, wrap = own(j, u), set(), set(), None
        for m in CALL_RE.finditer(j.code, u.a, u.b):
            if not mine(m.start()) or m.group(1) in KEYWORDS or re.search(r"\bfunction\s+$", j.code[max(0, m.start() - 12):m.start()]): continue
            isfetch = m.group(1) == "fetch" and not m.group(2)
            k = ("*", "fetch") if isfetch else resolve(j, m.group(1), m.group(2))
            if k is None: continue
            if not isfetch: cs.add(k)
            if k in net:
                pidx, iidx, dflt = net[k]
                ar = args(j.code, m.end() - 1)
                first = j.nc[ar[pidx][0]:ar[pidx][1]].strip() if len(ar) > pidx else ""   # yol, sarmalayicinin yol PARAMETRESININ sirasindan okunur
                mth, via = method_of(j, u, ar[iidx] if iidx is not None and len(ar) > iidx else None, dflt)
                lit = re.fullmatch(r"(?:%s\s*\+\s*)?([\"'])([^\"'`\\]*)\1" % BASE, first)   # yolun ARDINDAN hicbir sey eklenemez
                par = re.fullmatch(r"(?:%s\s*\+\s*)?(%s)" % (BASE, ID), first)
                if lit and ROUTE_RE.fullmatch(lit.group(2)):
                    p = lit.group(2)
                    if via is not None: mth = "?"          # yol sabit ama yontem cagirana birakilmis: cozulemez
                    rs.add(p if p not in methods or mth in methods[p] else "%s %s" % (mth, p))
                elif par and par.group(1) in u.params:
                    if wrap is None: wrap = (u.params.index(par.group(1)), via, mth)
                else: rs.add(DYN)
        return cs, rs, wrap
    for _ in range(len(units) + 2):                       # sarmalayici (path parametresini fetch'e tasiyan) sabit noktasi
        grew = False
        for j, u in units:
            calls[u.key], direct[u.key], w = scan(j, u)
            if w is not None and u.kind == "fn" and u.key not in net: net[u.key] = w; grew = True
        if not grew: break
    def closure(key):
        seen, todo = {key}, [key]
        while todo:
            for k in calls.get(todo.pop(), ()):
                if k not in seen: seen.add(k); todo.append(k)
        return seen
    def reach(j, target_handler):
        """dinleyici -> (kapanis, yollar, sorun)."""
        tgt, ev, hu, pos = target_handler
        body = j.code[hu.a:hu.b].strip()
        ref = re.fullmatch(r"(%s)(?:\.(%s))?" % (ID, ID), body)
        if ref:
            k = resolve(j, ref.group(1), ref.group(2))
            if k is None: return set(), set(), "handler_unresolved '%s'" % body
            cl = closure(k)
        else:                                              # handler bir FONKSIYON olmali; `f()` kayit aninda calisir, tiklamayi islemez
            b2 = re.sub(r"^async\s+", "", body)
            if not (re.match(r"function\b|%s\s*=>" % ID, b2) or (b2.startswith("(") and b2[close(b2, 0) + 1:].lstrip().startswith("=>"))):
                return set(), set(), "handler_not_function '%s'" % " ".join(body.split())[:24].replace(" ", "")
            cl = closure(hu.key)
        rs = set().union(*[direct.get(k, set()) for k in cl]) if cl else set()
        return cl, rs, None

    # ---- kontrolleri bul ----
    controls = []                                          # (dosya, satir, etiket, ad, kapsam_unit|None, alias'lar)
    html = [(n, s) for n, s in files.items() if n.endswith(".html")]
    for j in js.values():
        creators = {u.name for u in j.fns if u.params and re.search(r"document\.createElement\s*\(\s*%s\s*\)" % re.escape(u.params[0]), j.code[u.a:u.b])}
        pat = re.compile(r"(?:(?<![\w$.])(%s)\s*=\s*)?(?<![\w$])(document\.createElement|document\.getElementById|%s)\s*\(" % (ID, "|".join(sorted(map(re.escape, creators)) or ["(?!)"])))
        for m in pat.finditer(j.code):
            if re.search(r"\bfunction\s+$", j.code[max(0, m.start(2) - 12):m.start(2)]): continue
            ar = args(j.code, m.end() - 1)
            raw = j.nc[ar[0][0]:ar[0][1]].strip() if ar else ""
            lit = re.fullmatch(r"[\"']([^\"']*)[\"']", raw)
            scope = j.enclosing(m.start(), j.fns)
            where = "%s:%d" % (j.name, j.line(m.start()))
            if m.group(2) == "document.getElementById":
                if lit and m.group(1): j.byid = getattr(j, "byid", {}); j.byid[lit.group(1)] = (m.group(1), scope, j.line(m.start()))
                continue
            if not lit:
                if not (scope and scope.name in creators and m.group(2) == "document.createElement"): bad("dynamic_tag", where, "etiket sabit degil: %s" % raw[:40])
                continue
            if lit.group(1).lower() not in CONTROL_TAGS: continue
            if not m.group(1): bad("anonymous_control", where, "<%s> bir ada atanmadi; dinleyici baglanamaz" % lit.group(1)); continue
            controls.append((j, j.line(m.start()), lit.group(1).lower(), m.group(1), scope))
        for m in re.finditer(r"<\s*(%s|form)\b" % "|".join(CONTROL_TAGS), j.nc, re.I):
            bad("html_in_js", "%s:%d" % (j.name, j.line(m.start())), "JS string'i icinde <%s>: izlenemez" % m.group(1))
    for name, src in html:
        for m in re.finditer(r"(?is)<script\b([^>]*)>(.*?)</script\s*>", re.sub(r"(?s)<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m.group(0)), src)):
            typ = re.search(r"(?i)\stype\s*=\s*[\"']([^\"']*)[\"']", m.group(1))
            if m.group(2).strip() and (typ.group(1).strip().lower() if typ else "") not in DATA_SCRIPT:
                bad("inline_script", "%s:%d" % (name, src.count("\n", 0, m.start()) + 1), "satir ici <script> govdesi denetlenemez; kodu office3d/*.js'e tasi")
        body = re.sub(r"(?is)<!--.*?-->|<(script|style)\b.*?</\1\s*>", lambda m: re.sub(r"[^\n]", " ", m.group(0)), src)
        for m in re.finditer(r"(?is)<\s*([a-z][a-z0-9]*)\b([^>]*)>", body):
            tag, attrs, where = m.group(1).lower(), m.group(2), "%s:%d" % (name, src.count("\n", 0, m.start()) + 1)
            if re.search(r"(?i)\son[a-z]+\s*=", attrs): bad("inline_handler", where, "<%s> inline on*= ozelligi" % tag)
            if tag == "form": bad("form_unsupported", where, "<form>: yerel submit handler'i atlar")
            if tag not in CONTROL_TAGS: continue
            mid = re.search(r"(?i)\sid\s*=\s*[\"']([^\"']+)[\"']", attrs)
            if not mid: bad("html_no_id", where, "<%s> id'siz" % tag); continue
            hit = [(j, getattr(j, "byid", {}).get(mid.group(1))) for j in js.values() if getattr(j, "byid", {}).get(mid.group(1))]
            if not hit: bad("html_unreferenced", where, "#%s icin getElementById atamasi yok" % mid.group(1)); continue
            j, (var, scope, ln) = hit[0]
            controls.append((j, ln, tag, var, scope))
    if not controls and not errs: bad("no_controls", UI_DIR, "hic kontrol bulunamadi (bos gecis yasak)")
    if html:                                               # kontrolun modulu sayfadan yukleniyor mu (script src + import zinciri)
        loaded, todo = set(), []
        for name, src in html:
            for m in re.finditer(r"(?is)<script\b([^>]*)>", re.sub(r"(?s)<!--.*?-->", "", src)):
                sm = re.search(r"(?i)\ssrc\s*=\s*[\"']([^\"'?#]+)", m.group(1))
                typ = re.search(r"(?i)\stype\s*=\s*[\"']([^\"']*)[\"']", m.group(1))
                if sm and (typ.group(1).strip().lower() if typ else "") in RUN_SCRIPT: todo.append(os.path.basename(sm.group(1)))
        while todo:
            n = todo.pop()
            if n in js and n not in loaded: loaded.add(n); todo += sorted(js[n].imports)
        for n in sorted({c[0].name for c in controls} - loaded):
            bad("module_not_loaded", n, "index.html bu modulu yuklemiyor (script src / import zinciri yok); kontrolleri tarayicida OLUSMAZ")

    # ---- baglama ----
    def aliases(j, scope, var):
        """scope `return { ..., var, ... }` donduruyor ve `const OBJ = scope()` varsa -> ['OBJ.var' ...]."""
        if scope is None: return []
        out = []
        for m in re.finditer(r"\breturn\s*\{([^{}]*)\}", j.code[scope.a:scope.b]):
            keys = [p.split(":")[0].strip() for p in m.group(1).split(",") if p.split(":")[-1].strip() == var]
            for k in keys:
                for o in re.finditer(r"\b(?:const|let|var)\s+(%s)\s*=\s*%s\s*\(" % (ID, re.escape(scope.name)), j.code): out.append("%s.%s" % (o.group(1), k))
        return out
    bound_handlers = []                                    # yola ulasan dinleyicilerin kapanislari (girdi kurali icin)
    info = {}
    for j in js.values():
        for h in j.handlers:
            cl, rs, prob = reach(j, h)
            info[(j.name, h[3])] = (cl, rs, prob)
            if not prob and rs and rs <= routes: bound_handlers.append((j, h, cl))
    for j, ln, tag, var, scope in controls:
        where, names = "%s:%d" % (j.name, ln), [var] + aliases(j, scope, var)
        mine = [h for h in j.handlers if (h[0] == var and j.enclosing(h[3], j.fns) is scope) or h[0] in names[1:]]
        ok_routes, probs, hname = set(), [], ""
        for h in mine:
            cl, rs, prob = info[(j.name, h[3])]
            if prob: probs.append(prob); continue
            badr = sorted(rs - routes)
            if badr: probs.append("unknown_route %s (%s)" % (",".join(badr), h[1])); continue
            if rs: ok_routes |= rs; hname = hname or "%s:%s" % (h[1], j.code[h[2].a:h[2].b].strip()[:24] if re.fullmatch(ID, j.code[h[2].a:h[2].b].strip()) else "inline")
        if not ok_routes and tag != "button":
            reads = []
            for nm in names:
                for m in re.finditer(r"(?<![\w$.])%s\.(?:value|checked|files)\b(?!\s*=(?!=))" % re.escape(nm), j.code):
                    if nm == var and scope is not None and not (scope.a <= m.start() < scope.b): continue
                    reads.append(m.start())
            for pos in reads:
                hu = j.enclosing(pos, [h[2] for h in j.handlers]); fu = j.enclosing(pos, j.fns)
                unit = hu if hu and (fu is None or hu.b - hu.a <= fu.b - fu.a) else fu
                if unit is None: continue
                for bj, bh, cl in bound_handlers:
                    if bj is j and (unit.key in cl or unit is bh[2]):
                        ok_routes |= info[(j.name, bh[3])][1]; hname = hname or "okuyan:%s" % unit.name
        for p in probs: bad(p.split()[0], where, "<%s> %s: %s" % (tag, var, p))
        if not mine and tag == "button": bad("no_handler", where, "<button> %s: dinleyici yok" % var)
        elif not ok_routes and not probs:
            bad("no_route" if tag == "button" else "input_unbound", where,
                "<%s> %s: %s" % (tag, var, "handler sunulan bir yola ulasmiyor" if tag == "button" else "deger, yola ulasan bir handler'da okunmuyor"))
        rows.append({"file": j.name, "line": ln, "tag": tag, "name": var, "handler": hname, "routes": sorted(ok_routes), "ok": bool(ok_routes) and not probs})
    for j in js.values():                                  # UI'nin andigi niyet turleri sunucuda var mi
        # yalniz niyet baglami: ciplak `kind === "x"`, niyet govdesi `{ kind: "x", decision_id ...}`, `data-kind="x"` (userData.kind vb. HARIC)
        for m in re.finditer(r"(?<![\w$.])kind\s*===?\s*[\"'](\w+)[\"']|(?<![\w$.])kind\s*:\s*[\"'](\w+)[\"']\s*,\s*decision_id\b|data-kind=\\?[\"'](\w+)", j.nc):
            k = m.group(1) or m.group(2) or m.group(3)
            if k not in intents: bad("unknown_kind", "%s:%d" % (j.name, j.line(m.start())), "UI '%s' niyetini aniyor; sunucu INTENTS'te yok" % k)
    return rows, errs

def load(root=ROOT):
    d = os.path.join(root, UI_DIR)
    names = [HTML] + sorted(n for n in os.listdir(d) if n.endswith(".js"))
    out = {}
    for n in names:
        with open(os.path.join(d, n), encoding="utf-8") as f: out[n] = f.read()
    return out

def run(as_json=False):
    try:
        routes, intents = served(); rows, errs = check(load(), routes, intents)
    except (ParseError, OSError, SyntaxError, ValueError) as e:
        rows, errs = [], ["parse_error %s" % e]
    if as_json: print(json.dumps({"controls": rows, "errors": errs, "allowed": not errs}, ensure_ascii=False, indent=1))
    else:
        for r in rows: print("[%s] %s:%d <%s> %s -> %s -> %s" % ("OK" if r["ok"] else "FAIL", r["file"], r["line"], r["tag"], r["name"], r["handler"] or "-", ",".join(r["routes"]) or "-"))
        for e in errs: print("[FAIL] " + e)
        print(json.dumps({"controls": len(rows), "errors": len(errs), "allowed": not errs}))
    return 0 if not errs else 1

# ---------------- self-test (bellek ici fixture + gercek kaynak mutasyonlari; diske YAZMAZ) ----------------
FX_HTML = '<html><body><canvas id="scene"></canvas><script type="module" src="./a.js"></script></body></html>'
FX_JS = '''const CTL = "http://127.0.0.1:8767";
function mk(tag) { const n = document.createElement(tag); return n; }
async function call(path, init) { const r = await fetch(CTL + path, init); return r; }
function install() {
  const b = mk("button"), t = mk("input");
  return { b, t };
}
const ui = install();
async function go() { const v = ui.t.value; await call("/intent", { body: v }); }
ui.b.addEventListener("click", go);
'''

def self_test():
    R, I = {"/intents", "/intent", "/health", "/events", "/board", "/waiting"}, ("status", "emit", "gate", "commit")
    res = []
    def case(name, js, want, html=FX_HTML, routes=R, intents=I, extra=None):
        files = {"index.html": html, "a.js": js}; files.update(extra or {})
        rows, errs = check(files, routes, intents)
        codes = sorted({e.split()[0] for e in errs})
        ok = (not errs) if want is None else (want in codes)
        res.append(ok); print("[%s] %s  (beklenen=%s olculen=%s)" % ("OK" if ok else "FAIL", name, want or "PASS", ",".join(codes) or "PASS"))
        return rows, errs
    sub = lambda a, b, s=FX_JS: (s.replace(a, b) if a in s else None)
    rows, _ = case("B01 fixture: dugme -> go -> call -> /intent; girdi degeri go icinde okunur", FX_JS, None)
    res.append(len(rows) == 2 and all(r["ok"] and r["routes"] == ["/intent"] for r in rows)); print("[%s] B02 fixture 2 kontrol, ikisi de /intent" % ("OK" if res[-1] else "FAIL"))
    case("B03 inline ok-fonksiyonu handler + dogrudan fetch(BASE + \"/events\")", sub('ui.b.addEventListener("click", go);', 'ui.b.addEventListener("click", () => { fetch(CTL + "/events"); go(); });'), None)
    case("B04 onclick ozelligi ile baglama", sub('ui.b.addEventListener("click", go);', 'ui.b.onclick = go;'), None)
    case("B05 HTML'de id'li <button> + getElementById + dinleyici", FX_JS + 'const hb = document.getElementById("hb");\nhb.addEventListener("click", go);\n', None, html=FX_HTML.replace("<canvas", '<button id="hb">x</button><canvas'))
    case("N01 dugmede dinleyici yok", sub('ui.b.addEventListener("click", go);', ''), "no_handler")
    case("N02 handler hicbir yola fetch etmiyor", sub('await call("/intent", { body: v });', 'console.log(v);'), "no_route")
    case("N03 handler sunucunun sunmadigi yola gidiyor (/admin)", sub('call("/intent"', 'call("/admin"'), "unknown_route")
    case("N04 yol yalniz yorumda (kod /intent'e gitmiyor)", sub('await call("/intent", { body: v });', '/* call("/intent") */ console.log(v); // fetch(CTL + "/intent")\n'), "no_route")
    case("N05 isimsiz kontrol: p.append(mk(\"button\"))", FX_JS + 'document.body.append(mk("button"));\n', "anonymous_control")
    case("N06 girdinin degeri yola ulasan hicbir handler'da okunmuyor", sub('const v = ui.t.value;', 'const v = 1;'), "input_unbound")
    case("N07 girdi degeri yalniz ATANIYOR (okuma degil)", sub('const v = ui.t.value;', 'const v = 1; ui.t.value = "x";'), "input_unbound")
    case("N08 girdi degeri yola ulasmayan fonksiyonda okunuyor", sub('const v = ui.t.value;', 'const v = 1;') + 'function dead() { return ui.t.value; }\n', "input_unbound")
    case("N09 handler tanimsiz ad", sub('ui.b.addEventListener("click", go);', 'ui.b.addEventListener("click", missing);'), "handler_unresolved")
    case("N10 dinamik yol: fetch(url) (sabit yol yok, sarmalayici degil)", sub('await call("/intent", { body: v });', 'const url = CTL + v; await fetch(url);'), "unknown_route")
    case("N11 tam URL sabiti (yol ayristirilamaz) -> fail-closed", sub('await call("/intent", { body: v });', 'await fetch("http://127.0.0.1:8767/intent");'), "unknown_route")
    case("N12 HTML'de id'siz <button>", FX_JS, "html_no_id", html=FX_HTML.replace("<canvas", "<button>x</button><canvas"))
    case("N13 HTML'de id'li ama JS'te baglanmamis <input>", FX_JS, "html_unreferenced", html=FX_HTML.replace("<canvas", '<input id="q"><canvas'))
    case("N14 HTML inline onclick", FX_JS, "inline_handler", html=FX_HTML.replace("<canvas", '<div onclick="go()"></div><canvas'))
    case("N15 HTML <form>", FX_JS, "form_unsupported", html=FX_HTML.replace("<canvas", "<form></form><canvas"))
    case("N16 JS string'i icinde <button> (innerHTML)", FX_JS + 'document.body.innerHTML = "<button>x</button>";\n', "html_in_js")
    case("N17 UI sunucuda olmayan niyeti aniyor (kind === \"nuke\")", FX_JS + 'function k(kind) { return kind === "nuke"; }\n', "unknown_kind")
    case("N18 data-kind ile sunucuda olmayan niyet", FX_JS + "const q = '[data-kind=\"wipe\"]';\n", "unknown_kind")
    case("N18b niyet govdesinde sunucuda olmayan tur: { kind: \"wipe\", decision_id }", FX_JS + 'const body = { kind: "wipe", decision_id: "D-001" };\n', "unknown_kind")
    case("B06 niyet DISI `x.userData.kind = ...` / `{ kind: \"character\" }` niyet sayilmaz", FX_JS + 'const m = { userData: { kind: "character" } }; if (m.userData.kind === "desk") go();\n', None)
    case("N19 dinamik etiket: document.createElement(x)", FX_JS + 'const x = "but" + "ton"; const z = document.createElement(x);\n', "dynamic_tag")
    case("N20 dengesiz parantez -> parse_error", FX_JS + "function broken() { if (1) { \n", "parse_error")
    case("N21 kapanmayan string -> parse_error", FX_JS + 'const s = "abc;\n', "parse_error")
    case("N22 hic kontrol yok -> bos gecis yasak", 'const a = 1;\n', "no_controls")
    case("N23 dinleyici baska fonksiyondaki ayni adli degiskene bagli (kapsam ayrimi)", sub('ui.b.addEventListener("click", go);', 'function other() { const b = document.body; b.addEventListener("click", go); }'), "no_handler")
    case("N24 dugme handler'i yalniz baska bir dinleyiciyi KAYDEDEN fonksiyonu cagiriyor (kayit != cagri)",
         sub('ui.b.addEventListener("click", go);', 'function reg() { document.body.addEventListener("click", go); }\nui.b.addEventListener("click", reg);'), "no_route")
    case("N25 sunucu /intent yolunu sunmuyor", FX_JS, "unknown_route", routes=R - {"/intent"})
    case("N26 yola dinamik ek: call(\"/intent\" + ui.t.value)", sub('call("/intent", {', 'call("/intent" + ui.t.value, {'), "unknown_route")
    case("N27 yola sabit ek: call(\"/intent\" + \"/events\") (sunucu /intent/events sunmuyor)", sub('call("/intent", {', 'call("/intent" + "/events", {'), "unknown_route")
    case("N28 sarmalayici yola ek yapiyor: fetch(CTL + path + \"x\")", sub('fetch(CTL + path, init)', 'fetch(CTL + path + "x", init)'), "unknown_route")
    case("N29 sablon dizgisi yolu: fetch(`${CTL}/intent`)", sub('await call("/intent", { body: v });', 'await fetch(`${CTL}/intent`);'), "unknown_route")
    case("N30 ayni satirda iki dinleyici: bos dugme handler'i, yandaki ag yapan dinleyiciden onay ALAMAZ",
         sub('ui.b.addEventListener("click", go);', 'ui.b.addEventListener("click", () => {}); document.body.addEventListener("click", () => { go(); });'), "no_route")
    case("B07 ayni satirda iki dinleyici, ters sira: gecerli dugme REDDEDILMEZ",
         sub('ui.b.addEventListener("click", go);', 'ui.b.addEventListener("click", () => { go(); }); document.body.addEventListener("click", () => {});'), None)
    case("N31 HTML satir ici <script> handler'siz dugme olusturuyor", FX_JS, "inline_script", html=FX_HTML.replace("</body>", '<script>const z = document.createElement("button"); document.body.append(z);</script></body>'))
    case("N32 HTML satir ici <script type=module> govdesi", FX_JS, "inline_script", html=FX_HTML.replace("</body>", '<script type="module">import "./a.js";</script></body>'))
    case("B08 veri blogu <script type=importmap> ve bos src'li script serbest", FX_JS, None, html=FX_HTML.replace("</body>", '<script type="importmap">{"imports": {}}</script></body>'))
    RM = {"/intents": {"GET"}, "/intent": {"POST"}, "/health": {"GET"}, "/events": {"GET"}, "/board": {"GET"}, "/waiting": {"GET"}}
    POST = sub('call("/intent", { body: v })', 'call("/intent", { method: "POST", body: v })')
    case("B10 yontem: POST /intent, sunucu /intent'i POST ile sunuyor", POST, None, routes=RM)
    case("N34 yontem: GET /intent (init'te method yok), sunucu yalniz POST sunuyor", FX_JS, "unknown_route", routes=RM)
    case("N35 yontem: POST /intents, sunucu yalniz GET sunuyor", sub('call("/intent", { body: v })', 'call("/intents", { method: "POST", body: v })'), "unknown_route", routes=RM)
    case("N36 yontem dinamik: { method: m }", sub('call("/intent", { body: v })', 'const m = "POST"; await call("/intent", { method: m, body: v })'), "unknown_route", routes=RM)
    case("N37 init opak degisken: call(\"/intent\", opts)", sub('call("/intent", { body: v })', 'const opts = { method: "POST" }; await call("/intent", opts)'), "unknown_route", routes=RM)
    case("N38 sarmalayici yontemi sabitliyor (GET), cagri POST /intent bekliyor", sub('fetch(CTL + path, init)', 'fetch(CTL + path, { ...init, method: "GET" })', POST), "unknown_route", routes=RM)
    case("B11 sarmalayici Object.assign({ cache }, init): yontem cagri yerinden", sub('fetch(CTL + path, init)', 'fetch(CTL + path, Object.assign({ cache: "no-store" }, init))', POST), None, routes=RM)
    SWAP = sub('async function call(path, init) {', 'async function call(init, path) {', POST)
    case("N39 sarmalayicida yol IKINCI parametre, cagri eski sirada: call(\"/intent\", {...})", SWAP, "unknown_route", routes=RM)
    case("B12 sarmalayicida yol IKINCI parametre, cagri guncel: call({...}, \"/intent\")", sub('call("/intent", { method: "POST", body: v })', 'call({ method: "POST", body: v }, "/intent")', SWAP), None, routes=RM)
    case("N40 handler cagri SONUCU: addEventListener(\"click\", go())", sub('ui.b.addEventListener("click", go);', 'ui.b.addEventListener("click", go());'), "handler_not_function")
    case("N41 onclick = go() (cagri sonucu)", sub('ui.b.addEventListener("click", go);', 'ui.b.onclick = go();'), "handler_not_function")
    case("B13 handler function ifadesi / async ok", sub('ui.b.addEventListener("click", go);', 'ui.b.addEventListener("click", function () { go(); }); ui.b.addEventListener("click", async (e) => { await go(); });'), None)
    case("N42 sayfa kontrolun modulunu yuklemiyor (script src yok)", FX_JS, "module_not_loaded", html=FX_HTML.replace('<script type="module" src="./a.js"></script>', ''))
    case("N43 script etiketi yalniz YORUMDA", FX_JS, "module_not_loaded", html=FX_HTML.replace('<script type="module" src="./a.js"></script>', '<!-- <script type="module" src="./a.js"></script> -->'))
    case("N44 kontrol, yuklenmeyen ve import edilmeyen ikinci modulde", FX_JS, "module_not_loaded", extra={"c.js": 'const H = "http://127.0.0.1:8767";\nconst z = document.createElement("button");\nz.addEventListener("click", () => { fetch(H + "/events"); });\n'})
    case("B14 kontrolun modulu import zinciriyle yukleniyor (a.js -> c.js)", 'import "./c.js";\n' + FX_JS, None, extra={"c.js": 'const H = "http://127.0.0.1:8767";\nconst z = document.createElement("button");\nz.addEventListener("click", () => { fetch(H + "/events"); });\n'})
    case("N45 script src var ama tur calistirilmaz (type=application/json)", FX_JS, "module_not_loaded", html=FX_HTML.replace('type="module" src="./a.js"', 'type="application/json" src="./a.js"'))
    TWO = sub('async function call(path, init) { const r = await fetch(CTL + path, init); return r; }', 'async function call(path, a, b) { const r = await fetch(CTL + path, Object.assign({}, a, b)); return r; }')
    case("N46 sarmalayici iki opak secenegi birlestiriyor: call(\"/intents\", { method: \"POST\" }, { cache })", sub('call("/intent", { body: v })', 'call("/intents", { method: "POST" }, { cache: "no-store" })', TWO), "unknown_route", routes=RM)
    NS = 'import * as api from "./b.js";\nconst x = document.createElement("button");\nx.addEventListener("click", %s);\n'
    BJS = {"b.js": 'const H = "http://127.0.0.1:8767";\nexport async function go() { await fetch(H + "/intent"); }\n'}
    case("B09 namespace referansi handler: addEventListener(\"click\", api.go)", NS % "api.go", None, extra=BJS)
    case("N33 namespace referansi cozulemiyor: api.missing", NS % "api.missing", "handler_unresolved", extra=BJS)
    # ---- gercek repo ----
    try:
        routes, intents = served(); real = load()
    except (ParseError, OSError, SyntaxError, ValueError) as e:
        print("[FAIL] R00 gercek kaynak okunamadi: %s" % e); res.append(False); routes, intents, real = R, I, {}
    if real:
        rows, errs = check(real, routes, intents)
        ok = not errs and len(rows) >= 9 and all(r["ok"] for r in rows)
        res.append(ok); print("[%s] R01 gercek office3d: %d kontrol, hepsi bagli, hata=%d" % ("OK" if ok else "FAIL", len(rows), len(errs)))
        ok = (routes.get("/intents") == {"GET"} and routes.get("/intent") == {"POST"} and "commit" in intents
              and all(routes.get(k) == {"GET"} for k in ("/events", "/board", "/waiting")))
        res.append(ok); print("[%s] R02 sunucu kaynaklarindan yollar=%s niyet=%d" % ("OK" if ok else "FAIL", sorted(routes), len(intents)))
        def mut(name, a, b, want, target="office3d_console.js", **kw):
            m = dict(real); s = sub(a, b, real.get(target, ""))
            if s is None: res.append(False); print("[FAIL] %s  (mutasyon hedefi kaynakta YOK: %r)" % (name, a[:50])); return
            m[target] = s
            _, e = check(m, kw.get("routes", routes), kw.get("intents", intents))
            codes = sorted({x.split()[0] for x in e}); ok = want in codes
            res.append(ok); print("[%s] %s  (beklenen=%s olculen=%s)" % ("OK" if ok else "FAIL", name, want, ",".join(codes) or "PASS"))
        mut("R03 mutasyon: niyet dugmesinin dinleyicisi silindi", 'b.addEventListener("click", () => run(k.kind));', '', "no_handler")
        mut("R04 mutasyon: BAGLAN dugmesinin dinleyicisi silindi", 'ui.btnC.addEventListener("click", connect);', '', "no_handler")
        mut("R05 mutasyon: ONAYLA dugmesi approve yerine bos handler", 'b.addEventListener("click", () => approve(task, row[3], row[2]));', 'b.addEventListener("click", () => {});', "no_route")
        mut("R06 mutasyon: POST yolu /intent -> /exec", 'call("/intent", {\n    method: "POST",\n    headers: Object.assign({ "Content-Type": "application/json" }, authHeaders()),\n    body: JSON.stringify(intentBody(kind, did))', 'call("/exec", {\n    method: "POST",\n    headers: Object.assign({ "Content-Type": "application/json" }, authHeaders()),\n    body: JSON.stringify(intentBody(kind, did))', "unknown_route")
        mut("R07 mutasyon: commit mesaji girdisi artik okunmuyor", 'b.message = ui.msg.value.trim();', 'b.message = "x";', "input_unbound")
        mut("R08 mutasyon: UI olmayan niyeti aniyor", 'if (kind === "gate")', 'if (kind === "nuke")', "unknown_kind")
        mut("R09 sunucu /intents yolunu sunmuyor olsaydi", 'ui.btnC', 'ui.btnC', "unknown_route", routes={k: v for k, v in routes.items() if k != "/intents"})
        mut("R10 sunucu INTENTS'ten commit cikarilsaydi", 'ui.btnC', 'ui.btnC', "unknown_kind", intents=tuple(k for k in intents if k != "commit"))
        mut("R11 mutasyon: index.html konsol modulunu yuklemiyor", '<script type="module" src="./office3d_console.js"></script>', '', "module_not_loaded", target="index.html")
        mut("R12 mutasyon: BAGLAN dinleyicisi connect() cagri sonucu", 'ui.btnC.addEventListener("click", connect);', 'ui.btnC.addEventListener("click", connect());', "handler_not_function")
        mut("R13 mutasyon: /intents'e POST (sunucu yalniz GET sunuyor)", 'call("/intents", { headers: authHeaders(),', 'call("/intents", { method: "POST", headers: authHeaders(),', "unknown_route")
        mut("R14 mutasyon: onay POST'undan method silindi (GET /intent sunulmuyor)", 'const r = await call("/intent", { method: "POST",', 'const r = await call("/intent", {', "unknown_route")
        mut("R15 mutasyon: call(init, path) parametre sirasi degisti, cagrilar eski sirada", 'async function call(path, init) {', 'async function call(init, path) {', "unknown_route")
    n = sum(1 for x in res if x)
    print("SELFTEST %s (%d/%d)" % ("PASS" if n == len(res) else "FAIL", n, len(res)))
    return 0 if n == len(res) else 1

def main(argv):
    if argv == ["--self-test"]: return self_test()
    if argv in ([], ["--json"]): return run(as_json=bool(argv))
    print("kullanim: office_binding_check.py [--json] | --self-test", file=sys.stderr)
    return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

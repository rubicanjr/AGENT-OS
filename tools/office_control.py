#!/usr/bin/env python3
# office_control.py - D-125/D-134 OFFICE_CONTROL_PLANE: niyet konsolu. NIYET -> SABIT komut sablonu.
# KEYFI SHELL YOK. D-208: anahtar yalniz yerel yardimcida, viewer tek kullanimlik bilet alir.
import base64, http.client, json, os, re, secrets, shutil, stat, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib import request as urlreq
HERE, ROOT = Path(__file__).resolve().parent, Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import office_stream as stream, office_dispatch as dispatch
import office_chat as chatmod
import office_pairing
import office_pilot as pilot
import office_pilot_durdur as durdur
import office_pilot_review as pilot_review
from redaction import giris_gizli
try: import office_pilot_durum as durum  # D-255: yalniz ekran bilgisi; yuklenemezse /pilot onsuz calisir
except Exception: durum = None
from contextlib import nullcontext
PY, TOKEN = sys.executable, ""; HOST, PORT, ORIGIN = "127.0.0.1", 8767, "http://127.0.0.1:8899"
HEALTH_URL, TIMEOUT, TAIL, MAXBODY = "http://127.0.0.1:8765/health", 120, 40, 8192; DID_RE, TASK_RE = re.compile(r"^D-[0-9]{3}$"), re.compile(r"^[A-Za-z0-9_.\-]{1,24}$")
ACT_RE = re.compile(r"^(TRANSITION:(SCHEDULED|IN_PROGRESS|WAITING_DECISION|ON_HOLD|DONE)|[A-Za-z0-9_.\-:]{1,40})$"); SAFE_RE = re.compile(r"^[A-Za-z0-9 .,:_\-/()\[\]]{1,200}$")   # ; | & $ ` > < " ' \n -> REDDEDILIR
ROLES, STATUSES = ("ARCHITECT", "BUILDER", "VERIFIER", "COMMITTER", "SYSTEM"), ("OK", "RED", "BLOCKED"); DEFMOD, TDIR_ENV = "tools/office_control.py", "AGENT_OS_TOKEN_DIR"   # token dosyasi REPO DISINDA
AUDIT = {"tools/office_control.py": 310, "tools/office_stream.py": 235, "tools/office_bridge.py": 165, "tools/role_gate.py": 185, "tools/office_dispatch.py": 195, "tools/office_view.py": 210, "tools/independent_audit.py": 150, "tools/incident_log.py": 170, "tools/fleet.py": 280, "tools/compaction_policy.py": 200, "tools/memory.py": 220}

# D-238: hata yaniti rehberlik tablosu (sabit). next_step yalniz yonlendirme; hint hassas durum icermez.
# HTTP kodlari ve error degerleri DONDURULMUS — tablo yalniz alan EKLER, hicbir seyi degistirmez.
ERROR_GUIDANCE = {
    "unauthorized": ("token_gerekli", "Istemci kimligi dogrulanamadi: istek yetkilendirme denetimini gecemedi."),
    "pairing_failed": ("ticket_invalid_or_consumed", "Bilet gecersiz veya kullanilmis: bilet tek kullanimliktir; gecerli bilet konsolun baglanti adiminda uretilir."),
    "not_found": ("path_check", "Yol eslesmedi: servis sabit uclar sunar — /health ve /intents (GET), /pair /intent ve /pilot (POST)."),
    "method_not_allowed": ("method_check", "Yontem bu uc icin izinli degil: /health ve /intents GET; /pair /intent ve /pilot POST kabul eder."),
    "json_required": ("content_type_json", "Istek basligi uyusmuyor: bu uc yalniz application/json govde kabul eder."),
    "bad_body": ("body_size_invalid", "Istek govdesi bos veya boyut sinirinin uzerinde: govde siniri bu uc icin 8192 bayttir."),
    "bad_json": ("json_parse_failed", "Govde cozulenemedi: istek govdesi gecerli bir JSON nesnesi degil."),
    "bad_message": ("commit_message_charset", "Commit mesaji izin verilen karakter kumesi disinda: ASCII-safe bicim ve uzunluk sinirlari zincir sozlesmesinde tanimli."),
    "message_contains_secret": ("message_secret_rejected", "Mesaj gizli deger iceriyor: girisim guvenlik geregi reddedildi; gizli degerler mesajlara yazilmaz."),
    "bad_text": ("chat_text_limits", "Sohbet metni bos veya 400 karakteri asiyor: uzunluk sinirlari zincir sozlesmesinde tanimli."),
    "reserved_pilot_task": ("pilot_ids_system_owned", "Secilen kimlik sistem ayrilmisligina takildi: D205-/GEN- onekli kimlikler zincire ayrilmistir."),
    "bad_task_id": ("task_id_charset", "Gorev kimligi bicim disi: izinli bicim harf/rakam/nokta/tire/altcizgi, en cok 24 karakterdir."),
    "bad_action": ("emit_field_invalid", "Alan degeri sozlesme disi: emit alanlarinin izinli degerleri office_stream semasinda yayimlanir."),
    "bad_role": ("emit_field_invalid", "Alan degeri sozlesme disi: emit alanlarinin izinli degerleri office_stream semasinda yayimlanir."),
    "bad_status": ("emit_field_invalid", "Alan degeri sozlesme disi: emit alanlarinin izinli degerleri office_stream semasinda yayimlanir."),
    "bad_detail": ("emit_field_invalid", "Alan degeri sozlesme disi: emit alanlarinin izinli degerleri office_stream semasinda yayimlanir."),
    "module_not_allowed": ("audit_module_unlisted", "Denetim yalniz izinli modullerde kosar: izinli moduller kontrol duzlemi yapilandirmasinda sabittir."),
    "isolated_session_required": ("session_isolation_missing", "Bu islem izole oturum gerektiriyor: istek zincirin izole calisma alani baglaminin disindan geldi."),
    "invalid_pilot": ("pilot_id_unknown", "Pilot istegi dogrulanamadi: istek zincirin pilot dogrulama denetimini gecemedi."),
    "origin_denied": ("origin_not_allowed", "Origin basligi izinli degil: izinli koken servis yapilandirmasinda tanimli."),
    "closure_conflict": ("closure_already_exists", "Bu kart icin kapanis kaydi zaten var: kapanis adimi daha once tamamlanmis."),
    "approval_expired": ("approval_window_passed", "Kapanis onayi dogrulanamadi: onay penceresi dolmus veya istek onay verilen icerikten farkli."),
    "task_text_conflict": ("new_task_id", "Bu gorev numarasi baska bir metinle kullanilmis; yeni numara verin."),
    "pilot_busy": ("pilot_submission_in_flight", "Zincir mesgul: eszamanli tek islem yurutur ve su anda baska bir istek isleniyor."),
    "pilot_unavailable": ("journal_unreadable", "Zincir kaydi okunamiyor: kayd okunabilirligi ofis_doktor.ps1 ile olculur."),
    "intent_failed": ("intent_internal_error", "Ic hata ayrintisi olay kaydinda tutulur: servis sagligi ofis_doktor.ps1 ile olculur."),
    "timeout": ("intent_exec_timeout", "Islem suresi asildi: hedef komut sure sinirini gecti; yereldeki durumu ofis_doktor.ps1 ile olculur."),
    "kind_not_allowed": ("intent_kind_unlisted", "Niyet turu izinli degil: izinli niyet turleri /intents yanitinda yayimlanir."),
    "bad_decision_id": ("decision_id_format", "Karar kimligi bicim disi: kimlik D-NNN bicimindedir."),
    "bad_pilot": ("pilot_payload_invalid", "Pilot istegi sozlesme disi: istek bicimi zincir sozlesmesinde tanimli."),
    "decision_mismatch": ("decision_context_mismatch", "Karar kimligi baglamla uyusmuyor: istek kimligi kart kaydiyla eslesmedi."),
}
# D-264: "kesin" yalniz _gonder'in claim'den onceki hatasinda; digerlerinde saglayiciya ulasilmis olabilir.
GONDERIM = {"kesin": "Gönderilmedi: sağlayıcıya istek gitmedi. Bağlantıyı denetleyin; aynı görev numarasıyla yeniden gönderebilirsiniz.",
            "onaysiz": "Bu istek gönderilmedi. Görev kaydı okunamadığı için daha önce gönderildi mi bilinmiyor.",
            "bilinmiyor": "Gönderildi mi bilinmiyor. Yeniden göndermeyin; karta ve sağlayıcı ekranına bakın."}
GIZLI = "İstek işlenmedi: girilen metinde anahtar veya parola biçimli bir değer var. Değeri metinden çıkarın. Gerçek bir anahtarsa iptal edip yenileyin."
GIT_STEP_GUIDANCE = ("git_step_failed", "Git adimi tamamlanamadi: depo durumunu yerelde olcun; tail alaninda komut ciktisi var.")

def _guide(obj):
    # D-238: error iceren govdeye tablo varsa next_step+hint ekler; yoksa dokunmaz. Degerleri DEGISTIRMEZ.
    if not isinstance(obj, dict) or "error" not in obj: return obj
    g = ERROR_GUIDANCE.get(obj["error"])
    if g is None and str(obj["error"]).startswith("git_") and str(obj["error"]).endswith("_failed"): g = GIT_STEP_GUIDANCE
    return obj if g is None else {**obj, "next_step": g[0], "hint": g[1]}

INTENTS = ("status", "health", "emit", "verify", "dispatch", "gate", "commit", "audit", "chat", "pilot")
DEFAULT_INTENTS = tuple(k for k in INTENTS if k != "pilot")
SPEC = {"pilot": ("D-205 dosyalarını çıkar", ["task_id"], pilot.PROMPT),
        "status": ("Durum tablosu", ["decision_id?"], "office_stream.py --show"),
        "health": ("Bridge saglik", ["decision_id?"], "GET bridge /health"),
        "emit": ("Olay yaz", ["decision_id", "task_id", "role", "action", "status", "detail?"], "office_stream.py --emit <did> <task> <role> <action> <status> <detail>"),
        "verify": ("Verifier kos", ["decision_id"], "powershell -File scripts/office_verifier_<did>.ps1"),
        "dispatch": ("Dispatch kos", ["decision_id"], "office_dispatch.py --decision <did>"),
        "gate": ("Commit gate", ["decision_id"], "role_gate.py --check <did> commit COMMITTER rubi-committer"),
        "commit": ("Commit (gate sonrasi)", ["decision_id", "message"], "gate -> git add -- <allowlist yollari> -> git commit -m <did>: <msg> -> git log -1"),
        "audit": ("Bagimsiz denetim", ["decision_id", "module?"], "independent_audit.py --decision <did> --module <m> --limit <m>=<n>"),
        "chat": ("Ofis sohbeti (D-126)", ["decision_id", "text"], "office_chat.parse -> tier -> WRITE icin confirm sart -> ic niyet")}
def _is_nt(): return os.name == "nt"  # test seam: monkeypatch ile posix simule edilir (os.name patch'i pathlib'i kirar - olculdu)
def _ps():
    import shutil as _s; return _s.which("powershell") or _s.which("pwsh") or "powershell"  # PS cross-platform; yoksa OSError graceful
def _win_acl_verify(yol, owner=False):
    check = "$a.GetOwner([System.Security.Principal.SecurityIdentifier]).Value -eq $sid.Value -and " if owner else ""
    ps = ("$ErrorActionPreference='Stop';$p=$env:AGENT_OS_ACL_PATH;$sid=[System.Security.Principal.WindowsIdentity]::GetCurrent().User;"
          "$a=Get-Acl -LiteralPath $p;$r=@($a.GetAccessRules($true,$false,[System.Security.Principal.SecurityIdentifier]));"
          "if(" + check + "$a.AreAccessRulesProtected -and $r.Count -eq 1 -and $r[0].IdentityReference.Value -eq $sid.Value -and $r[0].FileSystemRights -eq [System.Security.AccessControl.FileSystemRights]::FullControl -and $r[0].AccessControlType -eq [System.Security.AccessControl.AccessControlType]::Allow -and -not $r[0].IsInherited){exit 0};exit 1")
    env, enc = dict(os.environ, AGENT_OS_ACL_PATH=yol), base64.b64encode(ps.encode("utf-16le")).decode("ascii")
    return subprocess.run([_ps(), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-EncodedCommand", enc], capture_output=True, env=env, timeout=15).returncode == 0
def win_acl_verify_many(yollar, owner=False, runner=subprocess.run):
    """D-250: birden cok yolun ACL dogrulamasi TEK PowerShell surecinde; kural kumesi _win_acl_verify ile ayni
    (owner=True ise sahiplik de). Bos liste surecssiz True. Yollar script metnine GOMULMEZ — JSON olarak stdin'den gider
    (O-3: ortam blogu siniri + miras sizintisi yok). Hata/zaman asimi/parse bozuklugu -> False (fail-closed)."""
    if not yollar:
        return True
    check = "$a.GetOwner([System.Security.Principal.SecurityIdentifier]).Value -eq $sid.Value -and " if owner else ""
    ps = ("$ErrorActionPreference='Stop';$sid=[System.Security.Principal.WindowsIdentity]::GetCurrent().User;"
          "$liste=[Console]::In.ReadToEnd() | ConvertFrom-Json;"
          "foreach($p in $liste){"
          "$a=Get-Acl -LiteralPath $p;$r=@($a.GetAccessRules($true,$false,[System.Security.Principal.SecurityIdentifier]));"
          "if(-not(" + check + "$a.AreAccessRulesProtected -and $r.Count -eq 1 -and $r[0].IdentityReference.Value -eq $sid.Value -and $r[0].FileSystemRights -eq [System.Security.AccessControl.FileSystemRights]::FullControl -and $r[0].AccessControlType -eq [System.Security.AccessControl.AccessControlType]::Allow -and -not $r[0].IsInherited)){exit 1}}"
          "exit 0")
    enc = base64.b64encode(ps.encode("utf-16le")).decode("ascii")
    try:
        return runner([_ps(), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-EncodedCommand", enc],
                      input=json.dumps([str(y) for y in yollar]), text=True, capture_output=True, timeout=15).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False
def _win_acl_write(yol, tok, owner=False):
    assign = "$acl.SetOwner($sid);" if owner else ""
    # Token stdin'den gelir (komut satirina/script'e yazilmaz). DACL, yazilan baytlar ONCESI ayni acik $fs handle'i uzerinden dogrulanir.
    ps = ("$ErrorActionPreference='Stop';$p=$env:AGENT_OS_ACL_PATH;$sid=[System.Security.Principal.WindowsIdentity]::GetCurrent().User;"
          "$acl=New-Object System.Security.AccessControl.FileSecurity;$acl.SetAccessRuleProtection($true,$false);" + assign +
          "$rule=[System.Security.AccessControl.FileSystemAccessRule]::new($sid,[System.Security.AccessControl.FileSystemRights]::FullControl,[System.Security.AccessControl.AccessControlType]::Allow);$acl.SetAccessRule($rule);$fs=$null;try{"
          "$fs=[System.IO.FileStream]::new($p,[System.IO.FileMode]::CreateNew,[System.Security.AccessControl.FileSystemRights]::FullControl,[System.IO.FileShare]::None,4096,[System.IO.FileOptions]::None,$acl);"
          "$a=$fs.GetAccessControl();$r=@($a.GetAccessRules($true,$false,[System.Security.Principal.SecurityIdentifier]));"
          "if(-not($a.AreAccessRulesProtected -and $r.Count -eq 1 -and $r[0].IdentityReference.Value -eq $sid.Value -and $r[0].FileSystemRights -eq [System.Security.AccessControl.FileSystemRights]::FullControl -and $r[0].AccessControlType -eq [System.Security.AccessControl.AccessControlType]::Allow -and -not $r[0].IsInherited)){exit 3};"
          "$tok=[Console]::In.ReadToEnd();$b=[System.Text.Encoding]::UTF8.GetBytes($tok);$fs.Write($b,0,$b.Length);$fs.Flush($true);exit 0}finally{if($fs){$fs.Close()}}")
    env, enc = dict(os.environ, AGENT_OS_ACL_PATH=yol), base64.b64encode(ps.encode("utf-16le")).decode("ascii")
    return subprocess.run([_ps(), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-EncodedCommand", enc], input=tok, text=True, capture_output=True, env=env, timeout=15).returncode == 0
def token_dir(): return Path(os.environ.get(TDIR_ENV) or os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "agent_os"))
def token_path(): return token_dir() / "control.token"
def protect_directory(path):
    script = ("$ErrorActionPreference='Stop';$sid=[System.Security.Principal.WindowsIdentity]::GetCurrent().User;"
              "$acl=New-Object System.Security.AccessControl.DirectorySecurity;$acl.SetAccessRuleProtection($true,$false);"
              "$acl.SetOwner($sid);$acl.SetAccessRule([System.Security.AccessControl.FileSystemAccessRule]::new("
              "$sid,'FullControl','Allow'));Set-Acl -LiteralPath $env:AGENT_OS_ACL_PATH -AclObject $acl")
    subprocess.run([_ps(), "-NoProfile", "-NonInteractive", "-Command", script], timeout=15, check=True,
                   env=dict(os.environ, AGENT_OS_ACL_PATH=str(path)), capture_output=True)

def private_path(path, info, mode):
    if _is_nt():
        pilot.require(_win_acl_verify(str(path), owner=True))
    else:
        pilot.require(info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == mode)

def _private_file(path):
    return _win_acl_verify(str(path)) if _is_nt() else (lambda st: (st.st_uid, stat.S_IMODE(st.st_mode)) == (os.getuid(), 0o600))(os.stat(path))
def open_office(open_url):
    path = token_path()
    try:
        if path.is_symlink() or not path.is_file():
            return 2
        if _is_nt():
            if not _win_acl_verify(str(path)):
                return 2
        elif stat.S_IMODE(path.stat().st_mode) != 0o600:
            return 2
        key = path.read_text(encoding="ascii").strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]{32}", key):
            return 2
        open_url(ORIGIN + "/#pair=" + office_pairing.issue(key))
        return 0
    except (OSError, UnicodeError, subprocess.SubprocessError):
        return 2

def _sh(argv, timeout=TIMEOUT, cwd=None):
    try: p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, cwd=cwd or str(ROOT))
    except subprocess.TimeoutExpired: return {"code": -9, "out": "TIMEOUT", "timeout": True}
    except OSError as e: return {"code": -1, "out": "OSError:" + e.__class__.__name__, "timeout": False}
    return {"code": p.returncode, "out": (p.stdout or "") + (p.stderr or ""), "timeout": False}
def _tail(s):
    t = str(s or ""); return "\n".join((t.replace(TOKEN, "[REDACTED]") if TOKEN else t).splitlines()[-TAIL:])
def _allowed(out):                      # gate cikisinin SON json satiri otorite; yoksa fail-closed DENY
    for line in reversed(str(out).splitlines()):
        if line.strip().startswith("{"):
            try: return json.loads(line).get("allowed") is True
            except ValueError: return False
    return False
def _argv(kind, b, did):
    s = lambda n: str(HERE / n)
    if kind == "status": return [PY, s("office_stream.py"), "--show"]
    if not DID_RE.fullmatch(str(did)): raise ValueError("bad_decision_id")
    if kind == "verify":
        p = (ROOT / "scripts" / ("office_verifier_%s.ps1" % did.replace("-", "").lower())).resolve()
        if p.parent != (ROOT / "scripts").resolve(): raise ValueError("verify_outside_scripts")
        return [_ps(), "-ExecutionPolicy", "Bypass", "-File", str(p)]
    if kind == "dispatch": return [PY, s("office_dispatch.py"), "--decision", did]
    if kind == "gate": return [PY, s("role_gate.py"), "--check", did, "commit", "COMMITTER", "rubi-committer"]
    if kind == "audit":
        m = str(b.get("module") or DEFMOD)
        return [PY, s("independent_audit.py"), "--decision", did, "--module", m, "--limit", "%s=%d" % (m, AUDIT[m])]
    return [PY, s("office_stream.py"), "--emit", did, str(b["task_id"]), str(b["role"]), str(b["action"]), str(b["status"]), str(b.get("detail") or "")]
def _bad_emit(b):
    if pilot.available() and (str(b.get("task_id")).startswith("D205-") or str(b.get("task_id")).startswith("GEN-")):
        return "reserved_pilot_task"
    for key, bad, test in (("task_id", "bad_task_id", TASK_RE), ("action", "bad_action", ACT_RE)):
        if not test.match(str(b.get(key) or "")): return bad
    if str(b.get("role") or "") not in ROLES: return "bad_role"
    if str(b.get("status") or "") not in STATUSES: return "bad_status"
    if str(b.get("detail") or "") and not SAFE_RE.match(str(b["detail"])): return "bad_detail"
def _commit(b, did, run, cwd, files=None, log=None):
    msg = str(b.get("message") or "").strip()
    if not SAFE_RE.match(msg): return 400, {"error": "bad_message"}
    if TOKEN and TOKEN in msg: return 400, {"error": "message_contains_secret"}
    g = run(_argv("gate", b, did), TIMEOUT, cwd)
    if g["timeout"]: return 504, {"error": "timeout", "kind": "commit"}
    if not _allowed(g["out"]): return 200, {"kind": "commit", "denied": True, "exit": g["code"], "tail": _tail(g["out"])}
    out = ""
    files = [f if os.path.isabs(f) else os.path.join(cwd or str(ROOT), f) for f in (files or ())]
    stage = ["git", "add", "--"] + dispatch.stage_paths(did, log, files)
    for a in (stage, ["git", "commit", "-m", "%s: %s" % (did, msg)], ["git", "log", "-1", "--oneline"]):
        r = run(a, TIMEOUT, cwd); out = r["out"]
        if r["timeout"]: return 504, {"error": "timeout", "kind": "commit", "tail": _tail(out)}
        if r["code"] and a[1] in ("add", "commit"): return 200, {"kind": "commit", "denied": False, "exit": r["code"], "error": "git_%s_failed" % a[1], "tail": _tail(out)}
    return 200, {"kind": "commit", "denied": False, "exit": 0, "tail": _tail(out)}
def _chat(b, did, run, cwd, files=None, log=None):
    # D-126: parse -> tier -> WRITE icin confirm zorunlu (SUNUCU tarafi; UI'ya guvenilmez, TRAP-B).
    # Ham metin journal'a/yanita TASINMAZ (sizinti riski); ic niyet mevcut _execute kollarina delege.
    text = str((b or {}).get("text") or "").strip()
    if not text or len(text) > 400: return 400, {"error": "bad_text"}
    p = chatmod.parse(text, did)
    if not p.get("ok"): return 200, {"kind": "chat", "exit": 0, "clarify": p["clarify"]}
    if TOKEN and p.get("summary"): p["summary"] = p["summary"].replace(TOKEN, "[REDACTED]")
    if p["tier"] == "WRITE" and b.get("confirm") is not True:
        return 200, {"kind": "chat", "exit": 0, "needs_confirm": True, "tier": p["tier"],
                     "summary": p["summary"], "parsed_kind": p["kind"], "decision_id": p.get("decision_id") or did}
    inner = dict(p["body"]); inner["decision_id"] = p.get("decision_id") or did
    code, out = _execute(p["kind"], inner, inner["decision_id"], run, cwd, files, log)
    out["chat"] = True; out["tier"] = p["tier"]; out["summary"] = p["summary"]; out["needs_confirm"] = False; out["audit_did"] = inner["decision_id"]
    return code, out
def _execute(kind, b, did, run, cwd, files=None, log=None):
    if kind == "chat": return _chat(b, did, run, cwd, files, log)
    if kind == "health":
        try:
            with urlreq.urlopen(HEALTH_URL, timeout=5) as r: return 200, {"kind": kind, "exit": 0, "tail": _tail(r.read().decode("utf-8", "replace"))}
        except Exception as e: return 200, {"kind": kind, "exit": 1, "tail": _tail("bridge_unreachable:" + e.__class__.__name__)}
    if kind == "emit" and (e := _bad_emit(b)): return 400, {"error": e}
    if kind == "audit" and str(b.get("module") or DEFMOD) not in AUDIT: return 400, {"error": "module_not_allowed"}
    if kind == "commit": return _commit(b, did, run, cwd, files, log)
    r = run(_argv(kind, b, did), TIMEOUT, cwd)
    if r["timeout"]: return 504, {"error": "timeout", "kind": kind}
    return 200, {"kind": kind, "exit": r["code"], "tail": _tail(r["out"])}
def _persist(tok, path=None):
    """True=token atomik+0600/ACL ile yazildi; False=guvenlik kontrolu basarisiz (cagiran servisi BASLATMAMALI — fail-closed)."""
    try:
        token_dir().mkdir(mode=0o700, parents=True, exist_ok=True)
        p = Path(path) if path else token_path()
        if p.is_symlink(): raise OSError("token yolu symlink — yazilmaz")
        gecici = str(p) + ".tmp." + secrets.token_hex(4)  # tahmin-edilemez + O_EXCL: temp uzerinde yarisa girilmez
        try:
            if _is_nt():
                if not _win_acl_write(gecici, tok): raise OSError("token ACL ayni acik handle uzerinde yazimdan once dogrulanamadi/yazim basarisiz — guvensiz birakilmaz")
                if not _win_acl_verify(gecici): raise OSError("token ACL yazim sonrasi dogrulanamadi — guvensiz birakilmaz")
            else:
                fd = os.open(gecici, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)  # icerik ONCE gecici dosyada: token yolunda yarim icerik hic gorunmez
                with os.fdopen(fd, "w", encoding="utf-8") as f: f.write(tok); f.flush(); os.fsync(f.fileno())
                if stat.S_IMODE(os.stat(gecici).st_mode) != 0o600: raise OSError("token izni 0600 dogrulanamadi — bit yoksayan fs")
            os.replace(gecici, str(p)) if path is None else (os.link(gecici, str(p)), os.unlink(gecici))  # link: var olan oturum anahtari EZILMEZ (D-244); atomik degisim: kesintide ya eski ya yeni TAM icerik; rename symlink'in KENDISINI degistirir, hedefe dokunmaz
        except (OSError, subprocess.SubprocessError):
            try: os.unlink(gecici)
            except OSError: pass
            raise
        return True
    except (OSError, subprocess.SubprocessError) as e: print("[WARN] token dosyasi guvenli yazilamadi: %s" % e, file=sys.stderr); return False
def _gizli(body):
    """D-267: istekteki herhangi bir metin anahtar bicimli mi, ad=deger (D-269) mi ya da servisin bildigi anahtari iceriyor mu.
    approval ve detail_nonce sunucunun urettigi rastgele degerlerdir; tesadufen anahtara benzeyebilir, taranmaz."""
    bilinen = [x for x in (TOKEN, os.environ.get("DEVIN_API_KEY")) if x and len(x) >= 8]
    yigin = [v for k, v in body.items() if k not in ("approval", "detail_nonce")]
    while yigin:
        v = yigin.pop()
        if isinstance(v, dict): yigin += [*v, *v.values()]
        elif isinstance(v, list): yigin += v
        elif isinstance(v, str) and (giris_gizli(v) or any(x in v for x in bilinen)): return True
    return False
def run_intent(kind, body, deps=None, pairing=None, session=None):
    d = deps or {}
    body = body.copy()
    def reject(reason):
        if session:
            pairing.authorize(session, {}, False)
        return 400, {"error": reason}
    if _gizli(body):  # kayit, onay ve alt surecten once; deger hicbir yanita konmaz
        return 400, dict(reject("message_contains_secret")[1], tail=GIZLI)

    if kind == "pilot":
        if not session or not pilot.available():
            return 403, {"error": "isolated_session_required"}
        task_id = body.get("task_id")
        closing = body.get("mode") == "close"
        reviewing = body.get("mode") == "review"
        inspecting = body.get("mode") == "inspect"  # D-251: sonucu ayri oturumda incelet
        stopping = body.get("mode") == "stop"  # D-254: kartin saglayici oturumunu sonlandir
        genel, gonderim = isinstance(task_id, str) and pilot.TASK_GEN.fullmatch(task_id) is not None, "onaysiz"
        fields = {"kind", "task_id", "decision_id"}
        if closing:
            fields.update(pilot.CLOSE_FIELDS, {"mode"}, {"bitis"} & set(body))
        elif stopping:
            fields.update(durdur.ALANLAR)
        elif reviewing:
            fields.update((pilot.REVIEW_CLOSE_FIELDS - {"approval"}) | {"mode"})
        elif inspecting:
            fields.add("mode")
        elif genel:
            fields.update({"task_text", "acu"})
        if (body.get("kind") != kind or body.get("decision_id") != pilot.DECISION or not isinstance(task_id, str)
                or not (pilot.TASK.fullmatch(task_id) or pilot.TASK_GEN.fullmatch(task_id))
                or set(body) - {"approval", "confirm"} != fields):
            return reject("bad_pilot")
        # D-231: genel serit girdi sinirlari kontrol duzleminde enforce — metin journal'a HIC girmez
        if genel and not closing and not reviewing and not inspecting and not stopping:
            text = body.get("task_text")
            acu = body.get("acu", 1)
            if (not isinstance(text, str) or not 0 < len(text) <= pilot.TEXT_LIMIT
                    or type(acu) is not int or isinstance(acu, bool) or not 1 <= acu <= pilot.ACU_TAVAN):
                return reject("bad_pilot")
        if (reviewing and not genel) or (inspecting and not pilot_review.kimlik(task_id)):
            return reject("bad_pilot")
        try:
            if closing and (not pilot.valid_proof(body) or body.get("bitis", durdur.BEYAN) != durdur.BEYAN
                            or not durdur.vaka_uygun(body)):
                return reject("bad_pilot")
            if reviewing and not pilot.valid_review_proof(dict(body, approval="x" * 32)):
                return reject("bad_pilot")
        except TypeError:
            return reject("bad_pilot")
        try:
            if stopping:
                return durdur.niyet(body, session, pairing)
            if inspecting and not pilot_review.hazir(task_id):  # onay yanmadan once
                return reject("bad_pilot")
            denetim = durdur.denetle(body) if closing else None  # D-270: saglayici, kilit alinmadan once okunur
            with pilot.LOCK:
                neden = closing and durdur.engel(body, denetim)
                if neden:
                    pairing.authorize(session, {}, False)
                    return 409, {"error": "closure_conflict", **durdur.ret_alani(neden)}
                proof = body.get("approval")
                approval = pairing.authorize(session, body, True)
                if approval and approval[0] != 200:
                    return approval
                if closing or reviewing:
                    if reviewing:
                        body["_approval"] = proof or "x" * 32  # ilk tur: bicim yeterli, yazma olmaz
                    card = (pilot.close_task_review if reviewing else pilot.close_task)(body, approval is None)
                    body.pop("_approval", None)
                    if not card:
                        pairing.authorize(session, {}, False)
                        return 409, {"error": "closure_conflict"}
                else:
                    # Keep at most one observation per live D-208 session.
                    with pairing.lock:
                        prior = getattr(pairing, "pilot_windows", {})
                        windows = {key: value for key, value in prior.items()
                                   if office_pairing.store_index(pairing.store_key, key) in pairing.sessions}
                        pairing.pilot_windows = windows
                    if approval:
                        window = pilot.lookup(task_id)[2]
                        windows[session] = (approval[1]["approval"], window)
                    else:
                        expected, window = windows.pop(session, (None, None))
                        if proof != expected or window is None or window[0] != pilot.journal_id():
                            return 409, {"error": "approval_expired"}
                if approval:
                    return approval
            if not closing and not reviewing:
                gonderim = "bilinmiyor"
                if inspecting:
                    card = pilot_review.submit(task_id, approved=window)
                elif genel:
                    card = pilot.submit_general(task_id, body["task_text"], body.get("acu", 1), approved=window)
                else:
                    card = pilot.submit(task_id, approved=window)
        except pilot.Busy:
            return 409, {"error": "pilot_busy"}
        except pilot.Conflict:
            return 409, {"error": "task_text_conflict", "tail": "Bu görev numarası başka bir metinle kullanılmış; yeni numara verin."}
        except pilot.ERRORS as exc:
            tail = GONDERIM["kesin" if getattr(exc, "gonderilmedi", False) else gonderim]
            return 503, {"error": "pilot_unavailable", **({} if closing or reviewing or stopping or not genel else {"tail": tail})}
        return 200, {"kind": kind, "exit": int(card["state"] == "ON_HOLD"), "card": card}
    if kind not in INTENTS: return reject("kind_not_allowed")
    did = body.get("decision_id", "")
    if not isinstance(did, str) or (did and not DID_RE.fullmatch(did)):
        return reject("bad_decision_id")
    parsed = chatmod.parse(body.get("text"), did) if kind == "chat" else {}
    task = body.get("task_id", "") if session and kind == "chat" else ""
    if not isinstance(task, str):
        return reject("bad_task_id")
    if parsed.get("ok"):
        if task and did and did != parsed["decision_id"]:
            return reject("decision_mismatch")
        did = parsed["decision_id"] or ""
    write = kind not in ("health", "status") and (kind != "chat" or parsed.get("tier") == "WRITE")
    if write and not did:
        return reject("bad_decision_id")
    if kind == "emit" and _bad_emit(body) == "reserved_pilot_task":
        return reject("reserved_pilot_task")
    if task and write:
        events, error = stream.read_events_safe()
        if error or stream.states(events).get(task, {}).get("decision_id") != did:
            return reject("decision_mismatch")
    if session:
        prompt = pairing.authorize(session, body, write)
        if prompt:
            code, result = prompt
            if result.get("needs_confirm"):
                result.update(decision_id=did, summary=_tail(parsed.get("summary", kind)), parsed_kind=parsed.get("kind", kind))
            return code, result
    with pilot.locked(create=True) if did and pilot.available() else nullcontext():
        code, out = _execute(kind, body, did, d.get("run", _sh), d.get("cwd"), d.get("files"), d.get("log"))
        ex = out.get("exit", code)
        if did:
            stream.emit(out.get("audit_did") or did, "CTRL", "SYSTEM", "intent_" + kind, "OK" if ex == 0 else "RED", str(ex))
    return code, out
class Handler(BaseHTTPRequestHandler):
    # Windows close RST onarimi (D-122'de olculdu): EOF'a kadar drain -> shutdown(SHUT_WR).
    protocol_version = "HTTP/1.1"
    token, deps = "", {}
    def log_message(self, fmt, *args): pass          # journal/token loga YAZILMAZ
    def finish(self):
        try:
            self.wfile.flush(); self.connection.settimeout(0.25)
            while self.connection.recv(4096): pass
            self.connection.shutdown(2)
        except Exception: pass
        try: super().finish()
        except Exception: pass
    def _send(self, code, obj=None, extra=None):
        # D-135 KURAL-1/2: ACAO + Vary YALNIZ burada uretilir (tek kaynak, cift baslik yasak).
        obj = _guide(obj); raw = b"" if obj is None else json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", ORIGIN)
        self.send_header("Vary", "Origin")
        self.send_header("Cache-Control", "no-store")
        if obj is not None: self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Connection", "close")
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers()
        if raw: self.wfile.write(raw)
        self.wfile.flush()
        self.close_connection = True
    def _viewer(self):
        host = "%s:%d" % self.server.server_address
        return self.headers.get_all("Host") == [host] and self.headers.get_all("Origin") == [ORIGIN]

    def _pre(self, need_token):
        o = self.headers.get("Origin")
        if o is not None and o != ORIGIN: self._send(403, {"error": "origin_denied"}); return False
        self.session = self.headers.get("X-Office-Session")
        if not need_token:
            return True
        if self.session is not None:
            if not self._viewer() or "X-Office-Token" in self.headers:
                self._send(403, {"error": "origin_denied"})
                return False
            valid = self.pairing.active(self.session)
        else:
            tok_in = self.headers.get("X-Office-Token", "")
            valid = bool(tok_in) and tok_in.isascii() and secrets.compare_digest(tok_in, self.token)
        if not valid:
            self._send(401, {"error": "unauthorized"})
            return False
        return True
    def do_GET(self):
        if not self._pre(False): return
        path = self.path.split("?")[0]
        if path == "/health": return self._send(200, {"ok": True, "port": PORT, "kinds": len(INTENTS if pilot.available() else DEFAULT_INTENTS)})
        if path != "/intents": return self._send(404, {"error": "not_found", "path": path})
        if self._pre(True):
            allowed = INTENTS if self.session and pilot.available() else DEFAULT_INTENTS
            kinds = [{"kind": k, "label": SPEC[k][0], "needs": SPEC[k][1], "argv": SPEC[k][2]} for k in allowed]
            self._send(200, {"kinds": kinds})
    def do_POST(self):
        pair = self.path == "/pair"
        if not self._pre(not pair): return
        if pair and not self._viewer():
            return self._send(403, {"error": "origin_denied"})
        if (pair or self.session) and self.headers.get_content_type() != "application/json":
            return self._send(415, {"error": "json_required"})
        route = self.path.split("?")[0]
        if not pair and route != "/intent" and route != "/pilot": return self._send(404, {"error": "not_found"})
        try: n = int(self.headers.get("Content-Length") or 0)
        except ValueError: n = 0
        if n <= 0 or n > MAXBODY: return self._send(400, {"error": "bad_body"})
        try: body = json.loads(self.rfile.read(n).decode("utf-8"), object_pairs_hook=pilot.unique)
        except (ValueError, RecursionError): return self._send(400, {"error": "bad_json"})
        if not isinstance(body, dict):
            return self._send(400, {"error": "bad_json"})
        if self.path.split("?")[0] == "/pilot":
            task_id = body.get("task_id")
            if (not self.session or not pilot.available() or not isinstance(task_id, str)
                    or not (pilot.TASK.fullmatch(task_id) or pilot.TASK_GEN.fullmatch(task_id))):
                return self._send(403, {"error": "invalid_pilot"})
            if body.get("detail") is True:  # D-249 M4: salt-okunur; yanit anahtarlari tam, ham saglayici verisi donmez
                if set(body) != {"task_id", "detail"} or not pilot.TASK_GEN.fullmatch(task_id):
                    return self._send(400, {"error": "bad_pilot"})
                try:
                    return self._send(200, pilot.detail(task_id))
                except pilot.ERRORS:
                    return self._send(503, {"error": "pilot_unavailable"})
            if body.get("review") is True:  # D-251: inceleme sonucu; cevap ve Kabul/Ret bundan bagimsiz
                if set(body) != {"task_id", "review"} or not pilot_review.kimlik(task_id):
                    return self._send(400, {"error": "bad_pilot"})
                try:
                    return self._send(200, pilot_review.sonuc(task_id))
                except pilot.ERRORS:
                    return self._send(503, {"error": "pilot_unavailable"})
            try:
                card, target, _ = pilot.lookup(task_id)
                ek = durdur.alanlar(card)
                return self._send(200 if card else 404, {"card": card, **(target or {}), **ek,
                    **({"calisma": durum.satirlar(card, target, ek.get("stop"))} if card and durum else {})})
            except pilot.ERRORS:
                return self._send(503, {"error": "pilot_unavailable"})
        if pair:
            session = self.pairing.redeem(body.get("ticket"))
            if not session:
                return self._send(401, {"error": "pairing_failed"})
            return self._send(200, {"session": session})
        try:
            result = run_intent(str(body.get("kind") or ""), body, self.deps, self.pairing, self.session)
        except pilot.ERRORS:
            if pilot.available():
                return self._send(503, {"error": "pilot_unavailable"})
            return self._send(500, {"error": "intent_failed"})
        except Exception:
            return self._send(500, {"error": "intent_failed"})
        self._send(*result)
    def do_OPTIONS(self):
        # D-135 KURAL-1: preflight govdesiz 204; ACAO'yu _send uretir (burada TEKRAR gonderilmez).
        if not self._pre(False):
            return
        self._send(204, None, {"Access-Control-Allow-Methods": "GET,POST,OPTIONS",
                               "Access-Control-Allow-Headers": "x-office-token, x-office-session, content-type",
                               "Access-Control-Max-Age": "600"})
    def _deny(self): self._send(405, {"error": "method_not_allowed", "method": self.command})
    do_PUT = do_DELETE = do_PATCH = _deny
def make_server(port=PORT, token=None, deps=None, store_key=None, revoke_path="auto"):
    cls = type("Ctl", (Handler,), {"token": TOKEN if token is None else token, "deps": deps or {}})
    cls.pairing = office_pairing.Pairing(cls.token, store_key=store_key, revoke_path=revoke_path)
    srv = ThreadingHTTPServer((HOST, port), cls); srv.daemon_threads = True; return srv
def _req(port, method, path, token=None, body=None, origin=None):
    c, h = http.client.HTTPConnection(HOST, port, timeout=10), {}
    if token is not None: h["X-Office-Token"] = token
    if origin is not None: h["Origin"] = origin
    raw = json.dumps(body).encode("utf-8") if body is not None else None
    if raw: h["Content-Type"] = "application/json"
    c.request(method, path, body=raw, headers=h); r = c.getresponse(); data = r.read(); c.close()
    try: return r.status, json.loads(data.decode("utf-8"))
    except ValueError: return r.status, None
def self_test():
    global TOKEN
    base, ok, seen = Path(tempfile.mkdtemp(prefix="d125_")).resolve(), [], []; sbase = Path(tempfile.mkdtemp(prefix=".d125s_", dir=str(ROOT))).resolve()
    old, oldtd = os.environ.get(stream.ENV), os.environ.get(TDIR_ENV); TOKEN = secrets.token_urlsafe(24)
    os.environ[stream.ENV], os.environ[TDIR_ENV] = str(sbase / "ev.jsonl"), str(base / "tokdir")
    def chk(n, c):
        ok.append((n, bool(c)))
        if not c: print("[FAIL-ERKEN] " + n, file=sys.stderr)  # CI stderr'i yakalanir; FAIL adi kaybolmaz
    gitlog = lambda repo: len([l for l in _sh(["git", "log", "--oneline"], 30, str(repo))["out"].splitlines() if l.strip()])
    def gate(allow):
        def run(argv, timeout=TIMEOUT, cwd=None):
            if "--check" in argv: return {"code": 0 if allow else 1, "timeout": False, "out": json.dumps({"allowed": allow, "reason": "allowed" if allow else "deny"})}
            return _sh(argv, timeout, cwd)
        return run
    def mkrepo():
        repo = base / "repo"; repo.mkdir()
        for a in (["git", "init", "-q"], ["git", "config", "user.email", "d125@local"], ["git", "config", "user.name", "d125"]): _sh(a, 30, str(repo))
        (repo / "seed.txt").write_text("seed\n", encoding="utf-8")
        _sh(["git", "add", "-A"], 30, str(repo)); _sh(["git", "commit", "-q", "-m", "seed"], 30, str(repo))
        return repo
    srv = make_server(0); th = threading.Thread(target=srv.serve_forever, daemon=True); th.start()
    port = srv.server_address[1]; post = lambda b, t=TOKEN: _req(port, "POST", "/intent", t, b)
    try:
        for name, args, want, why in (
                ("C1 tokensuz POST -> 401", ({"kind": "status", "decision_id": "D-125"}, None), 401, "unauthorized"), ("C2 yanlis token -> 401", ({"kind": "status", "decision_id": "D-125"}, "yanlis"), 401, "unauthorized"),
                ("C3 allowlist disi kind -> 400", ({"kind": "shell", "decision_id": "D-125"},), 400, "kind_not_allowed"), ("C4 decision_id regex disi -> 400", ({"kind": "status", "decision_id": "D-12"},), 400, "bad_decision_id"),
                ("C22 ascii-disi token -> 401 (handler cokmez)", ({"kind": "status", "decision_id": "D-125"}, "tokenç"), 401, "unauthorized")):
            s, b = post(*args); seen.append(b); chk(name, s == want and b["error"] == why)
        s, b = _req(port, "GET", "/health", None, None, "http://evil.example"); seen.append(b)
        chk("C10 yanlis Origin -> 403", s == 403 and b["error"] == "origin_denied")
        s, b = _req(port, "GET", "/intents", TOKEN, None, ORIGIN); seen.append(b)
        ks = (b or {}).get("kinds", [])
        chk("C11 /intents semasi standart 9 kind", s == 200 and tuple(x["kind"] for x in ks) == DEFAULT_INTENTS and len(ks) == 9 and all(set(x) == {"kind", "label", "needs", "argv"} for x in ks))
        s, b = post({"kind": "commit", "decision_id": "D-125", "message": "; rm -rf /"}); seen.append(b)
        chk("C12 argv injection -> 400", s == 400 and b["error"] == "bad_message")
        repo = mkrepo(); n0 = gitlog(repo); (repo / "x.txt").write_text("x\n", encoding="utf-8")
        s, b = run_intent("commit", {"decision_id": "D-125", "message": "deny"}, {"run": gate(False), "cwd": str(repo)}); seen.append(b)
        chk("C5 gate DENY -> commit YOK (git log degismedi)", s == 200 and b.get("denied") is True and gitlog(repo) == n0)
        s, b = run_intent("commit", {"decision_id": "D-125", "message": "allow"}, {"run": gate(True), "cwd": str(repo), "files": ["x.txt"], "log": str(repo / "DECISION_LOG.md")}); seen.append(b)
        chk("C6 gate ALLOW -> commit kosuldu (git log +1)", s == 200 and b.get("denied") is False and gitlog(repo) == n0 + 1)
        for d in ("a", "b"): run_intent("emit", {"decision_id": "D-125", "task_id": "T1", "role": "BUILDER", "action": "x", "status": "OK", "detail": d})
        seqs = [e.seq for e in stream.read_events()]
        chk("C7 emit -> journal seq monoton artar", len(seqs) >= 2 and seqs == sorted(seqs) and len(set(seqs)) == len(seqs))
        s, b = run_intent("status", {"decision_id": "D-125"}); seen.append(b)
        chk("C8 status -> tail doner", s == 200 and b["exit"] == 0 and "STATE" in b["tail"])
        s, b = run_intent("status", {"decision_id": "D-125"}, {"run": lambda a, t=TIMEOUT, c=None: {"code": -9, "out": "TIMEOUT", "timeout": True}}); seen.append(b)
        chk("C9 timeout simulasyonu (mock) -> 504", s == 504 and b["error"] == "timeout")
        jp = sbase / "ev.jsonl"
        chk("C13 token response/journal'da YOK", TOKEN not in json.dumps(seen, ensure_ascii=False) and TOKEN not in (jp.read_text(encoding="utf-8") if jp.exists() else ""))
        cnt = {"n": 0}
        def count_run(argv, timeout=TIMEOUT, cwd=None):
            cnt["n"] += 1; ck = "--check" in argv
            return {"code": 0, "timeout": False, "out": json.dumps({"allowed": True, "reason": "ok"}) if ck else "mock-ok"}
        for name, txt, cfm, want, cond in (
                ("C17 chat bilinmeyen -> clarify, ic niyet KOSULMADI", "zigo zaga anlasilmaz", None, 0, lambda b: "clarify" in b), ("C18 chat WRITE confirm'suz -> needs_confirm, ic niyet KOSULMADI", "D-125 gate", None, 0, lambda b: b.get("needs_confirm") is True),
                ("C19 chat WRITE confirm=true -> ic niyet kosuldu", "D-125 gate", True, 1, lambda b: b.get("chat") is True), ("C20 chat READ confirm'suz -> aninda kosuldu, needs_confirm YOK", "durum", None, 1, lambda b: b.get("chat") is True and not b.get("needs_confirm"))):
            cnt["n"] = 0; body = {"decision_id": "D-125", "text": txt}
            if cfm is not None: body["confirm"] = cfm
            s, b = run_intent("chat", body, {"run": count_run, "cwd": str(repo)}); seen.append(b)
            chk(name, s == 200 and cond(b) and (cnt["n"] == 0 if want == 0 else cnt["n"] > 0))
        s, b = post({"kind": "chat", "decision_id": "D-125", "text": "x" * 500}); seen.append(b)
        chk("C21 chat uzun metin -> 400 bad_text", s == 400 and b["error"] == "bad_text")
        tp, got = token_path(), []
        absent = open_office(got.append) == 2 and not got and not tp.exists()
        opened = _persist(TOKEN) and open_office(got.append) == 0
        chk("C15 private launch", absent and opened and len(got) == 1 and TOKEN not in got[0])
        if opened:
            payload = {"ticket": got[0].split("#pair=")[1]}
            chk("C34 pairing origin", _req(port, "POST", "/pair", body=payload)[0] == 403)
            code, result = _req(port, "POST", "/pair", body=payload, origin=ORIGIN)
            chk("C35 exchange", code == 200 and TOKEN not in str(result))
            chk("C36 consumed", _req(port, "POST", "/pair", body=payload, origin=ORIGIN)[0] == 401)

            def paired(data, origin=ORIGIN, host=None):
                conn = http.client.HTTPConnection(HOST, port, timeout=10)
                headers = {"Origin": origin, "Content-Type": "application/json", "X-Office-Session": result["session"]}
                if host:
                    headers["Host"] = host
                conn.request("POST", "/intent", json.dumps(data), headers)
                response = conn.getresponse()
                assert response.getheader("Cache-Control") == "no-store"
                answer = response.status, json.loads(response.read())
                conn.close()
                return answer

            def ppilot(data):
                c = http.client.HTTPConnection(HOST, port, timeout=10)
                c.request("POST", "/pilot", json.dumps(data), {"Origin": ORIGIN, "Content-Type": "application/json", "X-Office-Session": result["session"]}); r = c.getresponse(); out = (r.status, json.loads(r.read())); c.close(); return out
            pil = Path(tempfile.mkdtemp(dir=str(stream.ROOT), prefix=".d209-")); ev = os.environ.get(stream.ENV); os.environ[stream.ENV] = str(pil / "pilot.jsonl"); sy = os.environ.pop("AGENT_OS_PILOT_SYNC", None)
            try:
                rr = dict((t, ppilot({"task_id": t})) for t in ("GEN-AB12", "x y!", "D205-AB12"))
                _rm = pilot.remote_master_sha; pilot.remote_master_sha = lambda *a, **k: "0" * 40
                try: pilot.submit_general("GEN-C63AA", "c63 olcum metni", 1, fetch=lambda b: (_ for _ in ()).throw(PermissionError("api_unavailable")))
                finally: pilot.remote_master_sha = _rm
                r63, r63x = ppilot({"task_id": "GEN-C63AA"}), ppilot({"task_id": "GEN-ZZZ99"})
            finally:
                os.environ[stream.ENV] = ev; shutil.rmtree(pil, ignore_errors=True)
                if sy is not None: os.environ["AGENT_OS_PILOT_SYNC"] = sy
            chk("C62 /pilot bicim denetimi: GEN- ve D205- kabul (durum 200/404), bozuk kimlik red | olcum GEN=%s D205=%s bozuk=%s" % (rr["GEN-AB12"], rr["D205-AB12"], rr["x y!"]),
                rr["GEN-AB12"][0] in (200, 404) and rr["D205-AB12"][0] in (200, 404) and rr["x y!"][1].get("error") == "invalid_pilot")
            c63k = r63[1].get("card") or {}
            chk("C63 gercek GEN- kart sorgusu: 200+dolu kart (serit markeri, sha256 rapor), bilinmeyen 404",
                r63[0] == 200 and c63k.get("task_id") == "GEN-C63AA" and c63k.get("server") == pilot.GENEL_SERIT and re.fullmatch("[0-9a-f]{64}", c63k.get("report") or "") is not None and r63x[0] == 404)
            chk("C37 origin", paired({"kind": "status"}, "null")[0] == 403)
            chk("C38 status no id", paired({"kind": "status"})[1].get("exit") == 0)
            chk("C39 invalid id", paired({"kind": "health", "decision_id": "abc"})[0] == 400)
            chk("C40 write no id", paired({"kind": "emit"})[0] == 400)
            intent = {"kind": "emit", "task_id": "A", "decision_id": "D-208"}; prompt = paired(intent)[1]
            chk("C41 confirmation", prompt.get("needs_confirm") is True)
            chk("C42 changed task", paired(dict(intent, task_id="B", confirm=True, approval=prompt["approval"]))[0] == 409)
            chk("C43 session Host", paired({"kind": "status"}, host="localhost")[0] == 403)
            for change in ({"decision_id": "D-205"}, {"kind": "verify"}, {"kind": "status"}):
                proof = paired(intent)[1]["approval"]; changed = dict(intent, confirm=True, approval=proof, **change)
                chk("C44 changed " + next(iter(change)), paired(changed)[0] == 409)
            action = dict(intent, role="BUILDER", action="test", status="OK"); proof = paired(action)[1]["approval"]
            confirmed = dict(action, confirm=True, approval=proof)
            chk("C45 confirmed once", paired(confirmed)[1].get("exit") == 0 and paired(confirmed)[0] == 409)
            chat = dict(intent, kind="chat", text="D-208 gate")
            chk("C46 chat requires approval", paired(chat)[1].get("needs_confirm") is True)
            chk("C47 chat mismatch", paired(dict(chat, decision_id="D-205"))[0] == 400)
            wrong = dict(chat, text="gate", decision_id="D-205")
            chk("C48 chat edited decision", paired(wrong)[0] == 400)
            proof = paired(chat)[1]["approval"]; stream.emit("D-205", "A", "BUILDER", "updated")
            chk("C49 chat task reassigned", paired(dict(chat, confirm=True, approval=proof))[0] == 400)
            explicit = paired(dict(chat, task_id="", decision_id="D-205"))[1]
            chk("C50 chat explicit decision", explicit.get("needs_confirm") and explicit.get("decision_id") == "D-208")
        import unittest.mock as _um
        g = globals(); orig_nt = g["_is_nt"]; g["_is_nt"] = lambda: False  # posix simulasyonu (seam)
        try:
            with _um.patch("subprocess.run") as mr:
                _persist("T" * 10)
            chk("C22 posix simulasyonu: Windows ACL yardimcisi hic cagrilmaz (chmod 600 POSIX'te yeterli; bit yoksayan fs fail-closed)", mr.call_count == 0)
        finally:
            g["_is_nt"] = orig_nt
        chk("C23 _ps() her zaman string doner (pwsh fallback dahil)", isinstance(_ps(), str) and len(_ps()) > 0)
        os.umask(0o022); tp2 = token_path()
        if tp2.exists(): tp2.unlink()
        r24 = _persist("S" * 10); m1 = stat.S_IMODE(os.stat(tp2).st_mode) if tp2.exists() else -1
        if tp2.exists(): os.chmod(tp2, 0o644)
        r25 = _persist("S" * 10); m2 = stat.S_IMODE(os.stat(tp2).st_mode) if tp2.exists() else -1; m_ok = (tp2.exists() and tp2.read_text() == "S" * 10) if os.name == "nt" else (m1 == m2 == 0o600)
        chk("C24/C25 persist=True + control.token mevcut; yeni dosya 0600 atomik + 0644->0600 daraltilir (nt: yazim tamamlanir)", r24 and r25 and m_ok)
        hedef = os.path.join(base, "hedef.txt"); open(hedef, "w").write("dokunma"); (tp2.exists() or tp2.is_symlink()) and tp2.unlink()
        os.symlink(hedef, tp2); _persist("Z" * 10)
        chk("C26 symlink token yolu yazilmaz; hedef dosya degismez", open(hedef).read() == "dokunma" and tp2.is_symlink())
        tp2.unlink(); tp2.write_text("eski", encoding="utf-8")
        if os.name == "nt":
            def yazim_hata(yol, veri):
                with open(yol, "w", encoding="utf-8") as f: f.write(veri[:2])
                return False
            ow2 = globals()["_win_acl_write"]; globals()["_win_acl_write"] = yazim_hata
            try: r27 = _persist("YENI" * 3)
            finally: globals()["_win_acl_write"] = ow2
        else:
            with _um.patch.object(os, "fsync", side_effect=OSError("simule yazim hatasi")): r27 = _persist("YENI" * 3)
        chk("C27 yazim hatasi fail-closed: False doner, eski icerik KORUNUR, gecici kalinti yok (atomik temp+rename)",
            r27 is False and tp2.read_text() == "eski" and not [x for x in os.listdir(os.path.dirname(str(tp2))) if ".tmp." in x])
        chk("C28 basarili yazim True doner (basari/basarisizlik cagirana AKTARILIR)", _persist("K" * 8) is True)
        g3 = globals(); on3 = g3["_is_nt"]; g3["_is_nt"] = lambda: True  # nt sim: ACL reddi -> False + token yolu yazilmaz
        try:
            with _um.patch("subprocess.run") as mrun:
                mrun.return_value = type("R", (), {"returncode": 1})()
                tp2.unlink(); r30 = _persist("I" * 8)
        finally: g3["_is_nt"] = on3
        chk("C30 ACL reddi fail-closed: False doner, guvensiz token birakilmaz", r30 is False and not tp2.exists())
        blok = Path(base) / "degil-dizin"; blok.write_text("x", encoding="utf-8")
        import socket; sk = socket.socket(); sk.bind((HOST, 0)); acik = sk.getsockname()[1]; sk.close()
        cp = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--serve", "--port", str(acik)], capture_output=True, text=True, timeout=10, env=dict(os.environ, **{TDIR_ENV: str(blok)}))
        try: socket.create_connection((HOST, acik), 0.2).close(); dinliyor = True
        except OSError: dinliyor = False
        chk("C29 persist-False davranissal: exit1 + port dinlenmiyor + servis BASLATILMADI", cp.returncode == 1 and not dinliyor and "BASLATILMADI" in cp.stderr and "control: http" not in cp.stdout)
        kayit = []
        def yaz_izle(yol, veri):
            kayit.append(("write", len(veri), veri == "Q" * 12)); open(yol, "w", encoding="utf-8").write(veri); return True
        def dog_red(yol):
            kayit.append(("verify", os.path.getsize(yol))); return False
        ow, ov, on4 = globals()["_win_acl_write"], globals()["_win_acl_verify"], globals()["_is_nt"]
        globals()["_win_acl_write"], globals()["_win_acl_verify"], globals()["_is_nt"] = yaz_izle, dog_red, lambda: True
        try: r31 = _persist("Q" * 12)
        finally: globals()["_win_acl_write"], globals()["_win_acl_verify"], globals()["_is_nt"] = ow, ov, on4
        chk("C31 Windows yazim tek akista token alir; yazim-sonrasi ACL reddi fail-closed",
            r31 is False and kayit == [("write", 12, True), ("verify", 12)] and not tp2.exists() and not [x for x in os.listdir(os.path.dirname(str(tp2))) if ".tmp." in x])
        with _um.patch("subprocess.run") as m32:
            m32.return_value = type("R", (), {"returncode": 0})(); ok32 = _win_acl_write(str(tp2) + ".statik", "STATIC")
        argv32, kw32 = m32.call_args[0][0], m32.call_args[1]; ps32 = base64.b64decode(argv32[-1]).decode("utf-16le")
        ia, iw = ps32.find("$fs.GetAccessControl()"), ps32.find("$fs.Write(")
        chk("C32 ayni-handle sozlesmesi: GetAccessControl Write'dan once, token stdin'de, script'te yok",
            ok32 and kw32.get("input") == "STATIC" and "STATIC" not in ps32 and ia >= 0 and iw > ia and "$fs.Flush($true)" in ps32)
        r33 = _persist("F" * 8)
        chk("C33 nihai token izinleri: Windows DACL protected-owner FullControl (posix: NOT_RUN; 0600 C24'te)", r33 is True and (os.name != "nt" or _win_acl_verify(str(tp2))))
        # D-238 kabul testleri: rehberlik + dondurulmus degerler + istemci uyumu
        st34, b34 = post({"kind": "shell", "decision_id": "D-125"})
        chk("C54 bilinen hata yaniti next_step+hint iceriyor; HTTP kodu ve error degeri korunuyor",
            st34 == 400 and b34.get("error") == "kind_not_allowed" and b34.get("next_step") == "intent_kind_unlisted" and isinstance(b34.get("hint"), str))
        st35, b35 = _req(port, "POST", "/intent", "yanlis-token", {"kind": "status", "decision_id": "D-125"})
        chk("C55 yeni istemci dogru adimi anliyor: pairing/unauthorized yanitinda token yonlendirmesi okunuyor",
            st35 == 401 and b35.get("error") == "unauthorized" and b35.get("next_step") == "token_gerekli")
        yasak40 = ("yeniden", "tekrar", "gonder", "onayla", "retry", "bastan baslat", "temizle", "yazin"); tum40 = list(ERROR_GUIDANCE.values()) + [GIT_STEP_GUIDANCE]
        chk("C56 next_step+hint yalniz yonlendirme: hicbir metin otomatik yeniden-deneme/yazma/onay cagrisi icermiyor", not any(y in m.lower() for n, h in tum40 for m in (n, h) for y in yasak40))
        chk("C57 hint hassas icermez: token degeri, kimlik-modeli/eslestirme ayrintisi veya ic yol sizintisi yok",
            not any((TOKEN and TOKEN in h) or ".token" in h or "C:\\" in h or "/home/" in h or "eslesmis" in h or "oturum dusmus" in h or "kontrol token" in h for _, h in tum40))
        g42 = _guide({"error": "git_add_failed", "tail": "x"})
        chk("C58 dinamik git_*_failed rehberligi: git_step_failed + govde korunuyor", g42.get("next_step") == "git_step_failed" and g42.get("error") == "git_add_failed" and g42.get("tail") == "x")
        chk("C59 bilinmeyen error dokunulmaz: tablo disi deger ciplak kalir (fail-closed degismez)", _guide({"error": "tabloda_olmayan"}) == {"error": "tabloda_olmayan"})
        chk("C60 basari yanitina dokunulmaz: error'suz govde bayt-ayni gecer", _guide({"kind": "status", "rows": []}) == {"kind": "status", "rows": []})
        donmus45 = {"unauthorized", "pairing_failed", "not_found", "method_not_allowed", "json_required", "bad_body", "bad_json", "bad_message", "message_contains_secret", "bad_text", "reserved_pilot_task", "bad_task_id", "bad_action", "bad_role", "bad_status", "bad_detail", "module_not_allowed", "isolated_session_required", "invalid_pilot", "origin_denied", "closure_conflict", "approval_expired", "pilot_busy", "task_text_conflict", "pilot_unavailable", "intent_failed", "timeout", "kind_not_allowed", "bad_decision_id", "bad_pilot", "decision_mismatch"}
        ham45 = (ROOT / "tools" / "office_control.py").read_text(encoding="utf-8"); tbl45 = ham45[ham45.index("ERROR_GUIDANCE = {"):ham45.index("GIT_STEP_GUIDANCE")]
        kaynak45 = "\n".join(s for s in ham45.replace(tbl45, "").splitlines() if "donmus45" not in s)
        import re as re45
        lit45 = (set(re45.findall(r"[\'\"]error[\'\"]:\s*[\'\"]([a-z_]+)[\'\"]", kaynak45))
                 | set(re45.findall(r'reject\("([a-z_]+)"\)', kaynak45))
                 | set(re45.findall(r'"(bad_[a-z]+|reserved_[a-z_]+|kind_not_allowed|decision_mismatch)"', kaynak45)))
        lit45 = {x for x in lit45 if not (x.startswith("git_") and x.endswith("_failed"))} - {"tabloda_olmayan"}
        chk("C61 sabit error degerleri donmus: tam-dosya taramasi 30 envanterle birebir (dinamik git_ ailesi ve test verileri haric; AST-degil-regex sinirlamasi beyanli)", lit45 == donmus45)
        chk("C16 token dosyasi repo kokunde DEGIL", ROOT not in tp.parents and ROOT != tp.parent and str(tp).startswith(str(base)))
    finally:
        srv.shutdown(); srv.server_close(); th.join(5)
        os.environ.pop(stream.ENV, None)
        if old is not None: os.environ[stream.ENV] = old
        if oldtd is not None: os.environ[TDIR_ENV] = oldtd
        else: os.environ.pop(TDIR_ENV, None)
        shutil.rmtree(base, ignore_errors=True); shutil.rmtree(sbase, ignore_errors=True)
    ok.append(("C14 tum testler gecti (--self-test exit 0)", all(p for _, p in ok)))
    for name, passed in ok: print(("[OK]  " if passed else "[FAIL] ") + name)
    return 0 if all(p for _, p in ok) else 1
def main(argv):
    global TOKEN
    if "--self-test" in argv: return self_test()
    if argv == ["--open-office"] and _is_nt(): return open_office(os.startfile)
    if "--serve" not in argv: print("kullanim: python tools/office_control.py --serve [--port 8767] | --open-office | --self-test"); return 2
    TOKEN = secrets.token_urlsafe(24); port = int(argv[argv.index("--port") + 1]) if "--port" in argv else PORT
    if not _persist(TOKEN):  # token guvenli yazilamadiysa servis BASLATILMAZ — dogrulanmamis guvenlikle calismak yasak
        print("HATA: token dosyasi guvenli yazilamadi — servis BASLATILMADI (fail-closed)", file=sys.stderr); return 1
    srv = make_server(port, store_key=office_pairing.load_store_key(office_pairing.store_key_path(), _persist, _private_file))
    print("control: http://%s:%d" % (HOST, srv.server_address[1]))
    try: import office_pilot_kurtarma; office_pilot_kurtarma.baslat()  # D-252: yalniz main(); testlerin make_server'i baslatmaz
    except Exception: print("pilot kurtarma: bekci baslatilamadi", file=sys.stderr)  # servis yine acilir
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
    finally: srv.server_close()
    return 0
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
# [CAPABILITY_GAP: single_machine_trust] Tek makine ve tek operator. UI polling.

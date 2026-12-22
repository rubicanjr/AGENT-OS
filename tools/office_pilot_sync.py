"""D-227: pilot journal git tasimasi (pilot-state dali). Merge YOK — cakismada yeniden-hesapla.

Tum git islemleri plumbing ile object store'da: calisma agaci ve index HIC kullanilmaz.
Yalniz AGENT_OS_PILOT_SYNC=1 iken aktif; degilse her cagri no-op (geriye uyumlu)."""
import os
import re
import subprocess
from pathlib import Path

import office_stream as stream

BRANCH = "pilot-state"
JOURNAL = "pilot.jsonl"
TIMEOUT = 20
ERRORS = (OSError, subprocess.SubprocessError, ValueError, TypeError)


def enabled():
    return os.environ.get("AGENT_OS_PILOT_SYNC") == "1"


def repo():
    return os.environ.get("AGENT_OS_PILOT_SYNC_REPO") or str(stream.ROOT)


def git(*args, cwd=None):
    result = subprocess.run(["git"] + list(args), capture_output=True, timeout=TIMEOUT,
                            cwd=cwd or repo())
    return result.returncode, (result.stdout or b"").decode("utf8", "replace").strip()


def require(ok):
    if not ok:
        raise ValueError("pilot_sync")


def sha_valid(value):
    return isinstance(value, str) and re.fullmatch("[a-f0-9]{40}", value)


def remote_tip():
    code, out = git("fetch", "origin", BRANCH)
    if code != 0:
        return None
    code, out = git("rev-parse", "FETCH_HEAD")
    return out if code == 0 and sha_valid(out) else None


def read_remote(tip):
    """remote pilot.jsonl icerigi; dal ya da dosya yoksa None. Degismezse bayt."""
    if not tip:
        return None
    code, out = git("cat-file", "-t", tip + ":" + JOURNAL)
    if code != 0 or out != "blob":
        return None
    result = subprocess.run(["git", "show", tip + ":" + JOURNAL], capture_output=True,
                            timeout=TIMEOUT, cwd=repo())
    require(result.returncode == 0)
    return result.stdout


def atomic_write(path, data):
    tmp = path.parent / (path.name + ".sync-tmp")
    with tmp.open("wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)


def pull(path):
    """Kilitli bolge girisinde: remote icerik yerel dosyaya iner. Degisim yoksa dokunma."""
    if not enabled():
        return
    tip = remote_tip()
    if not tip:
        return
    data = read_remote(tip)
    if data is None:
        return
    current = path.read_bytes() if path.exists() else b""
    if current == data:
        return
    if not data.startswith(current):
        # Geri-almis ya da sapmis remote'u sessizce benimseme: zincir belirsiz — operator karari.
        raise ValueError("sync_pull_diverged")
    if not path.exists():
        atomic_write(path, data)  # dosya yokken acik handle da yok — replace guvenli
        return
    # Ileri-uzanti yerinde eklenir: inode korunur, acik handle/flock gecerli kalir.
    # Crash ortasi kesik son satir scan'de fail-closed yakalanir (bilincli odun).
    with path.open("ab") as handle:
        handle.write(data[len(current):])
        handle.flush()
        os.fsync(handle.fileno())


def dispatch():
    """D-232: basarili Windows push'u sonrasi bulut toplayiciyi aninda baslat (workflow_dispatch).
    Dispatch her zaman DEFAULT daldaki workflow tanimini kosar — pilot-state agaci yurutme
    uzerinde hicbir etkiye sahip degil. Best-effort: gh yok/auth'suz/hata -> sessiz gec;
    taban garanti saatlik watchdog cron. GHA icinde KAPALI: bulut kendi yazimini tetiklemez
    (kendini besleyen kuyruk yok); zincir devami cloud chain() ile yapilir."""
    if os.environ.get("GITHUB_ACTIONS") == "true" or not enabled():
        return
    try:
        subprocess.Popen(["gh", "workflow", "run", "pilot_collect.yml", "--ref", "master"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=repo())
    except Exception:  # best-effort: hicbir hata basarili push'u golgeleyemez
        pass


def push(path):
    """Kilitli bolge icinde: yerel dosyayi remote'a yaz. Merge YOK:
    red (non-FF) -> retry'de remote ustune yeniden kur; nihai basarisizlikta False.
    Donus: True=pushlandi, False=red/ulasim hatasi (cagiran fail-closed geri alir)."""
    if not enabled():
        return True
    data = path.read_bytes()
    for _ in range(3):
        tip = remote_tip()
        remote_data = read_remote(tip)
        if remote_data == data:
            return True  # yakinsadi: baska yazar ayni kaydi zaten yazmis
        if remote_data is not None and not data.startswith(remote_data):
            return False  # yerel icerik remote devami degil — merge YOK, red (fail-closed)
        proc = subprocess.run(["git", "hash-object", "-w", "--stdin"], input=data,
                              capture_output=True, timeout=TIMEOUT, cwd=repo())
        require(proc.returncode == 0)
        blob = proc.stdout.decode().strip()
        require(sha_valid(blob))
        proc = subprocess.run(["git", "mktree"], input=f"100644 blob {blob}\t{JOURNAL}\n".encode(),
                              capture_output=True, timeout=TIMEOUT, cwd=repo())
        require(proc.returncode == 0)
        tree = proc.stdout.decode().strip()
        require(sha_valid(tree))
        argv = ["git", "commit-tree", tree, "-m", "pilot journal"]
        if tip:
            argv += ["-p", tip]
        env = dict(os.environ, GIT_AUTHOR_NAME="pilot-sync", GIT_AUTHOR_EMAIL="pilot-sync@localhost",
                   GIT_COMMITTER_NAME="pilot-sync", GIT_COMMITTER_EMAIL="pilot-sync@localhost")
        proc = subprocess.run(argv, input=b"", capture_output=True, timeout=TIMEOUT,
                              cwd=repo(), env=env)
        require(proc.returncode == 0)
        commit = proc.stdout.decode().strip()
        require(sha_valid(commit))
        proc = subprocess.run(["git", "push", "origin", commit + ":refs/heads/" + BRANCH],
                              capture_output=True, timeout=TIMEOUT, cwd=repo())
        if proc.returncode == 0:
            dispatch()
            return True
    return False

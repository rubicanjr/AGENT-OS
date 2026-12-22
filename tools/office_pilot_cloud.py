"""D-227/D-232: bulut toplayici. D-232: push-tetikli uzun-poll dongusu — aktif kart kaldikca
INTERVAL'da bir yeniden tarar, BUDGET dolunca sessiz cikar (devamlilik sonraki tetikten).
Aktif kart yoksa saniyede cikar (maliyet ~0). Gecici saglayici hatalarinda SESSIZ cikar
(sonraki cron tekrar dener); kart harcamak yalniz gercek terminal durumlarda."""
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


CHAIN_MAX = 6  # ~4 saat kesintisiz kapsama; otesi watchdog cron sorumlulugu


def chain(active_count, depth=0):
    """D-232: butce dolup hala aktif kart varken halef run dispatch'i — zincir kesintisiz devam eder.
    Best-effort: hicbir hata kosusu bozmaz (watchdog cron taban olarak kalir). Tetik
    workflow_dispatch oldugu icin workflow tanimi HER ZAMAN master'dan alinir."""
    if (not active_count or depth >= CHAIN_MAX
            or os.environ.get("GITHUB_ACTIONS") != "true" or not os.environ.get("GH_TOKEN")):
        return
    try:
        proc = subprocess.run(["gh", "workflow", "run", "pilot_collect.yml", "--ref", "master",
                               "-f", "depth=" + str(depth + 1)],
                              capture_output=True, timeout=30)
        if proc.returncode != 0:
            print("pilot-cloud: halef dispatch reddedildi — watchdog cron devralir", file=sys.stderr)
    except (OSError, ValueError, subprocess.SubprocessError):
        print("pilot-cloud: halef dispatch ateslenemedi — watchdog cron devralir", file=sys.stderr)


def main():
    if os.environ.get("AGENT_OS_PILOT_SYNC") != "1":
        return 0  # kurulu degil — bosta uyanis bedava
    # Yapilandirma hatasi sessiz YESIL uretmesin: acik FAIL (gonderen cron'a alarm).
    org = os.environ.get("DEVIN_ORG_ID", "")
    if not re.fullmatch(r"org-[a-f0-9]{32}", org) or not os.environ.get("DEVIN_API_KEY"):
        print("pilot-cloud: DEVIN_ORG_ID/DEVIN_API_KEY eksik ya da bozuk", file=sys.stderr)
        return 2
    if os.environ.get("AGENT_OS_PILOT_QUOTA_ONLY") != "confirmed":
        print("pilot-cloud: AGENT_OS_PILOT_QUOTA_ONLY confirmed degil", file=sys.stderr)
        return 2
    if "AGENT_OS_OFFICE_STREAM" not in os.environ:
        journal = ROOT / ".d209-pilot" / "pilot.jsonl"
        journal.parent.mkdir(exist_ok=True)
        os.environ["AGENT_OS_OFFICE_STREAM"] = str(journal)
    sys.path.insert(0, str(ROOT / "tools"))
    import office_pilot as pilot

    pilot.allow_lenient_close()  # D-229: GHA'da closure receipt'leri yok; yapisal dogrulama yeterli
    # D-232: uzun-poll dongusu. Aktif IN_PROGRESS/pending kart kaldikca INTERVAL'da bir yeniden tara;
    # her turda locked() yeniden acilir — sync pull yeni submission/kapanislari dogal yakalar.
    # BUDGET dolunca sessiz cik: devamlilik sonraki push/watchdog tetikten, butce asimi hata degil.
    try:
        budget = int(os.environ.get("PILOT_COLLECT_BUDGET", "2400"))
        interval = int(os.environ.get("PILOT_COLLECT_INTERVAL", "60"))
    except ValueError:
        print("pilot-cloud: PILOT_COLLECT_BUDGET/INTERVAL sayisal degil", file=sys.stderr)
        return 2
    if not 1 <= interval <= 600 or not 0 < budget <= 2400:
        print("pilot-cloud: PILOT_COLLECT_BUDGET/INTERVAL sinir disi", file=sys.stderr)
        return 2
    try:
        depth = int(os.environ.get("PILOT_CHAIN_DEPTH", "0"))
    except ValueError:
        depth = 0
    deadline = time.monotonic() + budget
    errors = 0
    while True:
        with pilot.locked(create=True) as (handle, (cards, _, _)):
            active = [c for c in cards.values()
                      if c["state"] == "IN_PROGRESS" and c["verification"] == "pending"]
        if not active:
            return 3 if errors else 0
        errors = 0
        for card in active:
            try:
                data = pilot.api(session=card["session_id"])
            except pilot.ERRORS:
                errors += 1
                continue  # gecici hata: kart yakma, sonraki tur dener
            try:
                pilot.evaluate(dict(card), data)
            except pilot.ERRORS:
                errors += 1
                continue  # scan/transition ihlali fail-closed: yazma, sonraki tur yeniden degerlendirir
        if errors:
            print(f"pilot-cloud: {errors}/{len(active)} kart degerlendirilemedi", file=sys.stderr)
        if time.monotonic() + interval > deadline:
            print(f"pilot-cloud: butce doldu, {len(active)} kart hala aktif — sonraki tetik devam eder", file=sys.stderr)
            # Cikis kodu SON DEGERLENDIRME turunu yansitir: kalici hata her turda hata uretir, boylece
            # sessiz yesile gizlenemez (N-1); gecici hata sonraki turda iyilesirse yesil — dogru monitor semantigi.
            if not errors:
                chain(len(active), depth)
            return 3 if errors else 0
        time.sleep(interval)


if __name__ == "__main__":
    sys.exit(main())

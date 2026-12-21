"""D-227: bulut tek-gecis toplayici. GHA cron'da kosar; dongu YOK — tekrar cron'a ait.
Aktif kart yoksa saniyede cikar (maliyet ~0). Gecici saglayici hatalarinda SESSIZ cikar
(sonraki cron tekrar dener); kart harcamak yalniz gercek terminal durumlarda."""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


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
    with pilot.locked(create=True) as (handle, (cards, _, _)):
        active = [c for c in cards.values()
                  if c["state"] == "IN_PROGRESS" and c["verification"] == "pending"]
    if not active:
        return 0
    errors = 0
    for card in active:
        try:
            data = pilot.api(session=card["session_id"])
        except pilot.ERRORS:
            errors += 1
            continue  # gecici hata: kart yakma, sonraki cron dener
        try:
            pilot.evaluate(dict(card), data)
        except pilot.ERRORS:
            errors += 1
            continue  # scan/transition ihlali fail-closed: yazma, sonraki cron yeniden degerlendirir
    if errors:
        print(f"pilot-cloud: {errors}/{len(active)} kart degerlendirilemedi", file=sys.stderr)
    # Hic hata yoksa sessiz yesil. Hata varsa acik FAIL: kalici kismi hata (bozuk kart)
    # sonsuza dek sessiz KALAMAZ; gecici hata sonraki cron'da yesile doner (N-1).
    return 3 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

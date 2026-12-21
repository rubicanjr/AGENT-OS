"""D-227: bulut tek-gecis toplayici. GHA cron'da kosar; dongu YOK — tekrar cron'a ait.
Aktif kart yoksa saniyede cikar (maliyet ~0). Gecici saglayici hatalarinda SESSIZ cikar
(sonraki cron tekrar dener); kart harcamak yalniz gercek terminal durumlarda."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    if os.environ.get("AGENT_OS_PILOT_SYNC") != "1":
        return 0  # kurulu degil — bosta uyanis bedava
    if "AGENT_OS_OFFICE_STREAM" not in os.environ:
        journal = ROOT / ".d209-pilot" / "pilot.jsonl"
        journal.parent.mkdir(exist_ok=True)
        os.environ["AGENT_OS_OFFICE_STREAM"] = str(journal)
    sys.path.insert(0, str(ROOT / "tools"))
    import office_pilot as pilot

    with pilot.locked(create=True) as (handle, (cards, _, _)):
        active = [c for c in cards.values()
                  if c["state"] == "IN_PROGRESS" and c["verification"] == "pending"]
    if not active:
        return 0
    for card in active:
        try:
            data = pilot.api(session=card["session_id"])
        except pilot.ERRORS:
            continue  # gecici hata: kart yakma, sonraki cron dener
        try:
            pilot.evaluate(dict(card), data)
        except pilot.ERRORS:
            continue  # scan/transition ihlali fail-closed: yazma, sonraki cron yeniden degerlendirir
    return 0


if __name__ == "__main__":
    sys.exit(main())

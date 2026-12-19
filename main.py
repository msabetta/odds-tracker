"""Entry point: recupera le quote di tutti i campionati di calcio attivi e salva gli snapshot."""
import logging
import time

from src.odds_client import OddsClient
from src.snapshots import SnapshotStore
from src.config import DB_PATH, MIN_CREDITS, PAUSE_SECONDS

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger("odds-tracker")


def main() -> None:
    client = OddsClient()
    store = SnapshotStore(DB_PATH)

    try:
        sports = client.list_soccer_sports()
    except Exception as exc:
        log.error("Impossibile recuperare l'elenco dei campionati: %s", exc)
        return

    log.info("Campionati attivi: %d", len(sports))

    for sport in sports:
        key = sport["key"]
        try:
            events, remaining = client.get_odds(sport=key)
        except Exception as exc:
            log.error("[%s] chiamata fallita: %s", key, exc)
            continue

        if events:
            saved = store.save(key, events)
            log.info("[%s] %d eventi, %d righe salvate", key, len(events), saved)
        else:
            log.info("[%s] nessun evento", key)

        if remaining is not None:
            log.info("Crediti rimanenti: %d", remaining)
            if remaining < MIN_CREDITS:
                log.warning("Crediti sotto soglia (%d), interrompo la raccolta", MIN_CREDITS)
                break

        time.sleep(PAUSE_SECONDS)

    log.info("Raccolta completata")


if __name__ == "__main__":
    main()
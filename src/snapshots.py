"""Salvataggio degli snapshot delle quote in SQLite."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from src.config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    captured_at TEXT NOT NULL,
    sport TEXT NOT NULL,
    event_id TEXT NOT NULL,
    commence_time TEXT NOT NULL,
    home_team TEXT NOT NULL,
    away_team TEXT NOT NULL,
    bookmaker TEXT NOT NULL,
    market TEXT NOT NULL,
    outcome TEXT NOT NULL,
    price REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_event ON snapshots (event_id, bookmaker, market);
"""

INSERT_SQL = """
INSERT INTO snapshots
    (captured_at, sport, event_id, commence_time, home_team,
     away_team, bookmaker, market, outcome, price)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

# Ultimo prezzo salvato per ogni combinazione evento/bookmaker/mercato/esito
LAST_PRICES_SQL = """
SELECT event_id, bookmaker, market, outcome, price FROM (
    SELECT event_id, bookmaker, market, outcome, price,
           ROW_NUMBER() OVER (
               PARTITION BY event_id, bookmaker, market, outcome
               ORDER BY id DESC
           ) AS rn
    FROM snapshots
    WHERE sport = ?
) WHERE rn = 1
"""


class SnapshotStore:
    def __init__(self, db_path: str | Path = DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def _flatten(sport: str, events: list[dict], captured_at: str) -> list[tuple]:
        """Restituisce coppie (chiave, riga): chiave = (event_id, bookmaker, market, outcome)."""
        items = []
        for event in events:
            for bookmaker in event.get("bookmakers", []):
                for market in bookmaker.get("markets", []):
                    for outcome in market.get("outcomes", []):
                        key = (event["id"], bookmaker["title"], market["key"], outcome["name"])
                        row = (
                            captured_at, sport, event["id"], event["commence_time"],
                            event["home_team"], event["away_team"],
                            bookmaker["title"], market["key"],
                            outcome["name"], outcome["price"],
                        )
                        items.append((key, row))
        return items

    def save(self, sport: str, events: list[dict], only_changes: bool = True) -> int:
        """Salva le quote. Con only_changes=True salva solo i prezzi cambiati.
        Restituisce il numero di righe inserite."""
        captured_at = datetime.now(timezone.utc).isoformat()
        items = self._flatten(sport, events, captured_at)

        with self._connect() as conn:
            if only_changes:
                last = {
                    (event_id, bookmaker, market, outcome): price
                    for event_id, bookmaker, market, outcome, price
                    in conn.execute(LAST_PRICES_SQL, (sport,))
                }
                # row[9] è il prezzo
                items = [(k, row) for k, row in items if last.get(k) != row[9]]

            conn.executemany(INSERT_SQL, [row for _, row in items])
        return len(items)

    def latest(self, limit: int = 5) -> list[dict]:
        """Ultimi snapshot inseriti, come dizionari."""
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM snapshots ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]
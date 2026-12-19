"""Analisi storica degli snapshot con DuckDB (eseguire a parte, non nel cron)."""
from collections import defaultdict

import duckdb
from rich.console import Console
from rich.table import Table

from src.config import DB_PATH
from src.probabilities import overround

console = Console()

# Ultimo snapshot per ogni evento/bookmaker/mercato/esito.
# Con only_changes=True l'ultima riga è anche l'ultimo prezzo osservato.
LATEST_SQL = """
WITH ranked AS (
    SELECT event_id, home_team, away_team, bookmaker, market, outcome, price, captured_at,
           ROW_NUMBER() OVER (
               PARTITION BY event_id, bookmaker, market, outcome
               ORDER BY captured_at DESC
           ) AS rn
    FROM odds.snapshots
)
SELECT event_id, home_team, away_team, bookmaker, market, outcome, price, captured_at
FROM ranked
WHERE rn = 1
"""


def show_table(headers: list[str], rows: list[tuple], title: str) -> None:
    table = Table(title=title)
    for h in headers:
        table.add_column(h)
    for row in rows:
        table.add_row(*[str(v) for v in row])
    console.print(table)


def overround_by_bookmaker(latest_rows: list[tuple]) -> list[tuple]:
    """Overround medio per bookmaker, calcolato sugli ultimi prezzi di ogni mercato."""
    markets = defaultdict(dict)
    for row in latest_rows:
        event_id, bookmaker, market, outcome, price = row[0], row[3], row[4], row[5], row[6]
        markets[(event_id, bookmaker, market)][outcome] = price

    per_book = defaultdict(list)
    for (_, bookmaker, _), prices in markets.items():
        per_book[bookmaker].append(overround(prices))

    summary = [
        (book, len(values), round(sum(values) / len(values), 2))
        for book, values in per_book.items()
    ]
    return sorted(summary, key=lambda r: r[2])


def run_queries(db_path: str = DB_PATH) -> None:
    safe_path = db_path.replace("'", "''")
    con = duckdb.connect()
    try:
        con.execute(f"ATTACH '{safe_path}' AS odds (TYPE sqlite, READ_ONLY)")

        stats = con.sql("""
            SELECT bookmaker, COUNT(*) AS righe, ROUND(AVG(price), 2) AS prezzo_medio
            FROM odds.snapshots
            GROUP BY bookmaker
            ORDER BY righe DESC
        """).fetchall()
        show_table(["bookmaker", "righe", "prezzo_medio"], stats, "Righe per bookmaker")

        latest = con.sql(LATEST_SQL).fetchall()

        last10 = sorted(latest, key=lambda r: r[7], reverse=True)[:10]
        show_table(
            ["event_id", "casa", "trasferta", "bookmaker", "esito", "prezzo", "ultimo"],
            [(r[0], r[1], r[2], r[3], r[5], r[6], r[7]) for r in last10],
            "Ultimo prezzo per evento, bookmaker ed esito",
        )

        show_table(
            ["bookmaker", "mercati", "overround medio %"],
            overround_by_bookmaker(latest),
            "Overround medio per bookmaker (più basso = margine minore)",
        )
    finally:
        con.close()


if __name__ == "__main__":
    run_queries()
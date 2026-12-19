# odds-tracker

Python scripts to fetch football odds for all active national leagues via [The Odds API](https://the-odds-api.com), store odds snapshots in SQLite, and analyze their history with DuckDB.

## Structure

```
odds-tracker/
├── main.py              # collection: calls the API, saves snapshots
├── analysis.py          # historical analysis with DuckDB (run separately)
├── src/
│   ├── config.py        # central configuration (paths, thresholds, markets)
│   ├── odds_client.py   # client for The Odds API, with retry on errors
│   ├── formatter.py     # formatting of odds per event
│   ├── snapshots.py     # saving snapshots to SQLite, only on price changes
│   └── probabilities.py # implied probabilities and overround
├── tests/
│   ├── test_formatter.py
│   ├── test_probabilities.py
│   ├── test_snapshots.py
│   └── test_odds_client.py
├── data/                # SQLite database (created automatically, not versioned)
├── pytest.ini
└── requirements.txt
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export ODDS_API_KEY="your_api_key"
```

Register on The Odds API to get a key. The free plan has a monthly request limit.

## Usage

Collect snapshots:

```bash
python main.py
```

Each run lists the active soccer leagues, fetches their odds and saves only the prices that changed since the last snapshot. The script stops when the remaining credits fall below the threshold set in `src/config.py`.

Analyze the history:

```bash
python analysis.py
```

Shows three tables: rows and average price per bookmaker, latest price per event, bookmaker and outcome, and average overround per bookmaker.

## Testing

```bash
python -m pytest
```

## Automation

To collect snapshots at regular intervals you can use cron, for example every two hours:

```bash
0 */2 * * * cd /path/to/odds-tracker && .venv/bin/python main.py
```

Each full run makes one API call per active league, so check your credit usage before choosing the frequency.

## Notes

- This project is for personal analysis. Check the provider's terms of use and Italian gambling regulations (ADM) before any commercial use.
- `data/` and `.env` are in `.gitignore` and must not be committed.
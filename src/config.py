"""Configurazione centralizzata del progetto."""
import os

DB_PATH = os.environ.get("ODDS_DB_PATH", "data/odds.db")
REGIONS = "eu"
MARKETS = "h2h"
ODDS_FORMAT = "decimal"
REQUEST_TIMEOUT = 10     # secondi
MIN_CREDITS = 20         # sotto questa soglia la raccolta si ferma
PAUSE_SECONDS = 1.0      # pausa tra una chiamata e l'altra
"""Client per The Odds API con retry su errori temporanei."""
import os

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src.config import MARKETS, ODDS_FORMAT, REGIONS, REQUEST_TIMEOUT

BASE_URL = "https://api.the-odds-api.com/v4/sports"


def build_session() -> requests.Session:
    """Sessione con retry e backoff esponenziale su 429 e 5xx."""
    retry = Retry(
        total=4,
        backoff_factor=1.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=True,
    )
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


class OddsClient:
    def __init__(self, api_key: str | None = None, timeout: int = REQUEST_TIMEOUT,
                 session: requests.Session | None = None):
        self.api_key = api_key or os.environ.get("ODDS_API_KEY")
        if not self.api_key:
            raise ValueError("ODDS_API_KEY non impostata")
        self.timeout = timeout
        self.session = session or build_session()

    def _get(self, url: str, params: dict) -> requests.Response:
        response = self.session.get(
            url,
            params={"apiKey": self.api_key, **params},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response

    def list_soccer_sports(self) -> list[dict]:
        """Campionati di calcio attivi. Non consuma crediti."""
        response = self._get(BASE_URL, {})
        return [
            s for s in response.json()
            if s["key"].startswith("soccer_") and s.get("active")
        ]

    def get_odds(self, sport: str, regions: str = REGIONS,
                 markets: str = MARKETS, odds_format: str = ODDS_FORMAT):
        """Restituisce (eventi, crediti_rimanenti)."""
        response = self._get(
            f"{BASE_URL}/{sport}/odds",
            {"regions": regions, "markets": markets, "oddsFormat": odds_format},
        )
        remaining_header = response.headers.get("x-requests-remaining")
        remaining = int(remaining_header) if remaining_header is not None else None
        return response.json(), remaining
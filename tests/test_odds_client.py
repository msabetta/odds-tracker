from unittest.mock import MagicMock

import pytest

from src.odds_client import OddsClient


def fake_response(payload, remaining: str = "450") -> MagicMock:
    response = MagicMock()
    response.json.return_value = payload
    response.headers = {"x-requests-remaining": remaining}
    response.raise_for_status.return_value = None
    return response


def test_missing_api_key_raises(monkeypatch):
    monkeypatch.delenv("ODDS_API_KEY", raising=False)
    with pytest.raises(ValueError):
        OddsClient()


def test_get_odds_returns_events_and_remaining_credits():
    session = MagicMock()
    session.get.return_value = fake_response([{"id": "x"}], remaining="450")
    client = OddsClient(api_key="k", session=session)

    events, remaining = client.get_odds(sport="soccer_italy_serie_a")

    assert events == [{"id": "x"}]
    assert remaining == 450
    url = session.get.call_args.args[0]
    assert url.endswith("soccer_italy_serie_a/odds")


def test_list_soccer_sports_keeps_only_active_soccer():
    payload = [
        {"key": "soccer_epl", "active": True},
        {"key": "soccer_x", "active": False},
        {"key": "basketball_nba", "active": True},
    ]
    session = MagicMock()
    session.get.return_value = fake_response(payload)
    client = OddsClient(api_key="k", session=session)

    assert [s["key"] for s in client.list_soccer_sports()] == ["soccer_epl"]
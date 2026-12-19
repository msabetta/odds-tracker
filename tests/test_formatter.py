from src.formatter import summarize_event


def test_summarize_event_basic():
    event = {
        "home_team": "Napoli",
        "away_team": "Roma",
        "commence_time": "2026-12-20T18:00:00Z",
        "bookmakers": [
            {"title": "Bet365", "markets": [{"outcomes": [
                {"name": "Napoli", "price": 1.8},
                {"name": "Roma", "price": 4.5},
            ]}]}
        ],
    }
    lines = summarize_event(event)
    assert lines[0].startswith("Napoli vs Roma")
    assert "Bet365 -> Napoli: 1.8, Roma: 4.5" in lines[1]

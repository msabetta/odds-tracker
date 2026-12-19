from src.snapshots import SnapshotStore

SPORT = "soccer_italy_serie_a"


def make_event(napoli_price: float = 1.8, event_id: str = "ev1") -> dict:
    return {
        "id": event_id,
        "commence_time": "2026-12-20T18:00:00Z",
        "home_team": "Napoli",
        "away_team": "Roma",
        "bookmakers": [{
            "title": "Bet365",
            "markets": [{
                "key": "h2h",
                "outcomes": [
                    {"name": "Napoli", "price": napoli_price},
                    {"name": "Roma", "price": 4.5},
                ],
            }],
        }],
    }


def test_first_save_inserts_all_outcomes(tmp_path):
    store = SnapshotStore(tmp_path / "odds.db")
    assert store.save(SPORT, [make_event()]) == 2


def test_unchanged_prices_are_not_saved_again(tmp_path):
    store = SnapshotStore(tmp_path / "odds.db")
    store.save(SPORT, [make_event()])
    assert store.save(SPORT, [make_event()]) == 0


def test_changed_price_is_saved(tmp_path):
    store = SnapshotStore(tmp_path / "odds.db")
    store.save(SPORT, [make_event()])
    assert store.save(SPORT, [make_event(napoli_price=1.7)]) == 1


def test_only_changes_disabled_saves_everything(tmp_path):
    store = SnapshotStore(tmp_path / "odds.db")
    store.save(SPORT, [make_event()])
    assert store.save(SPORT, [make_event()], only_changes=False) == 2


def test_latest_returns_most_recent_first(tmp_path):
    store = SnapshotStore(tmp_path / "odds.db")
    store.save(SPORT, [make_event()])
    store.save(SPORT, [make_event(napoli_price=1.7)])
    assert store.latest(limit=1)[0]["price"] == 1.7
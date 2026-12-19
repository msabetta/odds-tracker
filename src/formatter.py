"""Formattazione dell'output delle quote."""


def summarize_event(event: dict, max_bookmakers: int = 3) -> list[str]:
    lines = [f"{event['home_team']} vs {event['away_team']} ({event['commence_time']})"]
    for bookmaker in event.get("bookmakers", [])[:max_bookmakers]:
        markets = bookmaker.get("markets", [])
        if not markets:
            continue
        outcomes = markets[0]["outcomes"]
        prices = ", ".join(f"{o['name']}: {o['price']}" for o in outcomes)
        lines.append(f"  {bookmaker['title']} -> {prices}")
    return lines

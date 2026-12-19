"""Probabilità implicite e overround per bookmaker."""


def implied_probabilities(prices: dict[str, float]) -> dict[str, float]:
    """Converte quote decimali in probabilità implicite normalizzate (senza margine)."""
    raw = {outcome: 1 / price for outcome, price in prices.items() if price > 0}
    total = sum(raw.values())
    return {outcome: p / total for outcome, p in raw.items()}


def overround(prices: dict[str, float]) -> float:
    """Margine del bookmaker in percentuale: somma delle probabilità grezze - 1."""
    return (sum(1 / price for price in prices.values() if price > 0) - 1) * 100


def analyze_event(event: dict) -> list[dict]:
    """Calcola overround e probabilità implicite per ogni bookmaker di un evento."""
    results = []
    for bookmaker in event.get("bookmakers", []):
        for market in bookmaker.get("markets", []):
            prices = {o["name"]: o["price"] for o in market["outcomes"]}
            results.append({
                "bookmaker": bookmaker["title"],
                "market": market["key"],
                "overround_pct": round(overround(prices), 2),
                "implied": {k: round(v * 100, 2) for k, v in implied_probabilities(prices).items()},
            })
    return results
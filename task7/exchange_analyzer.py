"""
Currency exchange rate analyzer.
Checks multiple sources for exchange rates and finds the best rate.

Real sources: Frankfurter API, ExchangeRate-API (free tier)
"""

from dataclasses import dataclass

import httpx

HEADERS = {
    "User-Agent": "ExchangeAnalyzer/1.0",
    "Accept": "application/json",
}

COMMON_CURRENCIES = [
    "USD", "EUR", "GBP", "JPY", "CHF", "CAD", "AUD", "CNY",
    "RUB", "INR", "BRL", "KRW", "MXN", "SGD", "HKD", "NOK",
    "SEK", "DKK", "NZD", "ZAR", "TRY", "PLN", "CZK", "HUF",
    "THB", "TWD", "ILS", "PHP", "MYR", "IDR",
]


@dataclass
class ExchangeResult:
    source: str
    rate: float | None
    error: str | None = None


async def _fetch_frankfurter(from_curr: str, to_curr: str) -> ExchangeResult:
    """Fetch rate from Frankfurter API (real, free, no key needed)."""
    url = f"https://api.frankfurter.dev/v1/latest"
    params = {"from": from_curr, "to": to_curr}
    try:
        async with httpx.AsyncClient(
            headers=HEADERS, follow_redirects=True, timeout=15.0
        ) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            rate = data["rates"].get(to_curr)
            if rate is None:
                return ExchangeResult(
                    source="Frankfurter",
                    rate=None,
                    error=f"Currency {to_curr} not found",
                )
            return ExchangeResult(source="Frankfurter", rate=float(rate))
    except Exception as e:
        return ExchangeResult(source="Frankfurter", rate=None, error=str(e))


async def _fetch_exchangerate_api(from_curr: str, to_curr: str) -> ExchangeResult:
    """Fetch rate from ExchangeRate-API (free, open tier, no key)."""
    url = f"https://open.er-api.com/v6/latest/{from_curr}"
    try:
        async with httpx.AsyncClient(
            headers=HEADERS, follow_redirects=True, timeout=15.0
        ) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()
            if data.get("result") != "success":
                return ExchangeResult(
                    source="ExchangeRate-API",
                    rate=None,
                    error=data.get("error-type", "Unknown error"),
                )
            rate = data["rates"].get(to_curr)
            if rate is None:
                return ExchangeResult(
                    source="ExchangeRate-API",
                    rate=None,
                    error=f"Currency {to_curr} not found",
                )
            return ExchangeResult(source="ExchangeRate-API", rate=float(rate))
    except Exception as e:
        return ExchangeResult(source="ExchangeRate-API", rate=None, error=str(e))


async def _fetch_fawazahmed0(from_curr: str, to_curr: str) -> ExchangeResult:
    """Fetch rate from fawazahmed0 currency API (real, free, no key)."""
    from_lower = from_curr.lower()
    to_lower = to_curr.lower()
    url = f"https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/{from_lower}.json"
    try:
        async with httpx.AsyncClient(
            headers=HEADERS, follow_redirects=True, timeout=15.0
        ) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()
            rates = data.get(from_lower, {})
            rate = rates.get(to_lower)
            if rate is None:
                return ExchangeResult(
                    source="Currency-API (fawazahmed0)",
                    rate=None,
                    error=f"Currency {to_curr} not found",
                )
            return ExchangeResult(
                source="Currency-API (fawazahmed0)", rate=float(rate)
            )
    except Exception as e:
        return ExchangeResult(
            source="Currency-API (fawazahmed0)", rate=None, error=str(e)
        )


EXCHANGE_SOURCES = [
    _fetch_frankfurter,
    _fetch_exchangerate_api,
    _fetch_fawazahmed0,
]


async def get_exchange_rates(from_curr: str, to_curr: str) -> dict:
    """
    Get exchange rates from multiple sources.
    Returns dict with individual results, best rate, and average.
    """
    from_curr = from_curr.upper().strip()
    to_curr = to_curr.upper().strip()

    results: list[ExchangeResult] = []
    for fetcher in EXCHANGE_SOURCES:
        result = await fetcher(from_curr, to_curr)
        results.append(result)

    valid_rates = [r.rate for r in results if r.rate is not None]
    avg_rate = round(sum(valid_rates) / len(valid_rates), 6) if valid_rates else None
    best_rate = max(valid_rates) if valid_rates else None
    worst_rate = min(valid_rates) if valid_rates else None

    best_source = None
    worst_source = None
    for r in results:
        if r.rate == best_rate:
            best_source = r.source
        if r.rate == worst_rate:
            worst_source = r.source

    spread = round(best_rate - worst_rate, 6) if best_rate and worst_rate else None
    spread_pct = (
        round((spread / worst_rate) * 100, 4)
        if spread is not None and worst_rate
        else None
    )

    return {
        "from": from_curr,
        "to": to_curr,
        "sources": [
            {
                "name": r.source,
                "rate": r.rate,
                "error": r.error,
            }
            for r in results
        ],
        "average_rate": avg_rate,
        "best_rate": best_rate,
        "best_source": best_source,
        "worst_rate": worst_rate,
        "worst_source": worst_source,
        "spread": spread,
        "spread_percent": spread_pct,
        "total_sources": len(results),
        "successful_sources": len(valid_rates),
    }

"""
Weather aggregator module.
Collects weather forecasts from multiple sources for a given city
and computes averaged temperature.

Real sources: wttr.in, Open-Meteo
Simulated/demo sources: MockWeatherPro, SimuForecast, DemoMeteo
"""

import random
from dataclasses import dataclass

import httpx

HEADERS = {
    "User-Agent": "WeatherAggregator/1.0",
    "Accept": "application/json",
}

# Well-known city coordinates for Open-Meteo (which needs lat/lon)
CITY_COORDS: dict[str, tuple[float, float]] = {
    "moscow": (55.7558, 37.6173),
    "london": (51.5074, -0.1278),
    "new york": (40.7128, -74.0060),
    "paris": (48.8566, 2.3522),
    "berlin": (52.5200, 13.4050),
    "tokyo": (35.6762, 139.6503),
    "beijing": (39.9042, 116.4074),
    "sydney": (-33.8688, 151.2093),
    "dubai": (25.2048, 55.2708),
    "mumbai": (19.0760, 72.8777),
    "cairo": (30.0444, 31.2357),
    "rome": (41.9028, 12.4964),
    "madrid": (40.4168, -3.7038),
    "bangkok": (13.7563, 100.5018),
    "istanbul": (41.0082, 28.9784),
    "saint petersburg": (59.9311, 30.3609),
    "los angeles": (34.0522, -118.2437),
    "chicago": (41.8781, -87.6298),
    "toronto": (43.6532, -79.3832),
    "singapore": (1.3521, 103.8198),
    "seoul": (37.5665, 126.9780),
    "mexico city": (19.4326, -99.1332),
    "sao paulo": (-23.5505, -46.6333),
    "buenos aires": (-34.6037, -58.3816),
    "nairobi": (-1.2921, 36.8219),
    "lagos": (6.5244, 3.3792),
    "johannesburg": (-26.2041, 28.0473),
    "amsterdam": (52.3676, 4.9041),
    "zurich": (47.3769, 8.5417),
    "vienna": (48.2082, 16.3738),
    "prague": (50.0755, 14.4378),
    "warsaw": (52.2297, 21.0122),
    "minsk": (53.9006, 27.5590),
    "kyiv": (50.4501, 30.5234),
    "helsinki": (60.1699, 24.9384),
    "stockholm": (59.3293, 18.0686),
    "oslo": (59.9139, 10.7522),
    "copenhagen": (55.6761, 12.5683),
    "lisbon": (38.7223, -9.1393),
    "athens": (37.9838, 23.7275),
    "bucharest": (44.4268, 26.1025),
}


@dataclass
class WeatherResult:
    source: str
    is_real: bool  # True = real API, False = simulated/demo
    temperature_c: float | None
    description: str
    error: str | None = None


async def _fetch_wttr(city: str) -> WeatherResult:
    """Fetch weather from wttr.in (real source)."""
    url = f"https://wttr.in/{city}?format=j1"
    try:
        async with httpx.AsyncClient(
            headers=HEADERS, follow_redirects=True, timeout=15.0
        ) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()

            current = data["current_condition"][0]
            temp_c = float(current["temp_C"])
            desc = current.get("weatherDesc", [{}])[0].get("value", "N/A")

            return WeatherResult(
                source="wttr.in",
                is_real=True,
                temperature_c=temp_c,
                description=desc,
            )
    except Exception as e:
        return WeatherResult(
            source="wttr.in",
            is_real=True,
            temperature_c=None,
            description="",
            error=str(e),
        )


async def _fetch_open_meteo(city: str) -> WeatherResult:
    """Fetch weather from Open-Meteo (real source, needs coordinates)."""
    city_lower = city.lower().strip()
    coords = CITY_COORDS.get(city_lower)

    if not coords:
        # Try geocoding via Open-Meteo
        try:
            async with httpx.AsyncClient(
                headers=HEADERS, follow_redirects=True, timeout=15.0
            ) as client:
                geo_resp = await client.get(
                    "https://geocoding-api.open-meteo.com/v1/search",
                    params={"name": city, "count": 1, "language": "en"},
                )
                geo_resp.raise_for_status()
                geo_data = geo_resp.json()
                if geo_data.get("results"):
                    r = geo_data["results"][0]
                    coords = (r["latitude"], r["longitude"])
                else:
                    return WeatherResult(
                        source="Open-Meteo",
                        is_real=True,
                        temperature_c=None,
                        description="",
                        error=f"City '{city}' not found in geocoding",
                    )
        except Exception as e:
            return WeatherResult(
                source="Open-Meteo",
                is_real=True,
                temperature_c=None,
                description="",
                error=f"Geocoding failed: {e}",
            )

    lat, lon = coords
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current_weather": "true",
    }

    try:
        async with httpx.AsyncClient(
            headers=HEADERS, follow_redirects=True, timeout=15.0
        ) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()

            current = data["current_weather"]
            temp_c = float(current["temperature"])
            wmo_code = current.get("weathercode", -1)
            desc = _wmo_description(wmo_code)

            return WeatherResult(
                source="Open-Meteo",
                is_real=True,
                temperature_c=temp_c,
                description=desc,
            )
    except Exception as e:
        return WeatherResult(
            source="Open-Meteo",
            is_real=True,
            temperature_c=None,
            description="",
            error=str(e),
        )


def _wmo_description(code: int) -> str:
    """Convert WMO weather code to human-readable description."""
    wmo_codes = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Foggy",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }
    return wmo_codes.get(code, f"Unknown (code {code})")


async def _fetch_mock_weatherpro(city: str) -> WeatherResult:
    """Simulated weather source: MockWeatherPro."""
    # Use the real sources' typical range as a baseline with slight variation
    random.seed(hash(city.lower()) + 1)
    base_temp = random.uniform(-10, 35)
    temp = round(base_temp + random.uniform(-2, 2), 1)
    descriptions = [
        "Partly cloudy",
        "Sunny",
        "Light rain",
        "Overcast",
        "Clear",
        "Scattered clouds",
    ]
    desc = random.choice(descriptions)

    return WeatherResult(
        source="MockWeatherPro",
        is_real=False,
        temperature_c=temp,
        description=f"{desc} (simulated)",
    )


async def _fetch_mock_simuforecast(city: str) -> WeatherResult:
    """Simulated weather source: SimuForecast."""
    random.seed(hash(city.lower()) + 2)
    base_temp = random.uniform(-10, 35)
    temp = round(base_temp + random.uniform(-3, 3), 1)
    descriptions = [
        "Fair",
        "Cloudy",
        "Drizzle",
        "Windy",
        "Mild",
        "Hazy",
    ]
    desc = random.choice(descriptions)

    return WeatherResult(
        source="SimuForecast",
        is_real=False,
        temperature_c=temp,
        description=f"{desc} (simulated)",
    )


async def _fetch_mock_demometeo(city: str) -> WeatherResult:
    """Simulated weather source: DemoMeteo."""
    random.seed(hash(city.lower()) + 3)
    base_temp = random.uniform(-10, 35)
    temp = round(base_temp + random.uniform(-1.5, 1.5), 1)
    descriptions = [
        "Sunshine",
        "Rain expected",
        "Snow flurries",
        "Warm",
        "Cool breeze",
        "Foggy morning",
    ]
    desc = random.choice(descriptions)

    return WeatherResult(
        source="DemoMeteo",
        is_real=False,
        temperature_c=temp,
        description=f"{desc} (simulated)",
    )


# Registry of all weather sources
WEATHER_SOURCES = [
    _fetch_wttr,
    _fetch_open_meteo,
    _fetch_mock_weatherpro,
    _fetch_mock_simuforecast,
    _fetch_mock_demometeo,
]


async def get_weather(city: str) -> dict:
    """
    Collect weather data from all sources for the given city.
    Returns dict with individual results and averaged temperature.
    """
    results: list[WeatherResult] = []
    for fetcher in WEATHER_SOURCES:
        result = await fetcher(city)
        results.append(result)

    # Calculate average temperature from sources that succeeded
    valid_temps = [r.temperature_c for r in results if r.temperature_c is not None]
    avg_temp = round(sum(valid_temps) / len(valid_temps), 1) if valid_temps else None

    # Separate real and simulated averages
    real_temps = [
        r.temperature_c for r in results if r.is_real and r.temperature_c is not None
    ]
    real_avg = round(sum(real_temps) / len(real_temps), 1) if real_temps else None

    return {
        "city": city,
        "sources": [
            {
                "name": r.source,
                "is_real": r.is_real,
                "temperature_c": r.temperature_c,
                "description": r.description,
                "error": r.error,
            }
            for r in results
        ],
        "average_temperature_c": avg_temp,
        "real_sources_average_c": real_avg,
        "total_sources": len(results),
        "successful_sources": len(valid_temps),
    }

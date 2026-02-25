# tools.py
#
# LangChain tools for outdoor activity planning
# Refactored from LangFlow Custom Components
#
# Tools included:
#   1. get_weather_forecast  - Fetches daily/hourly forecast via Open-Meteo
#   2. search_national_parks - Search NPS parks by state and activity
#   3. get_park_alerts       - Retrieves active alerts for a specific park
#
# APIs used (free, NPS requires API key):
#   - Open-Meteo Forecast        https://api.open-meteo.com
#   - National Park Service API  https://developer.nps.gov
#

import json
import os
import requests
from langchain.tools import tool


# ---------------------------------------------------------------------------
# Tool 1: Get Weather Forecast
# Fetches weather forecast from Open-Meteo for given coordinates.
# Use latitude and longitude from search_national_parks results.
# ---------------------------------------------------------------------------

@tool
def get_weather_forecast(
    latitude: str,
    longitude: str,
    forecast_days: int = 7,
    timezone: str = "auto"
) -> str:
    """
    Fetch weather forecast for a given latitude and longitude using Open-Meteo API.
    Returns daily temperature highs/lows, precipitation, wind speed, and weather codes.
    Use the coordinates returned by search_national_parks tool.

    Args:
        latitude: Decimal latitude string, e.g. '40.3428'
        longitude: Decimal longitude string, e.g. '-105.6836'
        forecast_days: Number of days to forecast (1-16). Default 7.
        timezone: Timezone string like 'America/Denver' or 'auto'. Default 'auto'.

    Returns:
        JSON string with location info and daily forecast data including dates,
        temperature, precipitation, wind, and weather codes.
    """
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "forecast_days": forecast_days,
        "timezone": timezone,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,windspeed_10m_max,weathercode,sunrise,sunset"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        result = {
            "location": {
                "latitude": data.get("latitude"),
                "longitude": data.get("longitude"),
                "timezone": data.get("timezone"),
                "elevation_m": data.get("elevation")
            },
            "forecast_days": forecast_days,
            "weathercode_reference": {
                "0": "Clear sky",
                "1-3": "Mainly clear to overcast",
                "45-48": "Fog",
                "51-67": "Drizzle or rain",
                "71-77": "Snow",
                "80-82": "Rain showers",
                "85-86": "Snow showers",
                "95": "Thunderstorm",
                "96-99": "Thunderstorm with hail"
            },
            "daily": data.get("daily", {})
        }

        return json.dumps(result)

    except requests.exceptions.Timeout:
        return json.dumps({"error": "Request timed out. Try again."})
    except requests.exceptions.HTTPError as e:
        return json.dumps({"error": "HTTP error: " + str(e)})
    except Exception as e:
        return json.dumps({"error": "Unexpected error: " + str(e)})


# ---------------------------------------------------------------------------
# Tool 2: Search National Parks
# Searches NPS parks by state code and activity keyword.
# Always call this first when the user mentions a state or wants to find parks.
# Returns park names, codes, coordinates, and descriptions.
# ---------------------------------------------------------------------------

@tool
def search_national_parks(
    state_code: str,
    query: str = "",
    limit: int = 5
) -> str:
    """
    Search national parks by state code and activity keyword using NPS API.
    Always call this tool first when the user mentions a state or wants to find
    parks for a specific activity. Extract the park_code and coordinates from
    results before calling get_park_alerts or get_weather_forecast.

    Args:
        state_code: Two-letter state code, e.g. 'CO', 'CA', 'NY'
        query: Activity or keyword search, e.g. 'hiking', 'camping', 'waterfall'. Default empty.
        limit: Maximum number of parks to return (1-50). Default 5.

    Returns:
        JSON string with total count and list of parks containing name, park_code,
        description, coordinates (latitude, longitude), states, designation, and URL.
    """
    url = "https://developer.nps.gov/api/v1/parks"

    params = {
        "api_key": os.getenv("NPS_API_KEY"),
        "limit": limit,
    }

    if state_code.strip():
        params["stateCode"] = state_code.strip().upper()

    if query.strip():
        params["q"] = query.strip()

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        parks = []
        for p in data.get("data", []):
            parks.append({
                "name": p.get("fullName", ""),
                "park_code": p.get("parkCode", ""),
                "description": p.get("description", "")[:300],
                "states": p.get("states", ""),
                "designation": p.get("designation", ""),
                "latitude": p.get("latitude", ""),
                "longitude": p.get("longitude", ""),
                "url": p.get("url", "")
            })

        return json.dumps({
            "total": data.get("total", len(parks)),
            "parks": parks
        })

    except requests.exceptions.Timeout:
        return json.dumps({"error": "Request timed out. Try again."})
    except requests.exceptions.HTTPError as e:
        return json.dumps({"error": "HTTP error: " + str(e)})
    except Exception as e:
        return json.dumps({"error": "Unexpected error: " + str(e)})


# ---------------------------------------------------------------------------
# Tool 3: Get Park Alerts
# Retrieves active hazard and closure alerts for a specific park.
# Always call this for each candidate park before recommending it to the user.
# Use the park_code returned by search_national_parks.
# ---------------------------------------------------------------------------

@tool
def get_park_alerts(park_code: str) -> str:
    """
    Get active hazard and closure alerts for a national park using NPS API.
    Always call this tool for each candidate park before recommending it to check
    for closures, dangers, or other important notices. Use the park_code from
    the search_national_parks results.

    Args:
        park_code: Four-letter park code, e.g. 'romo', 'acad', 'grca', 'yell'

    Returns:
        JSON string with park_code, total alert count, and list of alerts containing
        title, category (e.g. Danger, Closure, Caution), description, and URL.
    """
    url = "https://developer.nps.gov/api/v1/alerts"

    params = {
        "api_key": os.getenv("NPS_API_KEY"),
        "parkCode": park_code.strip().lower()
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        alerts = []
        for a in data.get("data", []):
            alerts.append({
                "title": a.get("title", ""),
                "category": a.get("category", ""),
                "description": a.get("description", "")[:300],
                "url": a.get("url", "")
            })

        return json.dumps({
            "park_code": park_code.strip().upper(),
            "total_alerts": len(alerts),
            "alerts": alerts if alerts else ["No active alerts for this park"]
        })

    except requests.exceptions.Timeout:
        return json.dumps({"error": "Request timed out. Try again."})
    except requests.exceptions.HTTPError as e:
        return json.dumps({"error": "HTTP error: " + str(e)})
    except Exception as e:
        return json.dumps({"error": "Unexpected error: " + str(e)})

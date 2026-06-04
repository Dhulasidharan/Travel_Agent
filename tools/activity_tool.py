"""
tools/activity_tool.py
───────────────────────
Tavily-powered activity search + OpenWeatherMap for weather context.
"""

import os
import requests
from typing import List
from tavily import TavilyClient
from state.travel_state import ActivityOption


def search_activities(city: str, destination: str, preferences: List[str], travel_date: str = "") -> List[ActivityOption]:
    """Search for activities and experiences in a city."""
    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    prefs_str = ", ".join(preferences) if preferences else "sightseeing, culture, food"

    queries = [
        f"top things to do in {city} {destination} attractions experiences",
        f"best restaurants food experiences {city} must try",
        f"{city} day trips local experiences hidden gems",
    ]

    all_activities = []
    seen_names = set()

    for query in queries:
        try:
            response = client.search(query=query, search_depth="basic", max_results=4)
            for r in response.get("results", []):
                content = r.get("content", "")
                title = r.get("title", "")
                activities = _parse_activities_from_text(content + " " + title, city, preferences)
                for act in activities:
                    if act.name not in seen_names:
                        seen_names.add(act.name)
                        all_activities.append(act)
        except Exception as e:
            print(f"   ⚠️  Activity search failed: {e}")
            continue

    if not all_activities:
        all_activities = _fallback_activities(city, preferences)

    return all_activities[:12]  # Return up to 12 activities


def get_weather(city: str, date: str = "") -> dict:
    """Get weather info for a city using OpenWeatherMap."""
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key or api_key == "your_openweather_key_here":
        return {"description": "Weather data unavailable", "temp_c": 20, "icon": "🌤️"}

    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        response = requests.get(url, timeout=5)
        data = response.json()

        if response.status_code == 200:
            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"].capitalize()
            icon = _weather_icon(data["weather"][0]["main"])
            return {"description": desc, "temp_c": round(temp, 1), "icon": icon}
        else:
            return {"description": "Weather unavailable", "temp_c": 20, "icon": "🌤️"}
    except Exception:
        return {"description": "Weather unavailable", "temp_c": 20, "icon": "🌤️"}


def _weather_icon(main: str) -> str:
    icons = {
        "Clear": "☀️", "Clouds": "☁️", "Rain": "🌧️",
        "Drizzle": "🌦️", "Thunderstorm": "⛈️", "Snow": "❄️",
        "Mist": "🌫️", "Fog": "🌫️",
    }
    return icons.get(main, "🌤️")


def _parse_activities_from_text(text: str, city: str, preferences: List[str]) -> List[ActivityOption]:
    """Extract activity names from search result text."""
    activities = []
    prefs_lower = [p.lower() for p in preferences]

    # Common activity patterns
    import re
    patterns = [
        r'(?:visit|explore|see|tour|try)\s+(?:the\s+)?([A-Z][a-zA-Z\s]{3,40})',
        r'([A-Z][a-zA-Z\s]{3,40})\s+(?:Temple|Museum|Market|Park|Castle|Palace|Garden|Tower|Street|District|Beach)',
        r'\d+\.\s+([A-Z][a-zA-Z\s&]{3,40})',
    ]

    seen = set()
    times = ["morning", "afternoon", "evening"]
    time_idx = 0

    for pattern in patterns:
        for match in re.finditer(pattern, text):
            name = match.group(1).strip()
            if len(name) > 4 and name not in seen and not any(skip in name.lower() for skip in ["click", "read", "more", "also", "this", "that", "what", "when", "where"]):
                seen.add(name)
                weather_dep = any(w in name.lower() for w in ["beach", "hike", "outdoor", "park", "garden", "cruise"])
                cost = 25.0 if "museum" in name.lower() or "temple" in name.lower() else (0.0 if "walk" in name.lower() or "market" in name.lower() else 15.0)

                activities.append(ActivityOption(
                    name=name,
                    city=city,
                    time_of_day=times[time_idx % 3],
                    duration_hours=2.0,
                    cost_usd=cost,
                    weather_dependent=weather_dep,
                    notes="",
                ))
                time_idx += 1

                if len(activities) >= 6:
                    return activities

    return activities


def _fallback_activities(city: str, preferences: List[str]) -> List[ActivityOption]:
    """Generic activities when search returns nothing useful."""
    prefs_lower = [p.lower() for p in preferences]
    activities = []

    base = [
        ActivityOption(name=f"Old Town Walking Tour — {city}", city=city, time_of_day="morning", duration_hours=3.0, cost_usd=0.0, weather_dependent=True, notes="Self-guided or join a free walking tour"),
        ActivityOption(name=f"Local Food Market Visit", city=city, time_of_day="morning", duration_hours=2.0, cost_usd=15.0, weather_dependent=False, notes="Try local street food and produce"),
        ActivityOption(name=f"City History Museum", city=city, time_of_day="afternoon", duration_hours=2.5, cost_usd=12.0, weather_dependent=False, notes="Great for understanding local culture"),
        ActivityOption(name=f"Traditional Restaurant Dinner", city=city, time_of_day="evening", duration_hours=2.0, cost_usd=30.0, weather_dependent=False, notes="Try authentic local cuisine"),
        ActivityOption(name=f"Day Trip to Nearby Village", city=city, time_of_day="morning", duration_hours=6.0, cost_usd=25.0, weather_dependent=True, notes="Half-day excursion"),
        ActivityOption(name=f"Sunset Viewpoint", city=city, time_of_day="evening", duration_hours=1.5, cost_usd=0.0, weather_dependent=True, notes="Best views of the city"),
        ActivityOption(name=f"Local Cooking Class", city=city, time_of_day="afternoon", duration_hours=3.0, cost_usd=45.0, weather_dependent=False, notes="Hands-on food experience"),
        ActivityOption(name=f"Night Street Food Walk", city=city, time_of_day="evening", duration_hours=2.5, cost_usd=20.0, weather_dependent=False, notes="Evening food tour"),
    ]

    return base

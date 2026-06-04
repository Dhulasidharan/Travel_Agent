"""
agents/activity_agent.py
─────────────────────────
LangGraph node: searches activities + gets weather context
"""

from state.travel_state import TravelState
from tools.activity_tool import search_activities, get_weather


def activity_agent(state: TravelState) -> TravelState:
    print("\n🎭  [activity_agent] Finding activities...")

    destination = state.get("destination", "Unknown")
    preferences = state.get("preferences", [])
    dates = state.get("travel_dates", {})
    start_date = dates.get("start", "")

    # Get weather
    weather = get_weather(destination, start_date)
    print(f"   🌤️  Weather in {destination}: {weather['icon']} {weather['description']} ({weather['temp_c']}°C)")

    activities = search_activities(
        city=destination,
        destination=destination,
        preferences=preferences,
        travel_date=start_date,
    )

    # Flag weather-dependent activities if rain
    if "rain" in weather["description"].lower() or "storm" in weather["description"].lower():
        for act in activities:
            if act.weather_dependent:
                act.notes += " ⚠️ Check weather — may be affected by rain."

    print(f"   ✅ Found {len(activities)} activities")
    for a in activities:
        print(f"      → [{a.time_of_day}] {a.name} (${a.cost_usd})")

    return {"activities": activities}

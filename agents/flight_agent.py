"""
agents/flight_agent.py
───────────────────────
LangGraph node: searches flights and updates state.flights
"""

from state.travel_state import TravelState
from tools.flight_tool import search_flights


def flight_agent(state: TravelState) -> TravelState:
    print("\n✈️  [flight_agent] Searching flights...")

    destination = state.get("destination", "Unknown")
    origin = state.get("origin_city", "India")
    dates = state.get("travel_dates", {})
    num_travelers = state.get("num_travelers", 1)

    start_date = dates.get("start", "flexible")
    if start_date == "flexible":
        start_date = "2025-06"

    flights = search_flights(
        origin=origin,
        destination=destination,
        date=start_date,
        num_travelers=num_travelers,
    )

    print(f"   ✅ Found {len(flights)} flight option(s)")
    for f in flights:
        print(f"      → {f.summary()}")

    return {"flights": flights}

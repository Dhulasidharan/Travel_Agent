"""
agents/hotel_agent.py
──────────────────────
LangGraph node: searches hotels and updates state.hotels
"""

from state.travel_state import TravelState
from tools.hotel_tool import search_hotels


def hotel_agent(state: TravelState) -> TravelState:
    print("\n🏨  [hotel_agent] Searching hotels...")

    destination = state.get("destination", "Unknown")
    duration = state.get("duration_days", 7)
    budget = state.get("budget_usd", 3000.0)
    dates = state.get("travel_dates", {})

    check_in = dates.get("start", "flexible")
    check_out = dates.get("end", "flexible")

    # Allocate ~30% of total budget to hotels
    hotel_budget_total = budget * 0.30
    budget_per_night = hotel_budget_total / max(duration, 1)

    hotels = search_hotels(
        city=destination,
        check_in=check_in,
        check_out=check_out,
        budget_per_night=budget_per_night,
    )

    print(f"   ✅ Found {len(hotels)} hotel option(s)")
    for h in hotels:
        print(f"      → {h.name} | ${h.price_per_night_usd}/night | ⭐ {h.rating}")

    return {"hotels": hotels}

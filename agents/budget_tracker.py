"""
agents/budget_tracker.py
─────────────────────────
LangGraph node: sums all costs, checks against budget, flags overruns
"""

from state.travel_state import TravelState


def budget_tracker(state: TravelState) -> TravelState:
    print("\n💰  [budget_tracker] Calculating budget...")

    total_budget = state.get("budget_usd", 3000.0)
    duration = state.get("duration_days", 7)
    num_travelers = state.get("num_travelers", 1)
    flights = state.get("flights", [])
    hotels = state.get("hotels", [])
    activities = state.get("activities", [])

    # ── Flight cost ──
    flight_cost = 0.0
    if flights:
        cheapest_flight = min(flights, key=lambda f: f.price_usd)
        flight_cost = cheapest_flight.price_usd * num_travelers
        print(f"   ✈️  Cheapest flight: ${cheapest_flight.price_usd} × {num_travelers} = ${flight_cost:.0f}")

    # ── Hotel cost ──
    hotel_cost = 0.0
    if hotels:
        cheapest_hotel = min(hotels, key=lambda h: h.price_per_night_usd)
        hotel_cost = cheapest_hotel.price_per_night_usd * duration
        print(f"   🏨  Hotel: ${cheapest_hotel.price_per_night_usd}/night × {duration} nights = ${hotel_cost:.0f}")

    # ── Activity cost ──
    activity_cost = sum(a.cost_usd for a in activities) if activities else 0.0
    # Scale to duration (activities are per trip not per day)
    activity_cost = min(activity_cost, duration * 50)  # Cap at $50/day for activities
    print(f"   🎭  Estimated activities: ${activity_cost:.0f}")

    # ── Food cost ──
    food_cost = duration * 40 * num_travelers  # $40/person/day
    print(f"   🍜  Food (est. $40/person/day): ${food_cost:.0f}")

    # ── Local transport ──
    transport_cost = duration * 15 * num_travelers
    print(f"   🚇  Local transport (est. $15/person/day): ${transport_cost:.0f}")

    # ── Miscellaneous ──
    misc_cost = total_budget * 0.05  # 5% buffer for misc
    print(f"   🎒  Misc / emergency buffer (5%): ${misc_cost:.0f}")

    total_estimated = flight_cost + hotel_cost + activity_cost + food_cost + transport_cost + misc_cost
    remaining = total_budget - total_estimated

    breakdown = {
        "flights": round(flight_cost, 2),
        "hotels": round(hotel_cost, 2),
        "activities": round(activity_cost, 2),
        "food": round(food_cost, 2),
        "local_transport": round(transport_cost, 2),
        "misc": round(misc_cost, 2),
        "total_estimated": round(total_estimated, 2),
        "total_budget": round(total_budget, 2),
        "remaining": round(remaining, 2),
    }

    if remaining >= 0:
        print(f"   ✅ Within budget! Remaining: ${remaining:.0f} of ${total_budget:.0f}")
    else:
        print(f"   ⚠️  Over budget by ${abs(remaining):.0f}!")

    return {
    "budget_breakdown": breakdown,
    "budget_remaining_usd": remaining,
}

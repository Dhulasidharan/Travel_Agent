"""
agents/logistics_agent.py
──────────────────────────
LangGraph node: gathers visa, currency, transport info
"""

from state.travel_state import TravelState
from tools.logistics_tool import get_logistics


def logistics_agent(state: TravelState) -> TravelState:
    print("\n🗺️  [logistics_agent] Gathering logistics info...")

    destination = state.get("destination", "Unknown")
    origin = state.get("origin_city", "India")
    duration = state.get("duration_days", 7)
    budget = state.get("budget_usd", 3000.0)

    brief = get_logistics(
        destination=destination,
        origin_city=origin,
        duration_days=duration,
        budget_usd=budget,
    )

    print(f"   ✅ Logistics brief ready ({len(brief)} chars)")

    return {"logistics_brief": brief}

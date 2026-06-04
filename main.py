"""
main.py
────────
Full Travel Planning Agent — runs the complete pipeline:
  parse → search flights/hotels/activities/logistics (parallel)
  → budget check → conflict detection → itinerary → PDF
"""

import os
import sys
from dotenv import load_dotenv
load_dotenv()

from graph import travel_graph
from state.travel_state import TravelState
from utils.pdf_generator import generate_pdf


def make_initial_state(raw_input: str) -> TravelState:
    return TravelState(
        raw_input=raw_input,
        destination="", origin_city="",
        duration_days=0, budget_usd=0.0,
        travel_dates={}, preferences=[], num_travelers=1,
        flights=[], hotels=[], activities=[],
        logistics_brief="", budget_breakdown={},
        budget_remaining_usd=0.0, conflicts=[],
        itinerary=[], itinerary_pdf_path=None,
        needs_revision=False, revision_reason="",
        approved=False, error_log=[],
    )


def run(user_input: str = None):
    # ── API key check ──
    if not os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY") == "your_groq_api_key_here":
        print("❌  GROQ_API_KEY not set in .env"); return
    if not os.getenv("TAVILY_API_KEY") or os.getenv("TAVILY_API_KEY") == "your_tavily_api_key_here":
        print("❌  TAVILY_API_KEY not set in .env"); return

    if not user_input:
        print("\n✈  Travel Planning Agent")
        print("─" * 50)
        user_input = input("Describe your trip: ").strip()
        if not user_input:
            user_input = "Plan a 7-day trip to Japan in April for 2 people, budget $4000. Love food and nature, hate crowds."

    print(f"\n{'='*60}")
    print("  STARTING TRAVEL PLANNING AGENT")
    print(f"{'='*60}")
    print(f"  Query: {user_input}")
    print(f"{'='*60}")

    state = make_initial_state(user_input)
    result = travel_graph.invoke(state)

    # ── Generate PDF ──
    print("\n📄  [pdf_generator] Creating PDF itinerary...")
    pdf_path = generate_pdf(result)
    result["itinerary_pdf_path"] = pdf_path

    # ── Print summary ──
    print(f"\n{'='*60}")
    print("  PLANNING COMPLETE")
    print(f"{'='*60}")
    print(f"  Destination:  {result['destination']}")
    print(f"  Duration:     {result['duration_days']} days")
    print(f"  Travelers:    {result['num_travelers']}")
    print(f"  Budget:       ${result['budget_usd']:,.0f}")
    print(f"  Flights found:{len(result['flights'])}")
    print(f"  Hotels found: {len(result['hotels'])}")
    print(f"  Activities:   {len(result['activities'])}")
    print(f"  Conflicts:    {len(result['conflicts'])}")
    print(f"  Itinerary:    {len(result['itinerary'])} days planned")

    bd = result.get("budget_breakdown", {})
    remaining = bd.get("remaining", 0)
    status = "✅ Within budget" if remaining >= 0 else f"⚠️ Over budget by ${abs(remaining):.0f}"
    print(f"  Budget status:{status}  (${bd.get('total_estimated',0):,.0f} estimated)")

    if result.get("conflicts"):
        print(f"\n  ⚠️  Conflicts detected & resolved:")
        for c in result["conflicts"]:
            print(f"     • {c.conflict_type}: {c.description[:60]}...")

    if result.get("error_log"):
        print(f"\n  ⚠️  Errors logged:")
        for e in result["error_log"]:
            print(f"     • {e}")

    print(f"\n  📄  PDF saved → {pdf_path}")
    print(f"{'='*60}\n")

    return result


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else None
    run(query)

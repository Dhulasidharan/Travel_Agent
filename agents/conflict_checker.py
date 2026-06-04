"""
agents/conflict_checker.py
───────────────────────────
LangGraph node: uses Groq LLM to detect conflicts between
user preferences and real-world data, then generates resolutions.
"""

import os
import json
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from state.travel_state import TravelState, Conflict


SYSTEM_PROMPT = """You are a travel conflict analyzer. Your job is to detect conflicts between a traveler's preferences and real-world travel conditions, then suggest resolutions.

Analyze the input and return ONLY a JSON array of conflict objects. Each object has:
{
  "conflict_type": "one of: crowd_vs_preference | budget_overrun | weather_risk | pace_too_aggressive | diet_restriction | visa_concern | other",
  "description": "Clear description of the conflict",
  "resolution": "Specific, actionable resolution recommendation"
}

Return an empty array [] if no conflicts found.
Return ONLY the JSON array, no markdown, no explanation."""


def conflict_checker(state: TravelState) -> TravelState:
    print("\n⚠️  [conflict_checker] Analyzing conflicts...")

    destination = state.get("destination", "")
    preferences = state.get("preferences", [])
    duration = state.get("duration_days", 7)
    activities = state.get("activities", [])
    budget_breakdown = state.get("budget_breakdown", {})
    travel_dates = state.get("travel_dates", {})
    num_travelers = state.get("num_travelers", 1)

    remaining = budget_breakdown.get("remaining", 0)
    total = budget_breakdown.get("total_budget", 0)
    activity_count = len(activities)

    context = f"""
Destination: {destination}
Travel dates: {travel_dates}
Duration: {duration} days
Travelers: {num_travelers}
User preferences: {preferences}
Number of activities found: {activity_count}
Budget remaining after estimates: ${remaining:.0f} of ${total:.0f}
Activities planned: {[a.name for a in activities[:5]]}
"""

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.2,
        api_key=os.getenv("GROQ_API_KEY"),
    )

    conflicts = []

    try:
        response = llm.invoke([
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=context),
        ])

        raw = response.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        parsed = json.loads(raw)

        for item in parsed:
            conflicts.append(Conflict(
                conflict_type=item.get("conflict_type", "other"),
                description=item.get("description", ""),
                resolution=item.get("resolution", ""),
            ))
            print(f"   🔴 {item.get('conflict_type')}: {item.get('description', '')[:60]}...")

    except Exception as e:
        print(f"   ⚠️  Conflict check error: {e}")
        # Add a rule-based fallback
        if remaining < 0:
            conflicts.append(Conflict(
                conflict_type="budget_overrun",
                description=f"Estimated trip cost exceeds budget by ${abs(remaining):.0f}",
                resolution="Consider budget accommodation, travel in shoulder season, or reduce activity spending.",
            ))

    if not conflicts:
        print("   ✅ No conflicts detected!")

    return {"conflicts": conflicts}

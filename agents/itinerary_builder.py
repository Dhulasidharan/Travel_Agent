"""
agents/itinerary_builder.py
────────────────────────────
LangGraph node: assembles a day-by-day itinerary from all subagent outputs
"""

import os
from datetime import datetime, timedelta
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from state.travel_state import TravelState, DayPlan, ActivityOption


def itinerary_builder(state: TravelState) -> TravelState:
    print("\n📅  [itinerary_builder] Building day-by-day itinerary...")

    destination = state.get("destination", "Unknown")
    duration = state.get("duration_days", 7)
    activities = state.get("activities", [])
    preferences = state.get("preferences", [])
    travel_dates = state.get("travel_dates", {})

    start_str = travel_dates.get("start", "flexible")

    # Parse start date
    try:
        if start_str != "flexible" and len(start_str) >= 7:
            start_date = datetime.strptime(start_str[:10], "%Y-%m-%d")
        else:
            start_date = datetime.now() + timedelta(days=30)
    except Exception:
        start_date = datetime.now() + timedelta(days=30)

    # Spread activities across days
    morning_acts = [a for a in activities if a.time_of_day == "morning"]
    afternoon_acts = [a for a in activities if a.time_of_day == "afternoon"]
    evening_acts = [a for a in activities if a.time_of_day == "evening"]

    # Pad lists if needed
    def cycle_extend(lst, n):
        if not lst:
            return [ActivityOption(
                name=f"Free time / Explore {destination}",
                city=destination, time_of_day="morning",
                duration_hours=2.0, cost_usd=0.0,
                weather_dependent=False, notes="Self-guided exploration"
            )] * n
        extended = []
        while len(extended) < n:
            extended.extend(lst)
        return extended[:n]

    morning_acts = cycle_extend(morning_acts, duration)
    afternoon_acts = cycle_extend(afternoon_acts, duration)
    evening_acts = cycle_extend(evening_acts, duration)

    itinerary = []
    for day_num in range(1, duration + 1):
        date = start_date + timedelta(days=day_num - 1)
        date_str = date.strftime("%A, %B %d %Y")

        # Day 1 and last day have special notes
        travel_note = ""
        if day_num == 1:
            travel_note = f"🛬 Arrival day — check in to hotel, light exploration only. Rest and recover from travel."
        elif day_num == duration:
            travel_note = f"🛫 Departure day — check out, pack, head to airport. Keep afternoon free for buffer."

        day_plan = DayPlan(
            day_number=day_num,
            date=date_str,
            city=destination,
            morning=[morning_acts[day_num - 1]],
            afternoon=[afternoon_acts[day_num - 1]],
            evening=[evening_acts[day_num - 1]],
            travel_note=travel_note,
        )
        itinerary.append(day_plan)

    print(f"   ✅ Built {len(itinerary)}-day itinerary for {destination}")

    return {"itinerary": itinerary}

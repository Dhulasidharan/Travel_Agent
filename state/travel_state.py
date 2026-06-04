"""
state/travel_state.py
─────────────────────
Central state object that flows through every LangGraph node.
Every agent reads from this and writes back to it.
"""

from typing import TypedDict, List, Optional
from dataclasses import dataclass, field


# ── Sub-models ──────────────────────────────────────────────────────────────

@dataclass
class FlightOption:
    airline: str
    origin: str
    destination: str
    departure_date: str
    price_usd: float
    duration_hours: float
    booking_url: str
    notes: str = ""

    def summary(self) -> str:
        return f"{self.airline} | {self.origin}→{self.destination} | ${self.price_usd} | {self.duration_hours}h"


@dataclass
class HotelOption:
    name: str
    city: str
    price_per_night_usd: float
    rating: float
    booking_url: str
    notes: str = ""

    def total_cost(self, nights: int) -> float:
        return self.price_per_night_usd * nights


@dataclass
class ActivityOption:
    name: str
    city: str
    time_of_day: str          # morning / afternoon / evening
    duration_hours: float
    cost_usd: float
    weather_dependent: bool
    notes: str = ""


@dataclass
class DayPlan:
    day_number: int
    date: str
    city: str
    morning: List[ActivityOption] = field(default_factory=list)
    afternoon: List[ActivityOption] = field(default_factory=list)
    evening: List[ActivityOption] = field(default_factory=list)
    travel_note: str = ""      # e.g. "Take Shinkansen to Kyoto (2.5h)"


@dataclass
class Conflict:
    conflict_type: str         # e.g. "crowd_vs_preference", "budget_overrun"
    description: str
    resolution: str


# ── Main State ───────────────────────────────────────────────────────────────

class TravelState(TypedDict):
    # ── Raw input ──
    raw_input: str

    # ── Parsed intent ──
    destination: str
    origin_city: str
    duration_days: int
    budget_usd: float
    travel_dates: dict                  # {"start": "2025-04-01", "end": "2025-04-10"}
    preferences: List[str]             # ["hate crowds", "love food", "vegetarian"]
    num_travelers: int

    # ── Subagent outputs ──
    flights: List[FlightOption]
    hotels: List[HotelOption]
    activities: List[ActivityOption]
    logistics_brief: str               # Free-text logistics summary

    # ── Processing ──
    budget_breakdown: dict             # {"flights": 1400, "hotels": 1200, ...}
    budget_remaining_usd: float
    conflicts: List[Conflict]

    # ── Final output ──
    itinerary: List[DayPlan]
    itinerary_pdf_path: Optional[str]

    # ── Control flow ──
    needs_revision: bool
    revision_reason: str
    approved: bool
    error_log: List[str]
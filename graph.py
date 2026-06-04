"""
graph.py
─────────
Full LangGraph StateGraph — all nodes wired up.

Flow:
  START
    → parse_intent
    → [flight_agent, hotel_agent, activity_agent, logistics_agent]  (parallel)
    → budget_tracker
    → conflict_checker
    → itinerary_builder
    → END
"""

from langgraph.graph import StateGraph, START, END
from state.travel_state import TravelState
from agents.parse_intent import parse_intent
from agents.flight_agent import flight_agent
from agents.hotel_agent import hotel_agent
from agents.activity_agent import activity_agent
from agents.logistics_agent import logistics_agent
from agents.budget_tracker import budget_tracker
from agents.conflict_checker import conflict_checker
from agents.itinerary_builder import itinerary_builder


def build_graph():
    graph = StateGraph(TravelState)

    # ── Register all nodes ────────────────────────────────────────────────────
    graph.add_node("parse_intent",       parse_intent)
    graph.add_node("flight_agent",       flight_agent)
    graph.add_node("hotel_agent",        hotel_agent)
    graph.add_node("activity_agent",     activity_agent)
    graph.add_node("logistics_agent",    logistics_agent)
    graph.add_node("budget_tracker",     budget_tracker)
    graph.add_node("conflict_checker",   conflict_checker)
    graph.add_node("itinerary_builder",  itinerary_builder)

    # ── Edges ─────────────────────────────────────────────────────────────────
    # 1. Start → parse intent
    graph.add_edge(START, "parse_intent")

    # 2. parse_intent → 4 subagents in parallel (fan-out)
    graph.add_edge("parse_intent",  "flight_agent")
    graph.add_edge("parse_intent",  "hotel_agent")
    graph.add_edge("parse_intent",  "activity_agent")
    graph.add_edge("parse_intent",  "logistics_agent")

    # 3. All 4 subagents → budget tracker (fan-in)
    graph.add_edge("flight_agent",    "budget_tracker")
    graph.add_edge("hotel_agent",     "budget_tracker")
    graph.add_edge("activity_agent",  "budget_tracker")
    graph.add_edge("logistics_agent", "budget_tracker")

    # 4. budget_tracker → conflict_checker → itinerary_builder → END
    graph.add_edge("budget_tracker",    "conflict_checker")
    graph.add_edge("conflict_checker",  "itinerary_builder")
    graph.add_edge("itinerary_builder", END)

    return graph.compile()


travel_graph = build_graph()

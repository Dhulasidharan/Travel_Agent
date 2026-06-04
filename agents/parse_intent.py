"""
agents/parse_intent.py
───────────────────────
Node 1: Parse Intent
Takes the user's raw text input and uses Groq LLM to extract
a structured TravelRequest object.

Input:  state["raw_input"]  →  e.g. "Plan a 10-day Japan trip in April for 2 people, $4000"
Output: fills destination, origin_city, duration_days, budget_usd, travel_dates,
        preferences, num_travelers into state
"""

import json
import os
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from state.travel_state import TravelState


# ── Prompt ────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are a travel intent parser. Extract structured travel information from the user's input.

Return ONLY valid JSON with these exact keys (no markdown, no explanation):
{
  "destination": "string — main destination country or city",
  "origin_city": "string — where the user is traveling FROM (infer if not stated, use 'Unknown' if truly unclear)",
  "duration_days": "integer — number of travel days",
  "budget_usd": "float — total budget in USD (convert if other currency mentioned)",
  "travel_dates": {
    "start": "YYYY-MM-DD or 'flexible'",
    "end":   "YYYY-MM-DD or 'flexible'"
  },
  "preferences": ["list", "of", "user", "preferences", "and", "constraints"],
  "num_travelers": "integer — number of people"
}

Rules:
- If budget is not mentioned, set budget_usd to 3000.0 as default
- If duration not mentioned, set duration_days to 7
- If num_travelers not mentioned, set num_travelers to 1
- Extract preferences like: "hate crowds", "love food", "vegetarian", "adventure", "luxury", "budget", etc.
- Never return anything except the JSON object
"""


# ── Node Function ─────────────────────────────────────────────────────────────

def parse_intent(state: TravelState) -> TravelState:
    """
    LangGraph node: Parse raw user input into structured travel request.
    """
    print("\n🔍 [parse_intent] Parsing user input...")
    print(f"   Input: '{state['raw_input']}'")

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,           # Zero temp = deterministic, structured output
        api_key=os.getenv("GROQ_API_KEY"),
    )

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=state["raw_input"]),
    ]

    try:
        response = llm.invoke(messages)
        raw_json = response.content.strip()

        # Strip markdown code fences if model adds them anyway
        if raw_json.startswith("```"):
            raw_json = raw_json.split("```")[1]
            if raw_json.startswith("json"):
                raw_json = raw_json[4:]
        raw_json = raw_json.strip()

        parsed = json.loads(raw_json)

        print(f"   ✅ Parsed destination:    {parsed.get('destination')}")
        print(f"   ✅ Parsed origin:         {parsed.get('origin_city')}")
        print(f"   ✅ Parsed duration:       {parsed.get('duration_days')} days")
        print(f"   ✅ Parsed budget:         ${parsed.get('budget_usd')}")
        print(f"   ✅ Parsed dates:          {parsed.get('travel_dates')}")
        print(f"   ✅ Parsed preferences:    {parsed.get('preferences')}")
        print(f"   ✅ Parsed num_travelers:  {parsed.get('num_travelers')}")

        return {
            "destination":    parsed.get("destination", "Unknown"),
            "origin_city":    parsed.get("origin_city", "Unknown"),
            "duration_days":  int(parsed.get("duration_days", 7)),
            "budget_usd":     float(parsed.get("budget_usd", 3000.0)),
            "travel_dates":   parsed.get("travel_dates", {"start": "flexible", "end": "flexible"}),
            "preferences":    parsed.get("preferences", []),
            "num_travelers":  int(parsed.get("num_travelers", 1)),
            "error_log":      state.get("error_log", []),
        }

    except json.JSONDecodeError as e:
        error_msg = f"parse_intent JSON decode error: {e} | Raw: {raw_json}"
        print(f"   ❌ {error_msg}")
        return {
            "destination":    "Unknown",
            "origin_city":    "Unknown",
            "duration_days":  7,
            "budget_usd":     3000.0,
            "travel_dates":   {"start": "flexible", "end": "flexible"},
            "preferences":    [],
            "num_travelers":  1,
            "error_log":      state.get("error_log", []) + [error_msg],
        }

    except Exception as e:
        error_msg = f"parse_intent unexpected error: {e}"
        print(f"   ❌ {error_msg}")
        return {
            "error_log": state.get("error_log", []) + [error_msg],
        }
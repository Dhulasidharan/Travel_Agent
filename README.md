# ✈ Autonomous Travel Planning Agent

An autonomous multi-agent AI system that takes a plain-English travel request and produces a complete day-by-day itinerary with flight options, hotel recommendations, activities, budget breakdown, conflict detection, and a downloadable PDF.

## Stack
- **LLM**: Groq (llama-3.3-70b) — free
- **Agent framework**: LangGraph + LangChain
- **Search**: Tavily API — free tier
- **Weather**: OpenWeatherMap — free tier
- **Currency**: ExchangeRate-API — free tier
- **UI**: Streamlit
- **PDF**: ReportLab

## Architecture

```
START → parse_intent
         ↓ (parallel fan-out)
    ┌────┬────┬──────────┬─────────┐
 flight hotel activity logistics
    └────┴────┴──────────┴─────────┘
         ↓ (merge)
     budget_tracker
         ↓
    conflict_checker   ← Groq LLM detects issues
         ↓
   itinerary_builder
         ↓
        END
```

## Setup

```bash
# 1. Clone and enter project
git clone <your-repo>
cd travel_agent

# 2. Install dependencies with uv
uv sync

# 3. Set API keys
cp .env.example .env
# Edit .env with your keys

# 4. Run CLI
uv run python main.py "Plan a 7-day Japan trip for 2 people, $4000"

# 5. Run Streamlit UI
uv run streamlit run app.py
```

## API Keys Needed

| API | Free Tier | URL |
|-----|-----------|-----|
| Groq | Free | console.groq.com |
| Tavily | 1000 searches/month | tavily.com |
| OpenWeatherMap | 1000 calls/day | openweathermap.org |
| ExchangeRate-API | 1500 req/month | exchangerate-api.com |

## Project Structure

```
travel_agent/
├── app.py                  # Streamlit UI
├── main.py                 # CLI runner
├── graph.py                # LangGraph wiring
├── state/
│   └── travel_state.py     # All data models (TypedDict)
├── agents/
│   ├── parse_intent.py     # Node 1: parse raw input
│   ├── flight_agent.py     # Node 2a: search flights
│   ├── hotel_agent.py      # Node 2b: search hotels
│   ├── activity_agent.py   # Node 2c: find activities
│   ├── logistics_agent.py  # Node 2d: visa/currency/transport
│   ├── budget_tracker.py   # Node 3: calculate costs
│   ├── conflict_checker.py # Node 4: detect & resolve issues
│   └── itinerary_builder.py# Node 5: build day-by-day plan
├── tools/
│   ├── flight_tool.py
│   ├── hotel_tool.py
│   ├── activity_tool.py
│   └── logistics_tool.py
└── utils/
    └── pdf_generator.py    # ReportLab PDF output
```

"""
tools/flight_tool.py
─────────────────────
Tavily-powered flight search tool.
Searches the web for flight options and parses results into FlightOption objects.
"""

import os
import re
from typing import List
from tavily import TavilyClient
from state.travel_state import FlightOption


def search_flights(origin: str, destination: str, date: str, num_travelers: int = 1) -> List[FlightOption]:
    """
    Search for flights using Tavily web search.
    Returns a list of FlightOption objects.
    """
    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    queries = [
        f"cheapest flights from {origin} to {destination} in {date} price USD",
        f"{origin} to {destination} flight deals {date} book online",
    ]

    all_results = []
    seen_airlines = set()

    for query in queries:
        try:
            response = client.search(
                query=query,
                search_depth="basic",
                max_results=5,
            )
            for r in response.get("results", []):
                content = r.get("content", "") + " " + r.get("title", "")
                url = r.get("url", "")
                flight = _parse_flight_from_text(content, url, origin, destination, date)
                if flight and flight.airline not in seen_airlines:
                    seen_airlines.add(flight.airline)
                    all_results.append(flight)
        except Exception as e:
            print(f"   ⚠️  Flight search query failed: {e}")
            continue

    # If we couldn't parse real prices, create realistic estimates
    if not all_results:
        all_results = _fallback_flight_estimates(origin, destination, date, num_travelers)

    return all_results[:5]  # Return top 5


def _parse_flight_from_text(text: str, url: str, origin: str, destination: str, date: str) -> FlightOption | None:
    """Try to extract flight info from search result text."""
    text_lower = text.lower()

    # Extract price
    price = None
    price_patterns = [
        r'\$\s*(\d{2,4}(?:\.\d{2})?)',
        r'USD\s*(\d{2,4})',
        r'(\d{2,4})\s*(?:USD|dollars)',
        r'from\s+\$(\d{2,4})',
        r'price[:\s]+\$(\d{2,4})',
    ]
    for pattern in price_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            val = float(match.group(1))
            if 50 < val < 15000:  # Sanity check
                price = val
                break

    if not price:
        return None

    # Detect airline
    airlines = {
        "indigo": "IndiGo", "air india": "Air India", "spicejet": "SpiceJet",
        "vistara": "Vistara", "emirates": "Emirates", "qatar": "Qatar Airways",
        "lufthansa": "Lufthansa", "british airways": "British Airways",
        "singapore airlines": "Singapore Airlines", "ana": "ANA",
        "japan airlines": "Japan Airlines", "jal": "Japan Airlines",
        "air france": "Air France", "klm": "KLM", "turkish": "Turkish Airlines",
        "cathay": "Cathay Pacific", "thai": "Thai Airways",
        "united": "United Airlines", "delta": "Delta", "american": "American Airlines",
        "southwest": "Southwest", "air asia": "AirAsia", "jetstar": "Jetstar",
    }

    detected_airline = "Various Airlines"
    for key, name in airlines.items():
        if key in text_lower:
            detected_airline = name
            break

    # Detect booking site for URL
    booking_url = url if url else f"https://www.skyscanner.com/flights/{origin.lower()}/{destination.lower()[:3]}/{date}"

    # Estimate duration based on common routes
    duration = _estimate_duration(origin, destination)

    return FlightOption(
        airline=detected_airline,
        origin=origin,
        destination=destination,
        departure_date=date,
        price_usd=price,
        duration_hours=duration,
        booking_url=booking_url,
        notes="Price from web search — verify before booking",
    )


def _estimate_duration(origin: str, destination: str) -> float:
    """Rough flight duration estimates for common routes."""
    origin_lower = origin.lower()
    dest_lower = destination.lower()

    long_haul = ["japan", "tokyo", "osaka", "usa", "new york", "london", "paris",
                 "australia", "sydney", "brazil", "canada", "toronto"]
    medium_haul = ["dubai", "singapore", "bangkok", "bali", "indonesia",
                   "malaysia", "kuala lumpur", "hong kong", "seoul", "beijing"]

    for city in long_haul:
        if city in dest_lower or city in origin_lower:
            return 10.5

    for city in medium_haul:
        if city in dest_lower or city in origin_lower:
            return 5.5

    return 3.0  # Default short-medium haul


def _fallback_flight_estimates(origin: str, destination: str, date: str, num_travelers: int) -> List[FlightOption]:
    """Generate realistic flight estimates when search returns no prices."""
    duration = _estimate_duration(origin, destination)

    # Price based on duration
    if duration > 8:
        base_prices = [680, 890, 1150]
        airlines = ["Emirates", "Qatar Airways", "Singapore Airlines"]
    elif duration > 4:
        base_prices = [320, 450, 590]
        airlines = ["IndiGo", "Air Asia", "Vistara"]
    else:
        base_prices = [120, 180, 240]
        airlines = ["IndiGo", "SpiceJet", "Air India"]

    results = []
    for i, (airline, price) in enumerate(zip(airlines, base_prices)):
        results.append(FlightOption(
            airline=airline,
            origin=origin,
            destination=destination,
            departure_date=date,
            price_usd=float(price),
            duration_hours=duration + (i * 0.5),
            booking_url=f"https://www.skyscanner.com/flights/{origin[:3].lower()}/{destination[:3].lower()}/{date}",
            notes="Estimated price — search live on Skyscanner for exact fares",
        ))
    return results

"""
tools/hotel_tool.py
────────────────────
Tavily-powered hotel search tool.
"""

import os
import re
from typing import List
from tavily import TavilyClient
from state.travel_state import HotelOption


def search_hotels(city: str, check_in: str, check_out: str, budget_per_night: float = 150.0) -> List[HotelOption]:
    """Search for hotels in a city using Tavily."""
    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    queries = [
        f"best hotels in {city} price per night USD {check_in}",
        f"{city} hotel deals affordable booking {check_in}",
    ]

    all_results = []
    seen_hotels = set()

    for query in queries:
        try:
            response = client.search(query=query, search_depth="basic", max_results=5)
            for r in response.get("results", []):
                content = r.get("content", "") + " " + r.get("title", "")
                url = r.get("url", "")
                hotel = _parse_hotel_from_text(content, url, city)
                if hotel and hotel.name not in seen_hotels:
                    seen_hotels.add(hotel.name)
                    all_results.append(hotel)
        except Exception as e:
            print(f"   ⚠️  Hotel search failed: {e}")
            continue

    if not all_results:
        all_results = _fallback_hotel_estimates(city, budget_per_night)

    # Sort by price and return top 5
    all_results.sort(key=lambda h: h.price_per_night_usd)
    return all_results[:5]


def _parse_hotel_from_text(text: str, url: str, city: str) -> HotelOption | None:
    price = None
    price_patterns = [
        r'\$\s*(\d{2,4})(?:\s*(?:per|/)\s*night)?',
        r'(\d{2,4})\s*(?:USD|dollars)(?:\s*(?:per|/)\s*night)?',
        r'(?:from|starting at)\s+\$(\d{2,4})',
        r'night[:\s]+\$(\d{2,4})',
    ]
    for pattern in price_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            val = float(match.group(1))
            if 10 < val < 2000:
                price = val
                break

    if not price:
        return None

    # Try to get hotel name from title-like text
    name_match = re.search(r'([A-Z][a-zA-Z\s]{3,30}(?:Hotel|Inn|Resort|Lodge|Hostel|Suites|Palace|Marriott|Hilton|Hyatt|Sheraton|Radisson))', text)
    hotel_name = name_match.group(1).strip() if name_match else f"Hotel in {city}"

    rating_match = re.search(r'(\d\.?\d?)\s*(?:stars?|/5|out of 5)', text, re.IGNORECASE)
    rating = float(rating_match.group(1)) if rating_match else 3.8

    booking_url = url if url else f"https://www.booking.com/searchresults.html?ss={city.replace(' ', '+')}"

    return HotelOption(
        name=hotel_name,
        city=city,
        price_per_night_usd=price,
        rating=min(rating, 5.0),
        booking_url=booking_url,
        notes="Price from web search — verify on Booking.com",
    )


def _fallback_hotel_estimates(city: str, budget_per_night: float) -> List[HotelOption]:
    """Generate realistic hotel estimates."""
    # Adjust for expensive cities
    expensive_cities = ["tokyo", "paris", "london", "new york", "singapore", "zurich", "sydney"]
    multiplier = 1.5 if any(c in city.lower() for c in expensive_cities) else 1.0

    options = [
        HotelOption(
            name=f"Budget Guesthouse {city}",
            city=city, price_per_night_usd=round(45 * multiplier, 0),
            rating=3.4, booking_url=f"https://www.booking.com/searchresults.html?ss={city.replace(' ', '+')}",
            notes="Budget option — shared facilities possible",
        ),
        HotelOption(
            name=f"City Center Hotel {city}",
            city=city, price_per_night_usd=round(90 * multiplier, 0),
            rating=4.0, booking_url=f"https://www.booking.com/searchresults.html?ss={city.replace(' ', '+')}",
            notes="Mid-range, good location",
        ),
        HotelOption(
            name=f"Premium Hotel {city}",
            city=city, price_per_night_usd=round(160 * multiplier, 0),
            rating=4.5, booking_url=f"https://www.booking.com/searchresults.html?ss={city.replace(' ', '+')}",
            notes="Comfort and convenience",
        ),
    ]
    return options

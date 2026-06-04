"""
tools/logistics_tool.py
────────────────────────
Logistics research: visa info, currency conversion, local transport.
Uses Tavily for visa/transport info + ExchangeRate-API for currency.
"""

import os
import requests
from tavily import TavilyClient


def get_logistics(destination: str, origin_city: str, duration_days: int, budget_usd: float) -> str:
    """
    Gather logistics info: visa requirements, currency, local transport.
    Returns a formatted string summary.
    """
    sections = []

    # 1. Currency info
    currency_info = _get_currency_info(destination)
    sections.append(currency_info)

    # 2. Visa + transport via Tavily
    travel_info = _get_travel_info(destination, origin_city)
    sections.append(travel_info)

    # 3. Practical tips
    tips = _get_practical_tips(destination, duration_days)
    sections.append(tips)

    return "\n\n".join(sections)


def _get_currency_info(destination: str) -> str:
    """Get currency conversion info."""
    # Map destination to currency code
    currency_map = {
        "japan": ("JPY", "¥"), "tokyo": ("JPY", "¥"), "osaka": ("JPY", "¥"),
        "france": ("EUR", "€"), "paris": ("EUR", "€"),
        "germany": ("EUR", "€"), "italy": ("EUR", "€"), "spain": ("EUR", "€"),
        "uk": ("GBP", "£"), "london": ("GBP", "£"),
        "india": ("INR", "₹"), "thailand": ("THB", "฿"), "bangkok": ("THB", "฿"),
        "indonesia": ("IDR", "Rp"), "bali": ("IDR", "Rp"),
        "singapore": ("SGD", "S$"), "malaysia": ("MYR", "RM"),
        "australia": ("AUD", "A$"), "sydney": ("AUD", "A$"),
        "canada": ("CAD", "C$"), "mexico": ("MXN", "$"),
        "brazil": ("BRL", "R$"), "uae": ("AED", "د.إ"), "dubai": ("AED", "د.إ"),
        "vietnam": ("VND", "₫"), "korea": ("KRW", "₩"), "seoul": ("KRW", "₩"),
        "china": ("CNY", "¥"), "beijing": ("CNY", "¥"),
    }

    dest_lower = destination.lower()
    currency_code, symbol = "USD", "$"
    for key, (code, sym) in currency_map.items():
        if key in dest_lower:
            currency_code, symbol = code, sym
            break

    # Try ExchangeRate API
    api_key = os.getenv("EXCHANGERATE_API_KEY")
    rate_info = ""

    if api_key and api_key != "your_exchangerate_key_here":
        try:
            url = f"https://v6.exchangerate-api.com/v6/{api_key}/pair/USD/{currency_code}"
            resp = requests.get(url, timeout=5)
            data = resp.json()
            if data.get("result") == "success":
                rate = data["conversion_rate"]
                rate_info = f"  • Exchange rate: 1 USD = {symbol}{rate:,.2f} {currency_code}"
        except Exception:
            pass

    if not rate_info:
        common_rates = {"JPY": 149.5, "EUR": 0.92, "GBP": 0.79, "INR": 83.1,
                        "THB": 35.2, "IDR": 15650, "SGD": 1.34, "AUD": 1.53,
                        "MYR": 4.72, "KRW": 1325, "VND": 24500}
        rate = common_rates.get(currency_code, 1.0)
        rate_info = f"  • Exchange rate (approx): 1 USD = {symbol}{rate:,.2f} {currency_code}"

    return f"""💱 CURRENCY & MONEY:
  • Local currency: {currency_code} ({symbol})
{rate_info}
  • Tip: Notify your bank before travel. Use ATMs at airports for best rates.
  • Carry some local cash for markets and small vendors."""


def _get_travel_info(destination: str, origin: str) -> str:
    """Get visa and transport info using Tavily."""
    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    visa_info = "  • Check visa requirements at your country's embassy website or Sherpa."
    transport_info = "  • Research local transport options (metro, bus, taxi apps) on arrival."

    try:
        result = client.search(
            query=f"visa requirements {destination} for tourists 2024 how to apply",
            search_depth="basic", max_results=3
        )
        for r in result.get("results", []):
            content = r.get("content", "")[:300]
            if "visa" in content.lower() and len(content) > 50:
                visa_info = f"  • {content[:200].strip()}..."
                break
    except Exception:
        pass

    try:
        result = client.search(
            query=f"local transportation guide {destination} metro bus tourist tips",
            search_depth="basic", max_results=3
        )
        for r in result.get("results", []):
            content = r.get("content", "")[:300]
            if len(content) > 50:
                transport_info = f"  • {content[:200].strip()}..."
                break
    except Exception:
        pass

    return f"""🛂 VISA & ENTRY:
{visa_info}
  • Always check official government sources for up-to-date requirements.

🚇 LOCAL TRANSPORT:
{transport_info}"""


def _get_practical_tips(destination: str, duration_days: int) -> str:
    """Generate practical travel tips."""
    dest_lower = destination.lower()

    # Japan-specific tips
    if any(x in dest_lower for x in ["japan", "tokyo", "osaka", "kyoto"]):
        special = "  • Get a JR Pass if visiting multiple cities — saves significantly on Shinkansen.\n  • IC Card (Suica/Pasmo) for local trains and convenience stores.\n  • Many places still cash-only."
    elif any(x in dest_lower for x in ["bali", "indonesia"]):
        special = "  • Get travel insurance — motorbike accidents common.\n  • Use Gojek/Grab apps for cheap rides.\n  • Bargain at markets, fixed prices at malls."
    elif any(x in dest_lower for x in ["france", "paris"]):
        special = "  • Metro day passes save money over single tickets.\n  • Many museums free on first Sunday of the month.\n  • Carry a reusable water bottle — free fountains everywhere."
    elif any(x in dest_lower for x in ["thailand", "bangkok"]):
        special = "  • BTS Skytrain + MRT cover most tourist areas.\n  • Grab app for rides (avoid tuk-tuks for long distances).\n  • Respect dress codes at temples."
    else:
        special = f"  • Research local SIM cards — often cheaper than roaming.\n  • Download offline maps (Google Maps / Maps.me) before arrival.\n  • Keep digital copies of all documents."

    return f"""📋 PRACTICAL TIPS:
{special}
  • Travel insurance strongly recommended for {duration_days}+ day trips.
  • Emergency number: Research local emergency numbers before departure.
  • Download translation app (Google Translate with offline language pack)."""

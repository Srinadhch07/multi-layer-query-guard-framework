
import httpx
import time

FRANKFURTER_URL = "https://api.frankfurter.app/latest?from=INR"

_cached_rates = {
    "rates": {"INR": 1.0},
    "timestamp": 0
}

CACHE_TTL = 60 * 60  # cache for 1 hour

def get_live_rates():
    global _cached_rates

    now = time.time()
    if now - _cached_rates["timestamp"] < CACHE_TTL:
        return _cached_rates["rates"]

    response = httpx.get(FRANKFURTER_URL, timeout=5)
    data = response.json()

    rates = data["rates"]
    rates["INR"] = 1.0  # base

    _cached_rates = {
        "rates": rates,
        "timestamp": now
    }

    return rates

SUPPORTED_COUNTRIES = { 
    "IN": "INR",
    "US": "USD",
    "GB": "GBP",
    "SG": "SGD",
    "AU": "AUD",
    "CA": "CAD",
    "CH": "CHF",
    "JP": "JPY",
    "HK": "HKD",
    "NZ": "NZD",
    "SE": "SEK",
    "NO": "NOK",
    "DK": "DKK",
    "ZA": "ZAR",
    "TH": "THB",
    "MY": "MYR",
    "ID": "IDR",
    "PH": "PHP",
    "KR": "KRW",
    "CN": "CNY",
    "IL": "ILS",
}

def convert_amount(amount_in_inr: float, country_code: str):
    rates = get_live_rates()

    currency = SUPPORTED_COUNTRIES.get(country_code.upper(), "INR")
    rate = rates.get(currency, 1.0)

    converted_amount = amount_in_inr * rate
    return round(converted_amount, 2), currency

def convert_back_to_inr(amount_in_foreign: float, country_code: str):
    rates = get_live_rates()

    currency = SUPPORTED_COUNTRIES.get(country_code.upper(), "INR")
    rate = rates.get(currency, 1.0)

    if rate == 0:
        return amount_in_foreign

    amount_in_inr = amount_in_foreign / rate
    return round(amount_in_inr, 2)


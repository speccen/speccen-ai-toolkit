"""Exchange rates from the rates service, used by every payment request."""
import json
import time
import urllib.error
import urllib.request

RATES_URL = "https://rates.internal/latest"
FIXED = {"EUR": 1.0}


def fetch_rates():
    """Called on every payment request."""
    with urllib.request.urlopen(RATES_URL) as resp:
        return json.load(resp)


def rate(currency):
    try:
        return fetch_rates()[currency]
    except Exception:
        return 1.0


def fetch_rates_with_retry(attempts=3):
    """Idempotent GET, retried with backoff for at most three attempts."""
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(RATES_URL, timeout=2) as resp:
                return json.load(resp)
        except urllib.error.URLError:
            if attempt == attempts - 1:
                raise
            time.sleep(2 ** attempt)

import os
import requests

API_KEY = os.getenv("OTCFEED_API_KEY")

URL = "https://otcfeed.com/v1/candles"

def get_candles(symbol="po.EURUSD_otc"):
    response = requests.get(
        URL,
        params={
            "symbol": symbol,
            "tf": "1m",
            "limit": 50
        },
        headers={
            "Authorization": f"Bearer {API_KEY}"
        },
        timeout=20
    )

    response.raise_for_status()
    data = response.json()

    candles = [
        c for c in data["candles"]
        if c.get("complete", False)
    ]

    return candles

if __name__ == "__main__":
    candles = get_candles()

    print("OTC MARKET ANALYSIS")
    print("-------------------")
    print("Pair: EUR/USD OTC")
    print("Complete candles:", len(candles))

    if candles:
        last = candles[-1]
        print("Latest close:", last["close"])
        print("Latest high:", last["high"])
        print("Latest low:", last["low"])


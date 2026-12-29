def ema(values, period):
    result = []
    multiplier = 2 / (period + 1)

    current = sum(values[:period]) / period
    result.append(current)

    for price in values[period:]:
        current = (price - current) * multiplier + current
        result.append(current)

    return result


def rsi(values, period=14):
    changes = [
        values[i] - values[i - 1]
        for i in range(1, len(values))
    ]

    gains = [max(x, 0) for x in changes]
    losses = [abs(min(x, 0)) for x in changes]

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    if avg_loss == 0:
        return 100

    return 100 - (100 / (1 + avg_gain / avg_loss))


def analyze(prices):
    if len(prices) < 30:
        return "WAIT", "Not enough candles"

    fast = ema(prices, 9)[-1]
    slow = ema(prices, 21)[-1]
    momentum = rsi(prices)

    if fast > slow and momentum > 55:
        return "HIGHER", f"EMA bullish | RSI {momentum:.1f}"

    if fast < slow and momentum < 45:
        return "LOWER", f"EMA bearish | RSI {momentum:.1f}"

    return "WAIT", f"No clear trend | RSI {momentum:.1f}"


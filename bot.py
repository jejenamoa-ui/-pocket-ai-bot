import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

import os
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
from market import get_candles
from signals import analyze

PAIRS = {
    "EURUSD": ("EUR/USD OTC", "po.EURUSD_otc"),
    "GBPUSD": ("GBP/USD OTC", "po.GBPUSD_otc"),
    "USDJPY": ("USD/JPY OTC", "po.USDJPY_otc"),
    "AUDUSD": ("AUD/USD OTC", "po.AUDUSD_otc"),
    "EURGBP": ("EUR/GBP OTC", "po.EURGBP_otc")
}

EXPIRIES = {
    "5": "5 sec", "10": "10 sec",
    "15": "15 sec", "20": "20 sec",
    "30": "30 sec", "45": "45 sec",
    "60": "1 min", "120": "2 min",
    "180": "3 min", "300": "5 min",
    "600": "10 min", "900": "15 min"
}


def pair_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(name, callback_data=f"pair_{code}")]
        for code, (name, symbol) in PAIRS.items()
    ])


def expiry_keyboard():
    keys = list(EXPIRIES.keys())
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                EXPIRIES[k], callback_data=f"signal_{k}"
            )
            for k in keys[i:i + 3]
        ]
        for i in range(0, len(keys), 3)
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["pair"] = "EURUSD"

    await update.message.reply_text(
        "🤖 POCKET AI TRADING BOT\n\n"
        "💱 SELECT YOUR CURRENCY PAIR:",
        reply_markup=pair_keyboard()
    )

    signal_message = await update.message.reply_text(
        "📊 SIGNAL AREA\n\n"
        "Choose an expiry below to get your first signal.",
        reply_markup=expiry_keyboard()
    )

    context.user_data["signal_message_id"] = signal_message.message_id
    context.user_data["signal_chat_id"] = signal_message.chat_id


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    # Currency selection edits ONLY the dashboard
    if data.startswith("pair_"):
        code = data[5:]

        if code not in PAIRS:
            return

        context.user_data["pair"] = code

        await query.edit_message_text(
            "🤖 POCKET AI TRADING BOT\n\n"
            f"💱 SELECTED PAIR: {PAIRS[code][0]}\n"
            "Choose a pair whenever you want.",
            reply_markup=pair_keyboard()
        )
        return

    # Expiry selection edits ONLY the signal message
    if data.startswith("signal_"):
        seconds = data[7:]

        if seconds not in EXPIRIES:
            return

        code = context.user_data.get("pair", "EURUSD")
        name, symbol = PAIRS[code]

        await query.edit_message_text(
            f"📡 ANALYSING {name}\n"
            f"⏱ EXPIRY: {EXPIRIES[seconds]}\n\n"
            "Please wait...",
            reply_markup=expiry_keyboard()
        )

        try:
            candles = await asyncio.to_thread(get_candles, symbol)
            prices = [float(c["close"]) for c in candles]
            direction, reason = analyze(prices)

            warning = ""
            if int(seconds) < 60:
                warning = (
                    "\n⚠️ Experimental: market data uses "
                    "1-minute candles, not 5-second prices."
                )

            result = (
                "📊 FRESH SIGNAL\n\n"
                f"💱 Pair: {name}\n"
                f"⏱ Expiry: {EXPIRIES[seconds]}\n\n"
                f"🎯 Direction: {direction}\n"
                f"📈 Analysis: {reason}\n"
                f"🕯 Candles: {len(candles)}\n"
                f"{warning}\n\n"
                "👇 Choose another expiry for a new signal."
            )

        except Exception as error:
            result = (
                f"❌ MARKET DATA ERROR\n\n{error}\n\n"
                "Choose another expiry to try again."
            )

        await query.edit_message_text(
            result,
            reply_markup=expiry_keyboard()
        )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🟢 Telegram connected\n"
        "🟢 OTCFeed configured\n"
        "🟢 Signal engine ready"
    )


app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("status", status))
app.add_handler(CallbackQueryHandler(menu))

print("Pocket AI Trading Bot starting...")
app.run_polling()

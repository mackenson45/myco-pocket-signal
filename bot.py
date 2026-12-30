
import os
import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

TOKEN = (os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()



def ema(values, period):
    multiplier = 2 / (period + 1)
    result = values[0]
    for value in values[1:]:
        result = value * multiplier + result * (1 - multiplier)
    return result


def calculate_rsi(prices, period=14):
    changes = [
        prices[i] - prices[i - 1]
        for i in range(1, len(prices))
    ]
    gains = [max(x, 0) for x in changes[-period:]]
    losses = [max(-x, 0) for x in changes[-period:]]

    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period

    if avg_loss == 0:
        return 100

    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 MYCO POCKET SIGNAL\n\n"
        "Byenveni!\n\n"
        "Voye /analyze pou analize pri yo.\n"
        "Voye /help pou èd."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📊 Kijan pou itilize bot la:\n\n"
        "1. Ekri /analyze\n"
        "2. Voye omwen 35 pri fèmti, separe ak vigil.\n"
        "Egzanp: 1.0820, 1.0825, 1.0830...\n\n"
        "Bot la ap analize RSI, EMA 9/21 ak MACD.\n"
        "Sa pa garanti rezilta nan tranzaksyon."
    )


async def analyze(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📈 Voye omwen 35 pri fèmti, separe ak vigil."
    )


async def prices(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        values = [
            float(x.strip())
            for x in update.message.text.split(",")
        ]

        if len(values) < 35:
            await update.message.reply_text(
                "⚠️ Mwen bezwen omwen 35 pri."
            )
            return

        rsi = calculate_rsi(values)
        ema9 = ema(values, 9)
        ema21 = ema(values, 21)

        ema12_series = []
        ema26_series = []

        for i in range(len(values)):
            ema12_series.append(ema(values[:i+1], 12))
            ema26_series.append(ema(values[:i+1], 26))

        macd_values = [
            a - b for a, b in zip(ema12_series, ema26_series)
        ]
        macd = macd_values[-1]
        signal = ema(macd_values, 9)

        if ema9 > ema21 and macd > signal and rsi < 70:
            direction = "🟢 CALL"
        elif ema9 < ema21 and macd < signal and rsi > 30:
            direction = "🔴 PUT"
        else:
            direction = "🟡 WAIT"

        result = (
            "🤖 MYCO POCKET SIGNAL\n\n"
            f"📊 RSI: {rsi:.2f}\n"
            f"EMA 9: {ema9:.6f}\n"
            f"EMA 21: {ema21:.6f}\n"
            f"MACD: {macd:.6f}\n"
            f"Signal: {signal:.6f}\n\n"
            f"📍 Analiz: {direction}\n\n"
            "⚠️ Analiz endikatè sèlman. "
            "Li pa yon garanti pwofi."
        )

        await update.message.reply_text(result)

    except ValueError:
        await update.message.reply_text(
            "⚠️ Tanpri voye pri yo an chif, separe ak vigil."
        )


def main():
    if not TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN pa konfigire.")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("analyze", analyze))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, prices)
    )

    print("MYCO POCKET SIGNAL ap mache...")
    app.run_polling()


if __name__ == "__main__":
    main()

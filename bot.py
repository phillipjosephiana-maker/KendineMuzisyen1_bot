import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from sports_skills import football

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Telegram Bot Token (set in Railway environment variables)
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN environment variable is not set!")


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    await update.message.reply_text(
        "⚽ Welcome to the Football Live Score Bot!\n\n"
        "Available commands:\n"
        "/live - Show currently live matches\n"
        "/today - Show today's fixtures and scores\n"
        "/help - Show this help message"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    await update.message.reply_text(
        "⚽ *Football Bot Commands*\n\n"
        "/live - Currently live matches with scores\n"
        "/today - Today's matches (all statuses)\n"
        "/help - This message",
        parse_mode="Markdown"
    )


async def live_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /live command - fetch live matches"""
    await update.message.reply_text("🔍 Fetching live matches...")

    try:
        # Fetch live football matches using sports-skills (no API key needed)
        result = football.get_daily_schedule(date=None, live_only=True)

        if not result or not result.get("data"):
            await update.message.reply_text("📭 No live matches at the moment.")
            return

        events = result["data"].get("events", [])
        if not events:
            await update.message.reply_text("📭 No live matches at the moment.")
            return

        lines = ["🔴 *LIVE MATCHES* 🔴\n"]
        for event in events[:20]:  # Limit to 20 matches to avoid message too long
            home = event.get("home_team", "Unknown")
            away = event.get("away_team", "Unknown")
            home_score = event.get("home_score", 0)
            away_score = event.get("away_score", 0)
            minute = event.get("minute", "")
            league = event.get("league", "")

            line = f"⚽ *{home}* {home_score} - {away_score} *{away}*"
            if minute:
                line += f" ({minute}')"
            if league:
                line += f"\n   _{league}_"
            lines.append(line)

        await update.message.reply_text("\n\n".join(lines), parse_mode="Markdown")

    except Exception as e:
        logger.error(f"Error fetching live matches: {e}")
        await update.message.reply_text(
            "❌ Failed to fetch live matches. Please try again later."
        )


async def today_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /today command - fetch today's matches"""
    await update.message.reply_text("🔍 Fetching today's matches...")

    try:
        # Fetch today's football schedule
        result = football.get_daily_schedule(date=None)

        if not result or not result.get("data"):
            await update.message.reply_text("📭 No matches scheduled for today.")
            return

        events = result["data"].get("events", [])
        if not events:
            await update.message.reply_text("📭 No matches scheduled for today.")
            return

        lines = ["📅 *TODAY'S MATCHES* 📅\n"]
        for event in events[:25]:  # Limit to 25 matches
            home = event.get("home_team", "Unknown")
            away = event.get("away_team", "Unknown")
            home_score = event.get("home_score")
            away_score = event.get("away_score")
            status = event.get("status", "")
            league = event.get("league", "")

            if home_score is not None and away_score is not None:
                score_str = f"{home_score} - {away_score}"
            else:
                score_str = "vs"

            line = f"⚽ *{home}* {score_str} *{away}*"
            if status:
                line += f" [{status}]"
            if league:
                line += f"\n   _{league}_"
            lines.append(line)

        await update.message.reply_text("\n\n".join(lines), parse_mode="Markdown")

    except Exception as e:
        logger.error(f"Error fetching today's matches: {e}")
        await update.message.reply_text(
            "❌ Failed to fetch today's matches. Please try again later."
        )


def main():
    """Start the bot using long polling (no webhook needed for Railway)"""
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("live", live_command))
    app.add_handler(CommandHandler("today", today_command))

    logger.info("Bot started with long polling...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv
from agents.writer_agent import write_section

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📚 AI Book Empire Online.\n\nCommands:\n/writebook"
    )

async def writebook(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✍️ Writing first section...")
    
    topic = "How to build discipline and focus"
    content = await write_section(topic)
    
    # Limit to 4000 characters for Telegram
    if len(content) > 4000:
        content = content[:3997] + "..."
    
    await update.message.reply_text(content)

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("writebook", writebook))

print("Bot running...")

app.run_polling()

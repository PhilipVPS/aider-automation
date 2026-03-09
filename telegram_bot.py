import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

from main import ask_ai

load_dotenv()

TOKEN = os.getenv("8726531866:AAHsNwLd76b4J7QN40x4iLiXoM9Mg08w_BI
")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📚 AI Book Agent is ready!")


async def write(update: Update, context: ContextTypes.DEFAULT_TYPE):

    prompt = " ".join(context.args)

    if not prompt:
        await update.message.reply_text("Usage:\n/write book topic")
        return

    await update.message.reply_text("✍️ Writing... please wait")

    result = ask_ai(prompt)

    await update.message.reply_text(result[:4000])


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("write", write))

print("Bot running...")

app.run_polling()

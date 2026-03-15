import os
import aiofiles
from pathlib import Path
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv
from agents.writer_agent import write_section
from agents.critic_agent import critic_section

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📚 AI Book Empire Online.\n\nCommands:\n/writebook"
    )

async def writebook(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✍️ Writing Albert Einstein biography...")
    
    topic = "Albert Einstein biography"
    content = await write_section(topic)
    
    # Send first 500 words to Telegram
    first_500_words = " ".join(content.split()[:500])
    if len(first_500_words) > 4000:
        first_500_words = first_500_words[:3997] + "..."
    
    await update.message.reply_text(f"📖 First draft (500 words):\n\n{first_500_words}")
    
    # Critique the content
    await update.message.reply_text("🔍 Analyzing content quality...")
    critique = await critic_section(content)
    
    # Check if revision is needed (any score below 8)
    needs_revision = any(score < 8 for score in [critique.get("clarity", 10), 
                                                 critique.get("accuracy", 10), 
                                                 critique.get("engagement", 10), 
                                                 critique.get("overall", 10)])
    
    if needs_revision:
        await update.message.reply_text(f"⚠️ Issues found: {critique.get('notes', 'Quality concerns')}")
        await update.message.reply_text("✏️ Rewriting to address issues...")
        
        # Rewrite with improvement notes
        revision_topic = f"{topic}. Please improve: {critique.get('notes', '')}"
        content = await write_section(revision_topic)
        
        await update.message.reply_text("✅ Revised version completed!")
    else:
        await update.message.reply_text(f"✅ Quality check passed! Scores: Clarity: {critique.get('clarity', 'N/A')}, Accuracy: {critique.get('accuracy', 'N/A')}, Engagement: {critique.get('engagement', 'N/A')}")
    
    # Save to file
    book_dir = Path("books/Albert_Einstein")
    book_dir.mkdir(parents=True, exist_ok=True)
    
    async with aiofiles.open(book_dir / "chapter1.txt", "w", encoding="utf-8") as f:
        await f.write(content)
    
    await update.message.reply_text("💾 Saved to books/Albert_Einstein/chapter1.txt")
    
    # Send final content (limited to 4000 chars)
    if len(content) > 4000:
        content = content[:3997] + "..."
    
    await update.message.reply_text(f"📚 Final chapter:\n\n{content}")

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("writebook", writebook))

print("Bot running...")

app.run_polling()

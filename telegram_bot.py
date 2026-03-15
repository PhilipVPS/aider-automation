import os
import asyncio
import aiofiles
from pathlib import Path
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv
from agents.writer_agent import write_section
from agents.critic_agent import critic_section
from agents.rewriter_agent import rewrite_section

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Global state for autonomous operation
book_state = {
    "current_chapter": 0,
    "current_section": 0,
    "total_chapters": 10,
    "sections_per_chapter": 5,
    "is_writing": False,
    "book_outline": [
        "Early Life and Education",
        "The Patent Office Years", 
        "Special Theory of Relativity",
        "General Theory of Relativity",
        "Nobel Prize and Fame",
        "Personal Life and Relationships",
        "Political Views and Activism",
        "Later Scientific Work",
        "Legacy and Impact",
        "Final Years and Death"
    ]
}

async def safe_send_message(update_or_chat_id, text, context=None):
    """Safely send message with length limits and error handling"""
    try:
        if len(text) > 4000:
            text = text[:3997] + "..."
        
        if isinstance(update_or_chat_id, Update):
            await update_or_chat_id.message.reply_text(text)
        else:
            await context.bot.send_message(chat_id=update_or_chat_id, text=text)
    except Exception as e:
        print(f"Error sending message: {e}")

async def retry_with_backoff(func, *args, max_retries=3, **kwargs):
    """Retry function with exponential backoff"""
    for attempt in range(max_retries):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            wait_time = 2 ** attempt
            print(f"Attempt {attempt + 1} failed: {e}. Retrying in {wait_time}s...")
            await asyncio.sleep(wait_time)

async def write_complete_section(chapter_title, section_num, chat_id, context):
    """Write, critique, and potentially rewrite a complete section"""
    try:
        topic = f"Albert Einstein biography - Chapter: {chapter_title} - Section {section_num}"
        
        # Write initial section
        await safe_send_message(chat_id, f"✍️ Writing section {section_num} of '{chapter_title}'...", context)
        content = await retry_with_backoff(write_section, topic)
        
        # Critique the content
        await safe_send_message(chat_id, "🔍 Analyzing content quality...", context)
        critique = await retry_with_backoff(critic_section, content)
        
        # Check if revision is needed
        scores = [critique.get("clarity", 10), critique.get("accuracy", 10), 
                 critique.get("engagement", 10), critique.get("overall", 10)]
        needs_revision = any(score < 8 for score in scores)
        
        if needs_revision:
            await safe_send_message(chat_id, f"⚠️ Issues found: {critique.get('notes', 'Quality concerns')}", context)
            await safe_send_message(chat_id, "✏️ Rewriting to address issues...", context)
            
            # Rewrite with improvement notes
            content = await retry_with_backoff(rewrite_section, content, critique.get('notes', ''))
            await safe_send_message(chat_id, "✅ Revised version completed!", context)
        else:
            scores_text = f"Clarity: {critique.get('clarity', 'N/A')}, Accuracy: {critique.get('accuracy', 'N/A')}, Engagement: {critique.get('engagement', 'N/A')}"
            await safe_send_message(chat_id, f"✅ Quality check passed! Scores: {scores_text}", context)
        
        return content
        
    except Exception as e:
        error_msg = f"❌ Error writing section {section_num}: {str(e)}"
        await safe_send_message(chat_id, error_msg, context)
        return f"Error generating section {section_num}: {str(e)}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await safe_send_message(update, 
        "📚 AI Book Empire - Autonomous Albert Einstein Biography Writer\n\n"
        "Commands:\n"
        "/writebook - Start autonomous book writing\n"
        "/status - Show current progress\n"
        "/nextchapter - Start next chapter\n"
        "/stop - Stop autonomous writing"
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chapter = book_state["current_chapter"]
    section = book_state["current_section"]
    total_chapters = book_state["total_chapters"]
    is_writing = book_state["is_writing"]
    
    if chapter < len(book_state["book_outline"]):
        chapter_title = book_state["book_outline"][chapter]
    else:
        chapter_title = "Completed"
    
    status_text = f"📊 Book Progress:\n\n"
    status_text += f"Chapter: {chapter + 1}/{total_chapters}\n"
    status_text += f"Current Chapter: {chapter_title}\n"
    status_text += f"Section: {section + 1}/{book_state['sections_per_chapter']}\n"
    status_text += f"Status: {'✍️ Writing' if is_writing else '⏸️ Idle'}\n"
    
    progress_percent = ((chapter * book_state['sections_per_chapter'] + section) / 
                       (total_chapters * book_state['sections_per_chapter'])) * 100
    status_text += f"Overall Progress: {progress_percent:.1f}%"
    
    await safe_send_message(update, status_text)

async def writebook(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if book_state["is_writing"]:
        await safe_send_message(update, "📚 Book writing already in progress! Use /status to check progress.")
        return
    
    book_state["is_writing"] = True
    chat_id = update.effective_chat.id
    
    await safe_send_message(update, "🚀 Starting autonomous Albert Einstein biography writing!\n\n"
                                   "📖 Full book outline generated with 10 chapters, 5 sections each.\n"
                                   "⚡ Writing will continue automatically until completion.\n"
                                   "💾 All sections saved to books/Albert_Einstein/")
    
    # Start autonomous writing process
    asyncio.create_task(autonomous_writing_loop(chat_id, context))

async def nextchapter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if book_state["current_chapter"] >= book_state["total_chapters"]:
        await safe_send_message(update, "📚 Book is already complete!")
        return
    
    book_state["current_chapter"] += 1
    book_state["current_section"] = 0
    
    if book_state["current_chapter"] < len(book_state["book_outline"]):
        chapter_title = book_state["book_outline"][book_state["current_chapter"]]
        await safe_send_message(update, f"📖 Moving to Chapter {book_state['current_chapter'] + 1}: {chapter_title}")
    else:
        await safe_send_message(update, "🎉 Book completed!")

async def stop_writing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    book_state["is_writing"] = False
    await safe_send_message(update, "⏹️ Autonomous writing stopped. Use /writebook to resume.")

async def autonomous_writing_loop(chat_id, context):
    """Main autonomous writing loop that runs until book completion"""
    try:
        book_dir = Path("books/Albert_Einstein")
        book_dir.mkdir(parents=True, exist_ok=True)
        
        while (book_state["current_chapter"] < book_state["total_chapters"] and 
               book_state["is_writing"]):
            
            chapter_num = book_state["current_chapter"]
            chapter_title = book_state["book_outline"][chapter_num]
            
            await safe_send_message(chat_id, f"📖 Starting Chapter {chapter_num + 1}: {chapter_title}", context)
            
            chapter_content = ""
            
            # Write all sections for this chapter
            for section_num in range(book_state["sections_per_chapter"]):
                if not book_state["is_writing"]:
                    break
                    
                book_state["current_section"] = section_num
                
                # Write complete section with critique and rewrite
                section_content = await write_complete_section(
                    chapter_title, section_num + 1, chat_id, context
                )
                
                chapter_content += f"\n\n=== Section {section_num + 1} ===\n\n{section_content}"
                
                # Save section individually
                section_file = book_dir / f"chapter{chapter_num + 1}_section{section_num + 1}.txt"
                async with aiofiles.open(section_file, "w", encoding="utf-8") as f:
                    await f.write(section_content)
                
                await safe_send_message(chat_id, f"💾 Section {section_num + 1} saved!", context)
                
                # Small delay between sections
                await asyncio.sleep(2)
            
            # Save complete chapter
            chapter_file = book_dir / f"chapter{chapter_num + 1}_complete.txt"
            async with aiofiles.open(chapter_file, "w", encoding="utf-8") as f:
                await f.write(f"# Chapter {chapter_num + 1}: {chapter_title}\n{chapter_content}")
            
            await safe_send_message(chat_id, f"✅ Chapter {chapter_num + 1} completed and saved!", context)
            
            # Move to next chapter
            book_state["current_chapter"] += 1
            book_state["current_section"] = 0
            
            # Delay between chapters
            await asyncio.sleep(5)
        
        # Book completion
        if book_state["current_chapter"] >= book_state["total_chapters"]:
            book_state["is_writing"] = False
            await safe_send_message(chat_id, 
                "🎉 BOOK COMPLETED! 🎉\n\n"
                "📚 Albert Einstein biography fully written!\n"
                "📁 All chapters saved in books/Albert_Einstein/\n"
                "🤖 Bot ready for new commands or can be stopped gracefully.", context)
        
    except Exception as e:
        book_state["is_writing"] = False
        await safe_send_message(chat_id, f"❌ Critical error in autonomous writing: {str(e)}", context)

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("writebook", writebook))
app.add_handler(CommandHandler("status", status))
app.add_handler(CommandHandler("nextchapter", nextchapter))
app.add_handler(CommandHandler("stop", stop_writing))

print("🤖 Autonomous AI Book Writing Bot running...")
print("📚 Ready to write Albert Einstein biography")
print("🔄 Designed for 24/7 VPS operation in tmux session")

app.run_polling()

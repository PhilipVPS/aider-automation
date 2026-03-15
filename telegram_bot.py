import os
import json
import asyncio
import aiofiles
from pathlib import Path
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv
from agents.writer_agent import write_section, BOOK_STRUCTURE

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Progress tracking
PROGRESS_FILE = "progress.json"

async def load_progress():
    """Load progress from JSON file"""
    try:
        if Path(PROGRESS_FILE).exists():
            async with aiofiles.open(PROGRESS_FILE, "r") as f:
                content = await f.read()
                return json.loads(content)
    except Exception as e:
        print(f"Error loading progress: {e}")
    
    return {
        "current_person": None,
        "current_chapter": "introduction",
        "current_section": 1,
        "sections_per_chapter": 3,
        "is_writing": False,
        "completed_chapters": [],
        "chat_id": None
    }

async def save_progress(progress):
    """Save progress to JSON file"""
    try:
        async with aiofiles.open(PROGRESS_FILE, "w") as f:
            await f.write(json.dumps(progress, indent=2))
    except Exception as e:
        print(f"Error saving progress: {e}")

async def safe_send_message(update_or_chat_id, text, context=None):
    """Safely send message with length limits and error handling"""
    try:
        # Telegram message limit is 4096 characters
        if len(text) > 4000:
            text = text[:3997] + "..."
        
        if isinstance(update_or_chat_id, Update):
            await update_or_chat_id.message.reply_text(text)
        else:
            # Use global app instance for sending messages
            global app
            if app and app.bot:
                await app.bot.send_message(chat_id=update_or_chat_id, text=text)
            else:
                print(f"Bot not initialized, cannot send message: {text}")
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

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await safe_send_message(update, 
        "📚 Legacy Legends Press - Autonomous Biography Generator\n"
        "✍️ By S.B. Philip\n\n"
        "Commands:\n"
        "/writebook [Person Name] - Start new biography\n"
        "/nextchapter - Continue current chapter\n" 
        "/status - Show progress\n"
        "/stop - Stop writing\n\n"
        "📖 Creates market-ready biographies for ages 9-14\n"
        "🏗️ Structure: Intro + 6 Chapters + Conclusion\n"
        "📝 1,500-2,500 words per chapter"
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    progress = await load_progress()
    
    if not progress["current_person"]:
        await safe_send_message(update, "📚 No book in progress. Use /writebook [Person Name] to start!")
        return
    
    chapter_names = list(BOOK_STRUCTURE.keys())
    current_idx = chapter_names.index(progress["current_chapter"])
    total_chapters = len(chapter_names)
    
    status_text = f"📊 Legacy Legends Press Progress\n\n"
    status_text += f"📖 Person: {progress['current_person']}\n"
    status_text += f"📝 Chapter: {BOOK_STRUCTURE[progress['current_chapter']]}\n"
    status_text += f"📄 Section: {progress['current_section']}/{progress['sections_per_chapter']}\n"
    status_text += f"✅ Completed: {len(progress['completed_chapters'])}/{total_chapters}\n"
    status_text += f"🔄 Status: {'✍️ Writing' if progress['is_writing'] else '⏸️ Idle'}\n\n"
    
    # Show completed chapters
    if progress['completed_chapters']:
        status_text += "✅ Completed Chapters:\n"
        for chapter in progress['completed_chapters']:
            status_text += f"   • {BOOK_STRUCTURE[chapter]}\n"
    
    progress_percent = (len(progress['completed_chapters']) / total_chapters) * 100
    status_text += f"\n📈 Overall Progress: {progress_percent:.1f}%"
    
    await safe_send_message(update, status_text)

async def writebook(update: Update, context: ContextTypes.DEFAULT_TYPE):
    progress = await load_progress()
    
    if progress["is_writing"]:
        await safe_send_message(update, f"📚 Already writing biography for {progress['current_person']}!\nUse /status to check progress.")
        return
    
    # Get person name from command
    if not context.args:
        await safe_send_message(update, "❌ Please specify a person name:\n/writebook Albert Einstein")
        return
    
    person_name = " ".join(context.args)
    chat_id = update.effective_chat.id
    
    # Create book directory immediately
    book_dir = Path(f"books/{person_name.replace(' ', '_')}")
    book_dir.mkdir(parents=True, exist_ok=True)
    
    # Reset progress for new book
    progress = {
        "current_person": person_name,
        "current_chapter": "introduction", 
        "current_section": 1,
        "sections_per_chapter": 3,
        "is_writing": True,
        "completed_chapters": [],
        "chat_id": chat_id
    }
    await save_progress(progress)
    
    await safe_send_message(update, 
        f"🚀 Starting Legacy Legends Press biography!\n\n"
        f"📖 Subject: {person_name}\n"
        f"✍️ Author: S.B. Philip\n"
        f"🎯 Target: Ages 9-14\n"
        f"📚 Structure: 8 chapters (12,000-20,000 words)\n\n"
        f"💾 Saving to: books/{person_name.replace(' ', '_')}/\n"
        f"⚡ Writing will continue automatically..."
    )
    
    # The autonomous writing loop is already running, no need to start it again

async def nextchapter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    progress = await load_progress()
    
    if not progress["current_person"]:
        await safe_send_message(update, "📚 No book in progress. Use /writebook [Person Name] to start!")
        return
    
    chapter_names = list(BOOK_STRUCTURE.keys())
    current_idx = chapter_names.index(progress["current_chapter"])
    
    if current_idx >= len(chapter_names) - 1:
        await safe_send_message(update, "🎉 Book is already complete!")
        return
    
    # Move to next chapter
    progress["current_chapter"] = chapter_names[current_idx + 1]
    progress["current_section"] = 1
    await save_progress(progress)
    
    next_title = BOOK_STRUCTURE[progress["current_chapter"]]
    await safe_send_message(update, f"📖 Moving to: {next_title}")

async def stop_writing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    progress = await load_progress()
    progress["is_writing"] = False
    await save_progress(progress)
    
    await safe_send_message(update, "⏹️ Writing stopped. Use /nextchapter to resume or /writebook [Person] for new book.")

async def write_chapter_section(person_name, chapter_key, section_num, total_sections):
    """Write a single 500-word section with enhanced error handling"""
    try:
        print(f"Writing {BOOK_STRUCTURE[chapter_key]} - Section {section_num}/{total_sections} for {person_name}")
        
        content = await retry_with_backoff(
            write_section, person_name, chapter_key, section_num, total_sections
        )
        
        # Validate content quality
        if not content or len(content.strip()) < 100:
            print(f"Warning: Generated content too short for {chapter_key} section {section_num}")
            return f"Error: Generated content too short. Please try again later."
        
        # Brief pause between sections to avoid rate limits
        await asyncio.sleep(45)  # 45 seconds between sections for stability
        
        return content
        
    except Exception as e:
        print(f"Error in write_chapter_section: {str(e)}")
        return f"Error generating section: {str(e)}"

async def autonomous_writing_loop():
    """Main autonomous writing loop - runs continuously"""
    global app
    print("🔄 Starting autonomous writing loop...")
    
    while True:
        try:
            progress = await load_progress()
            
            if not progress["is_writing"] or not progress["current_person"]:
                await asyncio.sleep(10)
                continue
            
            person_name = progress["current_person"]
            chapter_key = progress["current_chapter"]
            section_num = progress["current_section"]
            sections_per_chapter = progress["sections_per_chapter"]
            chat_id = progress["chat_id"]
            
            # Create book directory
            book_dir = Path(f"books/{person_name.replace(' ', '_')}")
            book_dir.mkdir(parents=True, exist_ok=True)
            
            chapter_title = BOOK_STRUCTURE[chapter_key]
            
            # Send status update for new chapters
            if section_num == 1:
                try:
                    if app and app.bot:
                        await app.bot.send_message(chat_id=chat_id, text=f"📖 {chapter_title}: In Process")
                except Exception as e:
                    print(f"Error sending status update: {e}")
            
            # Write section
            print(f"📝 Writing {chapter_title} - Section {section_num}/{sections_per_chapter}")
            section_content = await write_chapter_section(
                person_name, chapter_key, section_num, sections_per_chapter
            )
            
            # Check if content generation failed
            if section_content.startswith("Error"):
                print(f"Content generation failed: {section_content}")
                await asyncio.sleep(60)  # Wait longer before retrying
                continue
            
            # Save to chapter file
            chapter_file = book_dir / f"{chapter_key}.txt"
            
            try:
                if section_num == 1:
                    # Start new chapter file
                    async with aiofiles.open(chapter_file, "w", encoding="utf-8") as f:
                        await f.write(f"{chapter_title}\n")
                        await f.write("=" * len(chapter_title) + "\n\n")
                        await f.write("Published by Legacy Legends Press\n")
                        await f.write("Written by S.B. Philip\n\n")
                        await f.write(section_content)
                else:
                    # Append to existing chapter
                    async with aiofiles.open(chapter_file, "a", encoding="utf-8") as f:
                        await f.write(f"\n\n{section_content}")
                
                print(f"✅ Saved section {section_num} to {chapter_file}")
                
            except Exception as e:
                print(f"Error saving chapter file: {e}")
                await asyncio.sleep(30)
                continue
            
            # Update progress
            if section_num < sections_per_chapter:
                progress["current_section"] = section_num + 1
            else:
                # Chapter completed
                progress["completed_chapters"].append(chapter_key)
                
                # Send completion message
                try:
                    if app and app.bot:
                        await app.bot.send_message(chat_id=chat_id, text=f"✅ {chapter_title}: Finished")
                except Exception as e:
                    print(f"Error sending completion message: {e}")
                
                # Move to next chapter
                chapter_names = list(BOOK_STRUCTURE.keys())
                current_idx = chapter_names.index(chapter_key)
                
                if current_idx < len(chapter_names) - 1:
                    progress["current_chapter"] = chapter_names[current_idx + 1]
                    progress["current_section"] = 1
                else:
                    # Book completed!
                    progress["is_writing"] = False
                    try:
                        if app and app.bot:
                            await app.bot.send_message(chat_id=chat_id, text=
                                f"🎉 BOOK COMPLETED! 🎉\n\n"
                                f"📚 {person_name} biography finished!\n"
                                f"📁 Saved in: books/{person_name.replace(' ', '_')}/\n"
                                f"✍️ By S.B. Philip - Legacy Legends Press\n"
                                f"🎯 Market-ready for ages 9-14")
                    except Exception as e:
                        print(f"Error sending completion message: {e}")
                    
                    print(f"🎉 Book completed for {person_name}!")
            
            await save_progress(progress)
            
        except Exception as e:
            print(f"Error in writing loop: {e}")
            await asyncio.sleep(30)  # Wait before retrying
            
            # Try to mark as not writing to prevent infinite loops
            try:
                progress = await load_progress()
                if progress.get("is_writing"):
                    print("Stopping writing due to persistent errors")
                    progress["is_writing"] = False
                    await save_progress(progress)
            except:
                pass

async def main():
    """Main function to run the bot"""
    global app
    
    # Initialize bot
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("writebook", writebook))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("nextchapter", nextchapter))
    app.add_handler(CommandHandler("stop", stop_writing))

    print("🤖 Legacy Legends Press Bot running...")
    print("📚 Autonomous biography generator ready")
    print("🔄 Designed for 24/7 VPS operation")

    # Start the writing loop
    asyncio.create_task(autonomous_writing_loop())

    # Start polling
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    
    try:
        # Keep the bot running
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        print("🛑 Bot stopping...")
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()

if __name__ == "__main__":
    asyncio.run(main())

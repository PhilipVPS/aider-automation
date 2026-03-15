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
        "current_section": "title_page",
        "is_writing": False,
        "completed_sections": [],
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
        "📚 Legacy Legends Press - Autonomous AI Publishing System\n"
        "✍️ By S.B. Philip\n\n"
        "Commands:\n"
        "/writebook [Person Name] - Generate complete Amazon KDP book\n"
        "/status - Show progress\n"
        "/stop - Stop writing\n\n"
        "📖 Creates complete Amazon KDP-ready biographies for ages 9-14\n"
        "🏗️ Structure: Title Page + Copyright + TOC + Intro + 8 Chapters + Conclusion + Marketing\n"
        "📝 1,500-2,500 words per chapter\n"
        "🚀 Fully autonomous - no manual intervention required"
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    progress = await load_progress()
    
    if not progress["current_person"]:
        await safe_send_message(update, "📚 No book in progress. Use /writebook [Person Name] to start!")
        return
    
    section_names = list(BOOK_STRUCTURE.keys())
    current_idx = section_names.index(progress["current_section"]) if progress["current_section"] in section_names else 0
    total_sections = len(section_names)
    
    status_text = f"📊 Legacy Legends Press - Amazon KDP Progress\n\n"
    status_text += f"📖 Person: {progress['current_person']}\n"
    status_text += f"📝 Current: {BOOK_STRUCTURE.get(progress['current_section'], 'Unknown')}\n"
    status_text += f"✅ Completed: {len(progress['completed_sections'])}/{total_sections}\n"
    status_text += f"🔄 Status: {'✍️ Writing' if progress['is_writing'] else '⏸️ Idle'}\n\n"
    
    # Show completed sections
    if progress['completed_sections']:
        status_text += "✅ Completed Sections:\n"
        for section in progress['completed_sections'][-5:]:  # Show last 5
            status_text += f"   • {BOOK_STRUCTURE.get(section, section)}\n"
        if len(progress['completed_sections']) > 5:
            status_text += f"   ... and {len(progress['completed_sections']) - 5} more\n"
    
    progress_percent = (len(progress['completed_sections']) / total_sections) * 100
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
        "current_section": "title_page",
        "is_writing": True,
        "completed_sections": [],
        "chat_id": chat_id
    }
    await save_progress(progress)
    
    await safe_send_message(update, 
        f"🚀 Starting Amazon KDP Book Generation!\n\n"
        f"📖 Subject: {person_name}\n"
        f"✍️ Author: S.B. Philip\n"
        f"🎯 Target: Ages 9-14\n"
        f"📚 Complete Package: Title + Copyright + TOC + Intro + 8 Chapters + Conclusion + Marketing\n"
        f"📝 Total: ~20,000-25,000 words\n\n"
        f"💾 Saving to: books/{person_name.replace(' ', '_')}/\n"
        f"🤖 Fully autonomous - will complete entire book automatically!\n"
        f"⚡ Starting with Title Page..."
    )


async def stop_writing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    progress = await load_progress()
    progress["is_writing"] = False
    await save_progress(progress)
    
    await safe_send_message(update, "⏹️ Writing stopped. Use /nextchapter to resume or /writebook [Person] for new book.")

async def write_book_section(person_name, section_key):
    """Write a complete book section with enhanced error handling"""
    try:
        print(f"Writing {BOOK_STRUCTURE[section_key]} for {person_name}")
        
        content = await retry_with_backoff(
            write_section, person_name, section_key
        )
        
        # Validate content quality
        min_length = 100
        if section_key in ["introduction", "conclusion"] or section_key.startswith("chapter_"):
            min_length = 1000  # Chapters should be substantial
        
        if not content or len(content.strip()) < min_length:
            print(f"Warning: Generated content too short for {section_key}")
            return f"Error: Generated content too short. Please try again later."
        
        # Brief pause between sections to avoid rate limits
        await asyncio.sleep(60)  # 60 seconds between sections for stability
        
        return content
        
    except Exception as e:
        print(f"Error in write_book_section: {str(e)}")
        return f"Error generating section: {str(e)}"

async def autonomous_writing_loop():
    """Main autonomous writing loop - runs continuously"""
    global app
    print("🔄 Starting autonomous Amazon KDP writing loop...")
    
    while True:
        try:
            progress = await load_progress()
            
            if not progress["is_writing"] or not progress["current_person"]:
                await asyncio.sleep(10)
                continue
            
            person_name = progress["current_person"]
            section_key = progress["current_section"]
            chat_id = progress["chat_id"]
            
            # Create book directory
            book_dir = Path(f"books/{person_name.replace(' ', '_')}")
            book_dir.mkdir(parents=True, exist_ok=True)
            
            section_title = BOOK_STRUCTURE[section_key]
            
            # Send status update
            try:
                if app and app.bot:
                    await app.bot.send_message(chat_id=chat_id, text=f"📝 Writing {section_title}...")
            except Exception as e:
                print(f"Error sending status update: {e}")
            
            # Write section
            print(f"📝 Writing {section_title} for {person_name}")
            section_content = await write_book_section(person_name, section_key)
            
            # Check if content generation failed
            if section_content.startswith("Error"):
                print(f"Content generation failed: {section_content}")
                await asyncio.sleep(60)  # Wait longer before retrying
                continue
            
            # Save to individual file
            section_file = book_dir / f"{section_key}.txt"
            
            try:
                async with aiofiles.open(section_file, "w", encoding="utf-8") as f:
                    await f.write(section_content)
                
                print(f"✅ Saved {section_title} to {section_file}")
                
            except Exception as e:
                print(f"Error saving section file: {e}")
                await asyncio.sleep(30)
                continue
            
            # Mark section as completed
            progress["completed_sections"].append(section_key)
            
            # Send completion message
            try:
                if app and app.bot:
                    await app.bot.send_message(chat_id=chat_id, text=f"✅ {section_title} completed")
            except Exception as e:
                print(f"Error sending completion message: {e}")
            
            # Move to next section
            section_names = list(BOOK_STRUCTURE.keys())
            current_idx = section_names.index(section_key)
            
            if current_idx < len(section_names) - 1:
                progress["current_section"] = section_names[current_idx + 1]
            else:
                # Book completed!
                progress["is_writing"] = False
                try:
                    if app and app.bot:
                        await app.bot.send_message(chat_id=chat_id, text=
                            f"🎉 AMAZON KDP BOOK PACKAGE COMPLETED! 🎉\n\n"
                            f"📚 {person_name}: The Inspiring Story\n"
                            f"📁 Complete package saved in: books/{person_name.replace(' ', '_')}/\n"
                            f"✍️ By S.B. Philip - Legacy Legends Press\n"
                            f"🎯 Ready for Amazon KDP publishing!\n\n"
                            f"📋 Package includes:\n"
                            f"• Title Page & Copyright\n"
                            f"• Table of Contents\n"
                            f"• Introduction + 8 Chapters + Conclusion\n"
                            f"• About Author & Marketing Materials\n"
                            f"• Amazon Keywords & Categories\n"
                            f"• AI Cover Art Prompt\n\n"
                            f"🚀 Ready to upload to Amazon KDP!")
                except Exception as e:
                    print(f"Error sending completion message: {e}")
                
                print(f"🎉 Complete Amazon KDP book package finished for {person_name}!")
            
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
    app.add_handler(CommandHandler("stop", stop_writing))

    print("🤖 Legacy Legends Press Bot running...")
    print("📚 Autonomous Amazon KDP publishing system ready")
    print("🔄 Designed for 24/7 VPS operation")
    print("🚀 Generates complete book packages automatically")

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

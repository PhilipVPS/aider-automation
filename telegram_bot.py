import os
import json
import asyncio
import aiofiles
from pathlib import Path
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv
from agents.writer_agent import write_section, write_metadata, BOOK_STRUCTURE, METADATA_STRUCTURE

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
        "completed_metadata": [],
        "chat_id": None,
        "stage": "book"  # "book" or "metadata"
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
    
    # Create output directories
    book_dir = Path(f"books/{person_name.replace(' ', '_')}")
    book_dir.mkdir(parents=True, exist_ok=True)
    
    output_dir = Path("output_books")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Reset progress for new book
    progress = {
        "current_person": person_name,
        "current_section": "title_page",
        "is_writing": True,
        "completed_sections": [],
        "completed_metadata": [],
        "chat_id": chat_id,
        "stage": "book"
    }
    await save_progress(progress)
    
    await safe_send_message(update, 
        f"🚀 Starting Complete Book Generation!\n\n"
        f"📖 Subject: {person_name}\n"
        f"✍️ Author: S.B. Philip\n"
        f"🎯 Target: Ages 9-14\n"
        f"📚 Package: Title + Copyright + TOC + 8 Chapters + Conclusion + About Author\n"
        f"📝 Total: ~20,000 words\n\n"
        f"💾 Final output: output_books/{person_name.replace(' ', '_').lower()}.md\n"
        f"🤖 Fully autonomous - will complete entire book automatically!\n"
        f"⚡ Starting generation..."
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
        if section_key.startswith("chapter_"):
            min_length = 1000  # Chapters should be substantial
        
        if not content or len(content.strip()) < min_length:
            print(f"Warning: Generated content too short for {section_key}")
            return f"Error: Generated content too short. Please try again later."
        
        # Brief pause between sections to avoid rate limits
        await asyncio.sleep(45)  # 45 seconds between sections for stability
        
        return content
        
    except Exception as e:
        print(f"Error in write_book_section: {str(e)}")
        return f"Error generating section: {str(e)}"

async def write_book_metadata(person_name, metadata_key):
    """Write metadata with enhanced error handling"""
    try:
        print(f"Writing {METADATA_STRUCTURE[metadata_key]} for {person_name}")
        
        content = await retry_with_backoff(
            write_metadata, person_name, metadata_key
        )
        
        if not content or len(content.strip()) < 10:
            print(f"Warning: Generated metadata too short for {metadata_key}")
            return f"Error: Generated metadata too short. Please try again later."
        
        # Brief pause between metadata items
        await asyncio.sleep(30)
        
        return content
        
    except Exception as e:
        print(f"Error in write_book_metadata: {str(e)}")
        return f"Error generating metadata: {str(e)}"

async def assemble_complete_book(person_name, book_sections):
    """Assemble all sections into a single Markdown file"""
    try:
        name_slug = person_name.replace(' ', '_').lower()
        output_file = Path(f"output_books/{name_slug}.md")
        
        # Assemble the complete book with proper formatting
        complete_book = []
        
        # Add each section in order with proper spacing
        section_order = list(BOOK_STRUCTURE.keys())
        for section_key in section_order:
            if section_key in book_sections:
                content = book_sections[section_key].strip()
                complete_book.append(content)
                
                # Add page break after each major section for KDP formatting
                if section_key != "about_author":  # Don't add break after last section
                    complete_book.append("\n\n\\pagebreak\n\n")
        
        # Write the complete book
        final_content = "\n\n".join(complete_book)
        async with aiofiles.open(output_file, "w", encoding="utf-8") as f:
            await f.write(final_content)
        
        print(f"✅ Complete book assembled: {output_file}")
        return str(output_file)
        
    except Exception as e:
        print(f"Error assembling book: {e}")
        return None

async def create_metadata_file(person_name, metadata_sections):
    """Create metadata file for publishing"""
    try:
        name_slug = person_name.replace(' ', '_').lower()
        metadata_file = Path(f"output_books/{name_slug}_metadata.txt")
        
        metadata_content = []
        metadata_content.append(f"BOOK METADATA - {person_name}: The Inspiring Story")
        metadata_content.append("=" * 60)
        metadata_content.append("")
        
        # Add metadata in specific order with proper formatting
        if "title" in metadata_sections:
            metadata_content.append("BOOK TITLE:")
            metadata_content.append(metadata_sections["title"].strip())
            metadata_content.append("")
        
        if "subtitle" in metadata_sections:
            metadata_content.append("SUBTITLE:")
            metadata_content.append(metadata_sections["subtitle"].strip())
            metadata_content.append("")
        
        if "description" in metadata_sections:
            metadata_content.append("BOOK DESCRIPTION:")
            metadata_content.append(metadata_sections["description"].strip())
            metadata_content.append("")
        
        if "keywords" in metadata_sections:
            metadata_content.append("7 AMAZON KEYWORDS:")
            metadata_content.append(metadata_sections["keywords"].strip())
            metadata_content.append("")
        
        if "categories" in metadata_sections:
            metadata_content.append("2 AMAZON CATEGORIES:")
            metadata_content.append(metadata_sections["categories"].strip())
            metadata_content.append("")
        
        if "cover_prompt" in metadata_sections:
            metadata_content.append("SUGGESTED COVER PROMPT:")
            metadata_content.append(metadata_sections["cover_prompt"].strip())
            metadata_content.append("")
        
        # Write the metadata file
        async with aiofiles.open(metadata_file, "w", encoding="utf-8") as f:
            await f.write("\n".join(metadata_content))
        
        print(f"✅ Metadata file created: {metadata_file}")
        return str(metadata_file)
        
    except Exception as e:
        print(f"Error creating metadata file: {e}")
        return None

async def autonomous_writing_loop():
    """Main autonomous writing loop - runs continuously"""
    global app
    print("🔄 Starting autonomous book generation loop...")
    
    while True:
        try:
            progress = await load_progress()
            
            # Only continue if explicitly writing AND has current person
            if not progress.get("is_writing", False) or not progress.get("current_person"):
                await asyncio.sleep(10)
                continue
            
            person_name = progress["current_person"]
            chat_id = progress["chat_id"]
            stage = progress.get("stage", "book")
            
            # Create directories
            book_dir = Path(f"books/{person_name.replace(' ', '_')}")
            book_dir.mkdir(parents=True, exist_ok=True)
            
            if stage == "book":
                section_key = progress["current_section"]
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
                    await asyncio.sleep(60)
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
                
                # Move to next section
                section_names = list(BOOK_STRUCTURE.keys())
                current_idx = section_names.index(section_key)
                
                if current_idx < len(section_names) - 1:
                    progress["current_section"] = section_names[current_idx + 1]
                else:
                    # Book sections completed, move to metadata
                    progress["stage"] = "metadata"
                    progress["current_section"] = list(METADATA_STRUCTURE.keys())[0]
                
            elif stage == "metadata":
                metadata_key = progress["current_section"]
                metadata_title = METADATA_STRUCTURE[metadata_key]
                
                # Write metadata
                print(f"📝 Writing {metadata_title} for {person_name}")
                metadata_content = await write_book_metadata(person_name, metadata_key)
                
                # Check if content generation failed
                if metadata_content.startswith("Error"):
                    print(f"Metadata generation failed: {metadata_content}")
                    await asyncio.sleep(60)
                    continue
                
                # Save metadata to file
                metadata_file = book_dir / f"{metadata_key}.txt"
                
                try:
                    async with aiofiles.open(metadata_file, "w", encoding="utf-8") as f:
                        await f.write(metadata_content)
                    
                    print(f"✅ Saved {metadata_title} to {metadata_file}")
                    
                except Exception as e:
                    print(f"Error saving metadata file: {e}")
                    await asyncio.sleep(30)
                    continue
                
                # Mark metadata as completed
                progress["completed_metadata"].append(metadata_key)
                
                # Move to next metadata item
                metadata_names = list(METADATA_STRUCTURE.keys())
                current_idx = metadata_names.index(metadata_key)
                
                if current_idx < len(metadata_names) - 1:
                    progress["current_section"] = metadata_names[current_idx + 1]
                else:
                    # All content completed, assemble final files
                    print("🔄 Assembling complete book...")
                    
                    # Load all book sections
                    book_sections = {}
                    for section_key in BOOK_STRUCTURE.keys():
                        section_file = book_dir / f"{section_key}.txt"
                        if section_file.exists():
                            async with aiofiles.open(section_file, "r", encoding="utf-8") as f:
                                book_sections[section_key] = await f.read()
                    
                    # Load all metadata
                    metadata_sections = {}
                    for metadata_key in METADATA_STRUCTURE.keys():
                        metadata_file = book_dir / f"{metadata_key}.txt"
                        if metadata_file.exists():
                            async with aiofiles.open(metadata_file, "r", encoding="utf-8") as f:
                                metadata_sections[metadata_key] = await f.read()
                    
                    # Assemble complete book
                    book_file = await assemble_complete_book(person_name, book_sections)
                    metadata_file = await create_metadata_file(person_name, metadata_sections)
                    
                    # Mark as completed
                    progress["is_writing"] = False
                    
                    # Send completion message
                    try:
                        if app and app.bot:
                            completion_msg = f"🎉 **BOOK COMPLETE!** 📚\n\n"
                            completion_msg += f"✅ **{person_name}: The Inspiring Story** by S.B. Philip\n\n"
                            completion_msg += f"📖 **Complete Package Generated:**\n"
                            completion_msg += f"• Full book: output_books/{person_name.replace(' ', '_').lower()}.md\n"
                            completion_msg += f"• Publishing metadata: output_books/{person_name.replace(' ', '_').lower()}_metadata.txt\n\n"
                            completion_msg += f"🚀 **Ready for Amazon KDP!**\n"
                            completion_msg += f"📊 Total: {len(BOOK_STRUCTURE)} sections + {len(METADATA_STRUCTURE)} metadata items\n"
                            completion_msg += f"🎯 Target: Ages 9-14\n\n"
                            completion_msg += f"Use /writebook [Person Name] to generate another book!"
                            
                            await app.bot.send_message(chat_id=chat_id, text=completion_msg)
                    except Exception as e:
                        print(f"Error sending completion message: {e}")
                    
                    print(f"🎉 Complete book package finished for {person_name}!")
            
            await save_progress(progress)
            
        except Exception as e:
            print(f"Error in writing loop: {e}")
            await asyncio.sleep(30)
            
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
    print("⏸️ Waiting for /writebook command to start generation...")

    # Clear any existing writing state on startup to prevent auto-resume
    progress = await load_progress()
    if progress.get("is_writing", False):
        print("🛑 Clearing previous writing state on startup")
        progress["is_writing"] = False
        await save_progress(progress)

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

import os
import json
import asyncio
import aiohttp
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("MODEL", "openai/gpt-4o-mini")

# Debug: Print the actual model being used
print(f"🔧 MODEL from environment: {MODEL}")
print(f"🔧 Raw MODEL env var: {os.getenv('MODEL')}")

# Complete book structure for Amazon KDP publishing
BOOK_STRUCTURE = {
    "title_page": "Title Page",
    "copyright": "Copyright Page",
    "toc": "Table of Contents",
    "chapter_1": "Chapter 1: The Origin Story", 
    "chapter_2": "Chapter 2: The Turning Point",
    "chapter_3": "Chapter 3: The Failure Arc",
    "chapter_4": "Chapter 4: The Great Achievement",
    "chapter_5": "Chapter 5: A Day in the Life",
    "chapter_6": "Chapter 6: Impact & Legacy",
    "chapter_7": "Chapter 7: The Wisdom Years",
    "chapter_8": "Chapter 8: The Final Chapter",
    "conclusion": "Conclusion: Your Turn",
    "about_author": "About the Author"
}

# Metadata structure for book publishing
METADATA_STRUCTURE = {
    "title": "Book Title",
    "subtitle": "Book Subtitle", 
    "description": "Book Description",
    "keywords": "Amazon Keywords",
    "categories": "Amazon Categories",
    "cover_prompt": "AI Cover Prompt"
}

async def write_section(person_name, section_key, retry_count=0):
    """Generate complete section for Amazon KDP-ready biography with retry logic"""
    
    section_title = BOOK_STRUCTURE[section_key]
    max_retries = 3
    
    # Validate API configuration
    if not OPENROUTER_API_KEY:
        print("❌ ERROR: OPENROUTER_API_KEY not found in environment variables")
        print(f"❌ Available env vars: {list(os.environ.keys())}")
        return f"Error: Missing OpenRouter API key for {section_title}"
    
    if not MODEL:
        print("❌ ERROR: MODEL not found in environment variables")
        return f"Error: Missing model configuration for {section_title}"
    
    print(f"🔧 API Config - Model: {MODEL}")
    print(f"🔧 Confirmed MODEL variable: {MODEL}")
    print(f"🔧 API Key: {OPENROUTER_API_KEY[:20]}...{OPENROUTER_API_KEY[-4:]}")
    print(f"🔧 API Endpoint: https://openrouter.ai/api/v1/chat/completions")
    
    # Create detailed prompts for each section type
    section_prompts = {
        "title_page": f"""Create a professional title page in Markdown format for the biography "{person_name}: The Inspiring Story" by S.B. Philip, published by Legacy Legends Press. Include subtitle "An Inspiring Biography for Young Readers (Ages 9-14)". Format with proper Markdown headers and spacing for KDP publishing.""",
        
        "copyright": f"""Create a professional copyright page in Markdown format for "{person_name}: The Inspiring Story" by S.B. Philip, Legacy Legends Press. Include standard copyright notice, publication year 2024, ISBN placeholder, disclaimer about biographical content, and "All rights reserved" statement. Use proper Markdown formatting.""",
        
        "toc": f"""Create a detailed Table of Contents in Markdown format for "{person_name}: The Inspiring Story". Include these exact sections:
        
# Table of Contents

1. Chapter 1: The Origin Story
2. Chapter 2: The Turning Point  
3. Chapter 3: The Failure Arc
4. Chapter 4: The Great Achievement
5. Chapter 5: A Day in the Life
6. Chapter 6: Impact & Legacy
7. Chapter 7: The Wisdom Years
8. Chapter 8: The Final Chapter
9. Conclusion: Your Turn
10. About the Author

Use proper Markdown formatting with page number placeholders.""",
        
        "chapter_1": f"""Write a complete 1500-2500 word Chapter 1 "The Origin Story" about {person_name}'s early life and childhood in Markdown format.
        For ages 9-14, Legacy Legends Press, by S.B. Philip. 
        Focus on formative experiences, family background, early signs of greatness.
        Use enthusiastic, inspiring tone. Include multiple subheadings with proper Markdown ## formatting. Ensure proper paragraph spacing for KDP publishing.""",
        
        "chapter_2": f"""Write a complete 1500-2500 word Chapter 2 "The Turning Point" about {person_name}'s pivotal moment in Markdown format.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Focus on the key decision, event, or realization that changed everything.
        Use enthusiastic, inspiring tone. Include multiple subheadings with proper Markdown ## formatting. Ensure proper paragraph spacing for KDP publishing.""",
        
        "chapter_3": f"""Write a complete 1500-2500 word Chapter 3 "The Failure Arc" about {person_name}'s struggles and setbacks in Markdown format.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Show how they overcame obstacles, learned from mistakes, built resilience.
        Use enthusiastic, inspiring tone. Include multiple subheadings with proper Markdown ## formatting. Ensure proper paragraph spacing for KDP publishing.""",
        
        "chapter_4": f"""Write a complete 1500-2500 word Chapter 4 "The Great Achievement" about {person_name}'s major breakthrough in Markdown format.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Focus on their most famous accomplishment and how they achieved it.
        Use enthusiastic, inspiring tone. Include multiple subheadings with proper Markdown ## formatting. Ensure proper paragraph spacing for KDP publishing.""",
        
        "chapter_5": f"""Write a complete 1500-2500 word Chapter 5 "A Day in the Life" showing {person_name}'s daily routine at their peak in Markdown format.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Make it feel like readers are following them through a typical day.
        Use enthusiastic, inspiring tone. Include multiple subheadings with proper Markdown ## formatting. Ensure proper paragraph spacing for KDP publishing.""",
        
        "chapter_6": f"""Write a complete 1500-2500 word Chapter 6 "Impact & Legacy" about {person_name}'s lasting influence in Markdown format.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Show how their work changed the world and continues to matter today.
        Use enthusiastic, inspiring tone. Include multiple subheadings with proper Markdown ## formatting. Ensure proper paragraph spacing for KDP publishing.""",
        
        "chapter_7": f"""Write a complete 1500-2500 word Chapter 7 "The Wisdom Years" about {person_name}'s later life and mature achievements in Markdown format.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Focus on their continued growth, mentoring others, and deeper impact.
        Use enthusiastic, inspiring tone. Include multiple subheadings with proper Markdown ## formatting. Ensure proper paragraph spacing for KDP publishing.""",
        
        "chapter_8": f"""Write a complete 1500-2500 word Chapter 8 "The Final Chapter" about {person_name}'s lasting legacy and final years in Markdown format.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Focus on their enduring influence and how they're remembered today.
        Use enthusiastic, inspiring tone. Include multiple subheadings with proper Markdown ## formatting. Ensure proper paragraph spacing for KDP publishing.""",
        
        "conclusion": f"""Write a complete 1500-2000 word conclusion "Your Turn" for {person_name}'s biography in Markdown format.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Inspire readers to pursue their own dreams and make a difference.
        Connect {person_name}'s story to the reader's potential.
        Use enthusiastic, inspiring tone. Include proper Markdown formatting and paragraph spacing for KDP publishing.""",
        
        "about_author": f"""Write a professional "About the Author" section in Markdown format for S.B. Philip, author of inspiring biographies for young readers. Mention expertise in making complex stories accessible to ages 9-14, passion for inspiring the next generation, and other works by Legacy Legends Press."""
    }
    
    prompt = section_prompts.get(section_key, f"Write about {person_name} - {section_title}")

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/legacy-legends-press",
        "X-Title": "Legacy Legends Press Biography Bot"
    }
    
    print(f"🔧 Request Headers: {dict(headers)}")
    
    # Adjust max_tokens based on section type
    max_tokens = 4000  # Default for full chapters
    if section_key in ["title_page", "copyright", "toc"]:
        max_tokens = 1000
    elif section_key in ["about_author"]:
        max_tokens = 1500
    
    data = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": max_tokens,
        "temperature": 0.7
    }
    
    print(f"🔧 Final request model: {data['model']}")
    
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120)) as session:
        try:
            print(f"🌐 Making API request to OpenRouter for {section_title}...")
            print(f"📊 Request data: {data}")
            
            async with session.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=data
            ) as response:
                print(f"📡 API Response Status: {response.status}")
                print(f"📡 Response Headers: {dict(response.headers)}")
                
                # Get raw response text first
                response_text = await response.text()
                print(f"📄 Raw Response: {response_text[:1000]}...")
                
                try:
                    result = json.loads(response_text) if response_text else {}
                except Exception as json_error:
                    print(f"❌ JSON Parse Error: {json_error}")
                    print(f"📄 Full Raw Response: {response_text}")
                    return f"Error: Invalid JSON response for {section_title}. Status: {response.status}"
                
                if response.status == 200:
                    if "choices" not in result or not result["choices"]:
                        print(f"❌ No choices in API response: {result}")
                        return f"Error: Invalid API response structure for {section_title}"
                    
                    content = result["choices"][0]["message"]["content"]
                    print(f"✅ Generated content length: {len(content)} characters")
                    
                    # For title page, accept any non-empty content
                    if section_key == "title_page":
                        if content.strip():
                            print(f"✅ Title page generated successfully")
                            return content
                        else:
                            print(f"⚠️ Empty title page, using fallback")
                            # Provide fallback title page if AI returns empty
                            return f"""# {person_name}: The Inspiring Story

## An Inspiring Biography for Young Readers (Ages 9-14)

**By S.B. Philip**

**Legacy Legends Press**

---

*Inspiring the next generation through remarkable stories*"""
                    
                    # For other sections, check for reasonable content length
                    if not content.strip():
                        if retry_count < max_retries:
                            print(f"Empty response for {section_title}, retrying... ({retry_count + 1}/{max_retries})")
                            await asyncio.sleep(2)  # Brief delay before retry
                            return await write_section(person_name, section_key, retry_count + 1)
                        else:
                            return f"Error: Failed to generate content for {section_title} after {max_retries} attempts. Please try again later."
                    
                    # For chapters, check minimum length (but not title page)
                    if section_key.startswith("chapter_") and len(content.strip()) < 500:
                        if retry_count < max_retries:
                            print(f"Short response for {section_title}, retrying... ({retry_count + 1}/{max_retries})")
                            await asyncio.sleep(2)
                            return await write_section(person_name, section_key, retry_count + 1)
                        else:
                            return f"Error: Failed to generate adequate content for {section_title} after {max_retries} attempts. Please try again later."
                    
                    return content
                else:
                    error_msg = result.get('error', {})
                    if isinstance(error_msg, dict):
                        error_msg = error_msg.get('message', 'Unknown error')
                    
                    print(f"❌ API Error {response.status}: {error_msg}")
                    print(f"📄 Full error response: {result}")
                    
                    if retry_count < max_retries:
                        print(f"🔄 Retrying {section_title}... ({retry_count + 1}/{max_retries})")
                        await asyncio.sleep(5)  # Longer delay for API errors
                        return await write_section(person_name, section_key, retry_count + 1)
                    else:
                        print(f"💥 FINAL FAILURE for {section_title}: {error_msg}")
                        return f"Error: Failed to generate {section_title} after {max_retries} attempts. API Error: {error_msg}"
                        
        except asyncio.TimeoutError:
            print(f"⏰ Timeout error for {section_title}")
            if retry_count < max_retries:
                print(f"🔄 Retrying after timeout... ({retry_count + 1}/{max_retries})")
                await asyncio.sleep(10)  # Longer delay for timeouts
                return await write_section(person_name, section_key, retry_count + 1)
            else:
                print(f"💥 FINAL TIMEOUT for {section_title}")
                return f"Error: Request timed out for {section_title} after {max_retries} attempts. Please try again later."
        except Exception as e:
            print(f"🔌 Connection error for {section_title}: {str(e)}")
            if retry_count < max_retries:
                print(f"🔄 Retrying after connection error... ({retry_count + 1}/{max_retries})")
                await asyncio.sleep(10)
                return await write_section(person_name, section_key, retry_count + 1)
            else:
                print(f"💥 FINAL CONNECTION ERROR for {section_title}: {str(e)}")
                return f"Error: Connection failed for {section_title} after {max_retries} attempts. {str(e)}"

async def write_metadata(person_name, metadata_key):
    """Generate metadata for Amazon KDP publishing"""
    
    metadata_title = METADATA_STRUCTURE[metadata_key]
    
    # Validate API configuration
    if not OPENROUTER_API_KEY:
        print("❌ ERROR: OPENROUTER_API_KEY not found for metadata generation")
        return f"Error: Missing OpenRouter API key for {metadata_title}"
    
    print(f"🔧 Metadata API Config - Model: {MODEL}")
    print(f"🔧 Metadata API Key: {OPENROUTER_API_KEY[:20]}...{OPENROUTER_API_KEY[-4:]}")
    
    # Create detailed prompts for metadata
    metadata_prompts = {
        "title": f"""Generate a compelling book title for a biography of {person_name} targeting ages 9-14. Format: "{person_name}: [Inspiring Subtitle]". Make it appealing to parents and young readers.""",
        
        "subtitle": f"""Create an engaging subtitle for "{person_name}: The Inspiring Story" that emphasizes it's for young readers ages 9-14. Focus on inspiration, achievement, and accessibility.""",
        
        "description": f"""Write a compelling Amazon book description for "{person_name}: The Inspiring Story" by S.B. Philip. Target parents, teachers, and young readers ages 9-14. Include key selling points, what readers will learn, and why this biography matters. Use Amazon-optimized formatting with bullet points. Keep under 4000 characters.""",
        
        "keywords": f"""Generate exactly 7 high-impact Amazon KDP keywords for "{person_name}: The Inspiring Story" targeting ages 9-14. Focus on: biography, inspiration, young readers, {person_name}, role models, success stories, educational content. List one keyword per line, no numbering.""",
        
        "categories": f"""Suggest exactly 2 best Amazon KDP categories for "{person_name}: The Inspiring Story" - a biography for ages 9-14. Provide full category paths in this format:
Books > Children's Books > Biographies
Books > Teen & Young Adult > Biographies""",
        
        "cover_prompt": f"""Create a detailed AI art prompt for generating a book cover for "{person_name}: The Inspiring Story" by S.B. Philip, Legacy Legends Press. Target ages 9-14. Include: visual style (modern, inspiring), color scheme, imagery of {person_name}, text placement, background elements, and overall mood. Make it appealing to young readers and parents browsing Amazon."""
    }
    
    prompt = metadata_prompts.get(metadata_key, f"Generate {metadata_title} for {person_name}")

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/legacy-legends-press",
        "X-Title": "Legacy Legends Press Biography Bot"
    }
    
    data = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1500,
        "temperature": 0.7
    }
    
    print(f"🔧 Final metadata request model: {data['model']}")
    
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120)) as session:
        try:
            print(f"🌐 Making metadata API request for {metadata_title}...")
            print(f"📊 Metadata Request data: {data}")
            
            async with session.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=data
            ) as response:
                print(f"📡 Metadata API Response Status: {response.status}")
                
                # Get raw response text first
                response_text = await response.text()
                print(f"📄 Raw Metadata Response: {response_text[:1000]}...")
                
                try:
                    result = json.loads(response_text) if response_text else {}
                except Exception as json_error:
                    print(f"❌ Metadata JSON Parse Error: {json_error}")
                    print(f"📄 Full Raw Metadata Response: {response_text}")
                    return f"Error: Invalid JSON response for {metadata_title}. Status: {response.status}"
                
                if response.status == 200:
                    content = result["choices"][0]["message"]["content"]
                    if not content.strip():
                        print(f"⚠️ Empty content returned for {metadata_title}")
                        return f"Error: Empty response from API for {metadata_title}"
                    print(f"✅ Successfully generated {metadata_title}")
                    return content
                else:
                    error_msg = result.get('error', {})
                    if isinstance(error_msg, dict):
                        error_msg = error_msg.get('message', 'Unknown error')
                    print(f"❌ Metadata API Error {response.status}: {error_msg}")
                    print(f"📄 Full metadata error response: {result}")
                    return f"Error generating metadata: {error_msg}"
        except asyncio.TimeoutError:
            print(f"⏰ Metadata API request timed out for {metadata_title}")
            return "Error: Request timed out. Please try again."
        except Exception as e:
            print(f"🔌 Metadata API connection error: {str(e)}")
            return f"Error connecting to API: {str(e)}"

import os
import asyncio
import aiohttp
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("MODEL", "openrouter/google/gemini-2.0")

# Complete book structure for Amazon KDP publishing
BOOK_STRUCTURE = {
    "title_page": "Title Page",
    "copyright": "Copyright Page",
    "toc": "Table of Contents",
    "introduction": "Introduction: The Spark",
    "chapter_1": "Chapter 1: The Origin Story", 
    "chapter_2": "Chapter 2: The Turning Point",
    "chapter_3": "Chapter 3: The Failure Arc",
    "chapter_4": "Chapter 4: The Great Achievement",
    "chapter_5": "Chapter 5: A Day in the Life",
    "chapter_6": "Chapter 6: Impact & Legacy",
    "chapter_7": "Chapter 7: The Wisdom Years",
    "chapter_8": "Chapter 8: The Final Chapter",
    "conclusion": "Conclusion: Your Turn",
    "about_author": "About the Author",
    "description": "Book Description",
    "keywords": "Amazon Keywords",
    "categories": "Amazon Categories",
    "cover_prompt": "AI Cover Prompt"
}

async def write_section(person_name, section_key):
    """Generate complete section for Amazon KDP-ready biography"""
    
    section_title = BOOK_STRUCTURE[section_key]
    
    # Create detailed prompts for each section type
    section_prompts = {
        "title_page": f"""Create a professional title page for the biography "{person_name}: The Inspiring Story" by S.B. Philip, published by Legacy Legends Press. Format it properly for Amazon KDP publishing. Include subtitle "An Inspiring Biography for Young Readers (Ages 9-14)".""",
        
        "copyright": f"""Create a professional copyright page for "{person_name}: The Inspiring Story" by S.B. Philip, Legacy Legends Press. Include standard copyright notice, publication year 2024, ISBN placeholder, disclaimer about biographical content, and "All rights reserved" statement. Format for Amazon KDP.""",
        
        "toc": f"""Create a detailed Table of Contents for "{person_name}: The Inspiring Story". Include Introduction, 8 chapters with descriptive titles, Conclusion, and About the Author. Use proper formatting with page number placeholders.""",
        
        "introduction": f"""Write an engaging 1500-2000 word introduction titled "The Spark" for a biography of {person_name}. 
        This is for ages 9-14, published by Legacy Legends Press, written by S.B. Philip.
        Start with a compelling hook that captures what made {person_name} extraordinary. 
        Use enthusiastic, inspiring tone. Include proper headings and subheadings. Make it Amazon KDP ready.""",
        
        "chapter_1": f"""Write a complete 1500-2500 word Chapter 1 "The Origin Story" about {person_name}'s early life and childhood.
        For ages 9-14, Legacy Legends Press, by S.B. Philip. 
        Focus on formative experiences, family background, early signs of greatness.
        Enthusiastic, inspiring tone. Include multiple subheadings. Amazon KDP ready formatting.""",
        
        "chapter_2": f"""Write a complete 1500-2500 word Chapter 2 "The Turning Point" about {person_name}'s pivotal moment.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Focus on the key decision, event, or realization that changed everything.
        Enthusiastic, inspiring tone. Include multiple subheadings. Amazon KDP ready formatting.""",
        
        "chapter_3": f"""Write a complete 1500-2500 word Chapter 3 "The Failure Arc" about {person_name}'s struggles and setbacks.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Show how they overcame obstacles, learned from mistakes, built resilience.
        Enthusiastic, inspiring tone. Include multiple subheadings. Amazon KDP ready formatting.""",
        
        "chapter_4": f"""Write a complete 1500-2500 word Chapter 4 "The Great Achievement" about {person_name}'s major breakthrough.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Focus on their most famous accomplishment and how they achieved it.
        Enthusiastic, inspiring tone. Include multiple subheadings. Amazon KDP ready formatting.""",
        
        "chapter_5": f"""Write a complete 1500-2500 word Chapter 5 "A Day in the Life" showing {person_name}'s daily routine at their peak.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Make it feel like readers are following them through a typical day.
        Enthusiastic, inspiring tone. Include multiple subheadings. Amazon KDP ready formatting.""",
        
        "chapter_6": f"""Write a complete 1500-2500 word Chapter 6 "Impact & Legacy" about {person_name}'s lasting influence.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Show how their work changed the world and continues to matter today.
        Enthusiastic, inspiring tone. Include multiple subheadings. Amazon KDP ready formatting.""",
        
        "chapter_7": f"""Write a complete 1500-2500 word Chapter 7 "The Wisdom Years" about {person_name}'s later life and mature achievements.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Focus on their continued growth, mentoring others, and deeper impact.
        Enthusiastic, inspiring tone. Include multiple subheadings. Amazon KDP ready formatting.""",
        
        "chapter_8": f"""Write a complete 1500-2500 word Chapter 8 "The Final Chapter" about {person_name}'s lasting legacy and final years.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Focus on their enduring influence and how they're remembered today.
        Enthusiastic, inspiring tone. Include multiple subheadings. Amazon KDP ready formatting.""",
        
        "conclusion": f"""Write a complete 1500-2000 word conclusion "Your Turn" for {person_name}'s biography.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Inspire readers to pursue their own dreams and make a difference.
        Connect {person_name}'s story to the reader's potential.
        Enthusiastic, inspiring tone. Include proper formatting. Amazon KDP ready.""",
        
        "about_author": f"""Write a professional "About the Author" section for S.B. Philip, author of inspiring biographies for young readers. Mention expertise in making complex stories accessible to ages 9-14, passion for inspiring the next generation, and other works by Legacy Legends Press.""",
        
        "description": f"""Write a compelling Amazon book description for "{person_name}: The Inspiring Story" by S.B. Philip. Target parents, teachers, and young readers ages 9-14. Include key selling points, what readers will learn, and why this biography matters. Use Amazon-optimized formatting with bullet points.""",
        
        "keywords": f"""Generate 7 high-impact Amazon KDP keywords for "{person_name}: The Inspiring Story" targeting ages 9-14. Focus on biography, inspiration, young readers, {person_name}, role models, success stories, and educational content. List one per line.""",
        
        "categories": f"""Suggest the best Amazon KDP categories for "{person_name}: The Inspiring Story" - a biography for ages 9-14. Provide primary and secondary category recommendations with full category paths.""",
        
        "cover_prompt": f"""Create a detailed AI art prompt for generating a book cover for "{person_name}: The Inspiring Story" by S.B. Philip, Legacy Legends Press. Target ages 9-14. Include visual style, colors, imagery, text placement, and mood. Make it appealing to young readers and parents."""
    }
    
    prompt = section_prompts.get(section_key, f"Write about {person_name} - {section_title}")

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/legacy-legends-press",
        "X-Title": "Legacy Legends Press Biography Bot"
    }
    
    # Adjust max_tokens based on section type
    max_tokens = 4000  # Default for full chapters
    if section_key in ["title_page", "copyright", "toc", "keywords", "categories"]:
        max_tokens = 1000
    elif section_key in ["about_author", "description", "cover_prompt"]:
        max_tokens = 1500
    
    data = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": max_tokens,
        "temperature": 0.7
    }
    
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120)) as session:
        try:
            async with session.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=data
            ) as response:
                result = await response.json()
                
                if response.status == 200:
                    content = result["choices"][0]["message"]["content"]
                    # Ensure content is properly formatted and market-ready
                    if not content.strip():
                        return f"Error: Empty response from API for {section_title}"
                    return content
                else:
                    error_msg = result.get('error', {})
                    if isinstance(error_msg, dict):
                        error_msg = error_msg.get('message', 'Unknown error')
                    print(f"API Error {response.status}: {error_msg}")
                    return f"Error generating content: {error_msg}"
        except asyncio.TimeoutError:
            print("API request timed out")
            return "Error: Request timed out. Please try again."
        except Exception as e:
            print(f"API connection error: {str(e)}")
            return f"Error connecting to API: {str(e)}"

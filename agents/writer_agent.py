import os
import asyncio
import aiohttp
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("MODEL", "openrouter/google/gemini-2.0")

# Book structure for Legacy Legends Press
BOOK_STRUCTURE = {
    "introduction": "Introduction: The Spark",
    "chapter_1": "Chapter 1: The Origin Story", 
    "chapter_2": "Chapter 2: The Turning Point",
    "chapter_3": "Chapter 3: The Failure Arc",
    "chapter_4": "Chapter 4: The Great Achievement",
    "chapter_5": "Chapter 5: A Day in the Life",
    "chapter_6": "Chapter 6: Impact & Legacy",
    "conclusion": "Conclusion: Your Turn"
}

async def write_section(person_name, chapter_key, section_num=1, total_sections=3):
    """Generate a 500-word section for Legacy Legends Press biography"""
    
    chapter_title = BOOK_STRUCTURE[chapter_key]
    
    # Create detailed prompts for each chapter type
    chapter_prompts = {
        "introduction": f"""Write an engaging introduction titled "The Spark" for a biography of {person_name}. 
        This is for ages 9-14, published by Legacy Legends Press, written by S.B. Philip.
        Start with a hook that captures what made {person_name} extraordinary. 
        Use enthusiastic, modern tone. Exactly 500 words. Include proper headings and subheadings.""",
        
        "chapter_1": f"""Write Chapter 1 "The Origin Story" section {section_num} of {total_sections} about {person_name}'s early life and childhood.
        For ages 9-14, Legacy Legends Press, by S.B. Philip. 
        Focus on formative experiences, family background, early signs of greatness.
        Enthusiastic, modern tone. Exactly 500 words. Include subheadings.""",
        
        "chapter_2": f"""Write Chapter 2 "The Turning Point" section {section_num} of {total_sections} about {person_name}'s pivotal moment.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Focus on the key decision, event, or realization that changed everything.
        Enthusiastic, modern tone. Exactly 500 words. Include subheadings.""",
        
        "chapter_3": f"""Write Chapter 3 "The Failure Arc" section {section_num} of {total_sections} about {person_name}'s struggles and setbacks.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Show how they overcame obstacles, learned from mistakes, built resilience.
        Enthusiastic, modern tone. Exactly 500 words. Include subheadings.""",
        
        "chapter_4": f"""Write Chapter 4 "The Great Achievement" section {section_num} of {total_sections} about {person_name}'s major breakthrough.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Focus on their most famous accomplishment and how they achieved it.
        Enthusiastic, modern tone. Exactly 500 words. Include subheadings.""",
        
        "chapter_5": f"""Write Chapter 5 "A Day in the Life" section {section_num} of {total_sections} showing {person_name}'s daily routine at their peak.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Make it feel like readers are following them through a typical day.
        Enthusiastic, modern tone. Exactly 500 words. Include subheadings.""",
        
        "chapter_6": f"""Write Chapter 6 "Impact & Legacy" section {section_num} of {total_sections} about {person_name}'s lasting influence.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Show how their work changed the world and continues to matter today.
        Enthusiastic, modern tone. Exactly 500 words. Include subheadings.""",
        
        "conclusion": f"""Write the conclusion "Your Turn" for {person_name}'s biography.
        For ages 9-14, Legacy Legends Press, by S.B. Philip.
        Inspire readers to pursue their own dreams and make a difference.
        Connect {person_name}'s story to the reader's potential.
        Enthusiastic, modern tone. Exactly 500 words. Include proper formatting."""
    }
    
    prompt = chapter_prompts.get(chapter_key, f"Write about {person_name} - {chapter_title}")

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
        "max_tokens": 800,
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
                        return f"Error: Empty response from API for {chapter_title}"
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

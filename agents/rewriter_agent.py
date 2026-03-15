import os
import aiohttp
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("MODEL")

async def rewrite_section(text, notes):
    """
    Rewrite a section based on critic feedback to improve quality.
    """
    
    prompt = f"""Please rewrite the following text to address these specific issues: {notes}

Original text:
{text}

Rewrite it to be more engaging, clearer, and factually accurate while maintaining the same topic and approximately 500 words. Make it a professional book section with engaging narrative for global readers."""
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 800,
        "temperature": 0.7
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data
        ) as response:
            result = await response.json()
            
            if response.status == 200:
                return result["choices"][0]["message"]["content"]
            else:
                return f"Error rewriting content: {result.get('error', 'Unknown error')}"

import os
import asyncio
import aiohttp
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("MODEL")

async def write_section(topic):
    """Generate a 500-word section using OpenRouter API"""
    
    prompt = f"""Write a professional book section about: {topic}. 500 words. Engaging narrative for global readers."""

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
                return f"Error generating content: {result.get('error', 'Unknown error')}"

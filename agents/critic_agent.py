import os
import json
import aiohttp
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("MODEL")

async def critic_section(text):
    """
    Critique AI-written text for clarity, accuracy, engagement, and quality.
    Returns a dictionary with scores and improvement notes.
    """
    
    prompt = f"""
    Please critique the following text on these dimensions:
    1. Clarity (1-10): How clear and easy to understand is the writing?
    2. Accuracy (1-10): How factually accurate does the content appear?
    3. Engagement (1-10): How engaging and interesting is the writing?
    4. Overall Quality (1-10): Overall assessment of the writing quality.
    
    Provide specific improvement notes if any scores are below 8.
    
    Text to critique:
    {text}
    
    Respond in JSON format:
    {{
        "clarity": <score>,
        "accuracy": <score>, 
        "engagement": <score>,
        "overall": <score>,
        "notes": "<specific improvement suggestions or 'Good quality' if no major issues>"
    }}
    """
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data
        ) as response:
            result = await response.json()
            
    try:
        critique_text = result["choices"][0]["message"]["content"]
        # Parse JSON response
        critique = json.loads(critique_text)
        return critique
    except (KeyError, json.JSONDecodeError) as e:
        # Fallback if parsing fails
        return {
            "clarity": 7,
            "accuracy": 7,
            "engagement": 7,
            "overall": 7,
            "notes": f"Error parsing critique: {str(e)}"
        }

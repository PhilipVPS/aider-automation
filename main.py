import os
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

def ask_ai(topic):
    """Generate a book outline using OpenRouter API"""
    
    if not OPENROUTER_API_KEY:
        return "Error: OpenRouter API key not found. Please set OPENROUTER_API_KEY in your .env file."
    
    prompt = f"""Create a detailed book outline for a book about: {topic}

Please provide:
1. A compelling book title
2. A brief description of the book's purpose and target audience
3. 8-12 chapter titles with brief descriptions of what each chapter will cover
4. Key themes and takeaways

Format the response in a clear, structured way."""

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "anthropic/claude-3-haiku",
        "messages": [
            {
                "role": "user", 
                "content": prompt
            }
        ],
        "max_tokens": 2000,
        "temperature": 0.7
    }
    
    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"]
        
    except requests.exceptions.RequestException as e:
        return f"Error connecting to OpenRouter: {str(e)}"
    except KeyError as e:
        return f"Error parsing response: {str(e)}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"

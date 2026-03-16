import requests
import time
import os

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


# ------------------------------
# Ultra Stable AI Call
# ------------------------------
def call_ai(model, prompt, max_tokens=1200, retries=3):

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0.7
    }

    for attempt in range(retries):
        try:
            r = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=60)
            data = r.json()

            if "choices" in data:
                return data["choices"][0]["message"]["content"]

        except Exception as e:
            print("AI error:", e)

        time.sleep(3)

    return "AI generation failed after retries."


# ------------------------------
# Strategist Agent
# ------------------------------
def strategist(topic):

    prompt = f"""
Create a motivational biography chapter plan about {topic}.

Return:
- Chapter title
- 7 section titles
Target readers: young adults
"""

    return call_ai("google/gemini-2.0-flash-001", prompt)


# ------------------------------
# Researcher Agent
# ------------------------------
def researcher(topic):

    prompt = f"""
Provide verified factual notes about {topic}.
Return bullet points only.
"""

    return call_ai("deepseek/deepseek-chat", prompt)


# ------------------------------
# Writer Agent
# ------------------------------
def writer(section_title, topic, research):

    prompt = f"""
Write a motivational biography section.

Topic: {topic}

Section: {section_title}

Research:
{research}

Write 450 words.
Use storytelling style.
"""

    return call_ai("qwen/qwen-2.5-coder-32b-instruct", prompt)


# ------------------------------
# Auditor Agent
# ------------------------------
def auditor(text):

    prompt = f"""
Improve the following text.

Fix:
- grammar
- repetition
- flow

Return improved version.

{text}
"""

    return call_ai("anthropic/claude-3.5-sonnet", prompt)


# ------------------------------
# Finalizer Agent
# ------------------------------
def finalizer(title, sections):

    chapter = f"# {title}\n\n"

    for s in sections:
        chapter += s + "\n\n"

    return chapter


# ------------------------------
# Chapter Generator
# ------------------------------
def generate_chapter(topic, progress_callback=None):

    if progress_callback:
        progress_callback("📊 Strategist planning chapter...")

    plan = strategist(topic)

    if progress_callback:
        progress_callback("🔎 Researcher verifying facts...")

    research = researcher(topic)

    section_titles = [
        "Early Life",
        "School Struggles",
        "Curiosity Awakens",
        "The Patent Office Years",
        "The Miracle Year",
        "Global Recognition",
        "Lessons for Young Minds"
    ]

    sections = []

    for i, title in enumerate(section_titles):

        if progress_callback:
            progress_callback(f"✍ Writer generating section {i+1}/7...")

        text = writer(title, topic, research)

        if progress_callback:
            progress_callback(f"🔍 Auditor reviewing section {i+1}/7...")

        text = auditor(text)

        sections.append(f"## {title}\n\n{text}")

    chapter = finalizer(topic, sections)

    save_path = f"chapter_{topic.replace(' ','_')}.md"

    with open(save_path, "w") as f:
        f.write(chapter)

    return chapter

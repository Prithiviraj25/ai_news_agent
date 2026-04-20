import json
import os
from typing import List
from datetime import datetime



# ---------------- CONFIG ----------------
BATCH_SIZE = 2
date = datetime.now().strftime("%Y-%m-%d")
INPUT_FILE = f"data/raw/news_{date}.json"
OUTPUT_FILE = f"data/processed/news_{date}.json"

from groq import Groq
import os
from dotenv import load_dotenv  
load_dotenv()  # Load environment variables from .env file
client = Groq(api_key=os.environ["GROQ_API_KEY"])

# ---------------- BATCHING ----------------
def batch_articles(articles: List[dict], batch_size: int):
    for i in range(0, len(articles), batch_size):
        yield articles[i:i + batch_size]


# ---------------- MAP STEP ----------------
def summarize_batch(batch: List[dict]) -> dict:
    prompt = f"""
You are an AI news analyst.

You are given a batch of articles in JSON.

Tasks:
1. Extract key insights
2. Ignore noise or junk
3. Focus on AI / tech developments

Return STRICT JSON:

{{
  "batch_summary": "...",
  "key_points": ["...", "..."]
}}

DATA:
{json.dumps(batch, indent=2)}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",  # fast + cheap
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )

    content = response.choices[0].message.content

    try:
        return json.loads(content)
    except:
        return {"batch_summary": content, "key_points": []}


# ---------------- REDUCE STEP ----------------
def aggregate_summaries(summaries: List[dict]) -> dict:
    prompt = f"""
You are creating a final AI newsletter.

You are given multiple batch summaries.

Tasks:
1. Combine insights
2. Remove repetition
3. Highlight most important AI trends

Return STRICT JSON:

{{
  "final_summary": "...",
  "top_trends": ["...", "..."],
  "notable_insights": ["...", "..."]
}}

DATA:
{json.dumps(summaries, indent=2)}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )

    content = response.choices[0].message.content

    try:
        return json.loads(content)
    except:
        return {"final_summary": content}

def format_newsletter(data):
    text = "🧠 AI NEWS SUMMARY\n\n"

    text += f"{data.get('final_summary', '')}\n\n"

    text += "🔥 Top Trends:\n"
    for t in data.get("top_trends", []):
        text += f"• {t}\n"

    text += "\n💡 Insights:\n"
    for i in data.get("notable_insights", []):
        text += f"• {i}\n"

    return text

# ---------------- MAIN PIPELINE ----------------
def run_pipeline():
    print("🚀 Loading articles...")

    with open(INPUT_FILE, "r") as f:
        articles = json.load(f)

    print(f"📰 Total articles: {len(articles)}")

    # -------- MAP PHASE --------
    summaries = []

    for i, batch in enumerate(batch_articles(articles, BATCH_SIZE)):
        print(f"⚡ Processing batch {i+1}")

        summary = summarize_batch(batch)
        summaries.append(summary)

    # -------- REDUCE PHASE --------
    print("🧠 Aggregating final newsletter...")

    final_output = aggregate_summaries(summaries)

    #----- twilio whatsapp notification -----
    from utils.whatsapp import send_whatsapp_message

    newsletter_text = format_newsletter(final_output)

    send_whatsapp_message(newsletter_text)

    # -------- SAVE OUTPUT --------
    os.makedirs("data/processed", exist_ok=True)

    with open(OUTPUT_FILE, "w") as f:
        json.dump(final_output, f, indent=2)

    print(f"✅ Newsletter saved to {OUTPUT_FILE}")

    return final_output


def run_pipeline():
    print("🚀 Loading articles...")

    with open(INPUT_FILE, "r") as f:
        articles = json.load(f)

    summaries = []

    for i, batch in enumerate(batch_articles(articles, BATCH_SIZE)):
        print(f"⚡ Processing batch {i+1}")
        summary = summarize_batch(batch)
        summaries.append(summary)

    final_output = aggregate_summaries(summaries)

    os.makedirs("data/processed", exist_ok=True)

    with open(OUTPUT_FILE, "w") as f:
        json.dump(final_output, f, indent=2)

    print(f"✅ Newsletter saved to {OUTPUT_FILE}")

    return final_output
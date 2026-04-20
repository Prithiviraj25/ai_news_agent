from datetime import date
import json
import os
from twilio.rest import Client
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()




# ---------------- FORMAT FUNCTION ----------------
def format_newsletter(data):
    sections = []

    # --- Summary ---
    if data.get("final_summary"):
        summary = "🧠 AI NEWS SUMMARY\n\n" + data["final_summary"]
        sections.append(summary)

    # --- Trends ---
    if data.get("top_trends"):
        trends = "🔥 Top Trends:\n"
        for t in data["top_trends"]:
            trends += f"• {t}\n"
        sections.append(trends.strip())

    # --- Insights ---
    if data.get("notable_insights"):
        insights = "💡 Insights:\n"
        for i in data["notable_insights"]:
            insights += f"• {i}\n"
        sections.append(insights.strip())

    return sections

# ---------------- WHATSAPP SEND ----------------
def send_whatsapp_message(message: str):
    client = Client(
        os.getenv("TWILIO_ACCOUNT_SID"),
        os.getenv("TWILIO_AUTH_TOKEN")
    )

    msg = client.messages.create(
        body=message,
        from_=os.getenv("TWILIO_WHATSAPP_NUMBER"),
        to=os.getenv("YOUR_PHONE_NUMBER")
    )

    print(f"✅ Message sent: {msg.sid}")


# ---------------- MAIN FUNCTION ----------------
def send_from_json(file_path: str):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"{file_path} not found")

    with open(file_path, "r") as f:
        data = json.load(f)

    sections = format_newsletter(data)

    for section in sections:
        # optional safety trim (rarely needed now)
        section = section[:1500]

        send_whatsapp_message(section)

def run_pipeline():
    date = datetime.now().strftime("%Y-%m-%d")
    file_path  = f"data/processed/news_{date}.json"
    
    send_from_json(file_path)
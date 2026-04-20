from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

# 🔥 Make your project importable
import sys
sys.path.append("/usr/local/airflow/include/ai_news_agent")

# 🔥 Import your actual pipeline functions
from pipeline.fetch_all_news import run_pipeline as fetch_news
from pipeline.generate_newsletter import run_pipeline as generate_newsletter
from pipeline.send_whatsapp_message import send_from_json


# ---------------- DEFAULT CONFIG ----------------
default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}


# ---------------- TASK FUNCTIONS ----------------
def run_fetch():
    print("🚀 Fetching news...")
    fetch_news()


def run_generate():
    print("🧠 Generating newsletter...")
    generate_newsletter()


def run_send():
    print("📱 Sending WhatsApp message...")
    send_from_json("data/processed/newsletter.json")


# ---------------- DAG ----------------
with DAG(
    dag_id="ai_news_pipeline",
    default_args=default_args,
    description="AI News → LLM → WhatsApp pipeline",
    schedule="40 8 * * *",   # 🔥 Runs daily at 8 AM
    start_date=datetime(2026, 4, 1),
    catchup=False,
    tags=["ai", "news", "llm"],
) as dag:

    # 🔥 Task 1: Fetch news
    fetch_task = PythonOperator(
        task_id="fetch_news",
        python_callable=run_fetch,
    )

    # 🔥 Task 2: Generate newsletter
    generate_task = PythonOperator(
        task_id="generate_newsletter",
        python_callable=run_generate,
    )

    # 🔥 Task 3: Send WhatsApp
    send_task = PythonOperator(
        task_id="send_whatsapp",
        python_callable=run_send,
    )

    # 🔥 Pipeline flow
    fetch_task >> generate_task >> send_task
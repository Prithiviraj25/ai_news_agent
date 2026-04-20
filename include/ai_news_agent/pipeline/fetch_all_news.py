import os
import json
from datetime import datetime

from config.sources import SOURCES
from config.paths import raw_data_path
from ingestion.rss_fetcher import fetch_rss_links
from ingestion.scraper import fetch_article_full
from processing.filter import is_valid_article

RAW_DATA_PATH = raw_data_path
seen_urls = set()
def ensure_dir():
    os.makedirs(RAW_DATA_PATH, exist_ok=True)


def save_to_json(data, filename):
    path = os.path.join(RAW_DATA_PATH, filename)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\nSaved data to {path}")


def fetch_all_news():
    all_articles = []

    for source in SOURCES:
        print(f"\n🔎 Fetching from: {source['name']}")

        try:
            if source["type"] == "rss":
                links = fetch_rss_links(source, limit=source.get("limit", 5))
            else:
                print(f"Unsupported source type: {source['type']}")
                continue

            for item in links:
                url = item["url"]

                try:
                    article = fetch_article_full(url)

                    # 🔥 Filter step
                    # if not is_valid_article(article):
                    #     print(f"Filtered out: {article.get('title')}")
                    #     continue

                    # 🔥 Deduplication step (optional but recommended)
                    if article["url"] in seen_urls:
                        continue

                    seen_urls.add(article["url"])

                    # enrich metadata
                    article["source"] = source["name"]
                    article["fetched_at"] = datetime.now().isoformat()

                    all_articles.append(article)

                except Exception as e:
                    print(f"❌ Error fetching article: {url} | {e}")

        except Exception as e:
            print(f"❌ Error with source {source['name']}: {e}")

    return all_articles


def run_pipeline():
    ensure_dir()
    print("🚀 Starting news ingestion...\n")

    data = fetch_all_news()

    filename = f"news_{datetime.now().date()}.json"
    save_to_json(data, filename)

    print(f"\n✅ Total articles collected: {len(data)}")

    return data
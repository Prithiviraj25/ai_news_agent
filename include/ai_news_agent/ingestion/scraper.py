from scrapling.fetchers import Fetcher
from datetime import datetime


# ---------------- DATE ----------------
def extract_date_from_url(url: str):
    try:
        parts = url.split("/")
        return f"{parts[3]}-{parts[4]}-{parts[5]}"
    except:
        return None


def extract_date_from_meta(page):
    return (
        page.css("time::attr(datetime)").get()
        or page.css('meta[property="article:published_time"]::attr(content)').get()
    )


# ---------------- TITLE ----------------
def extract_title(page):
    return (
        page.css("h1::text").get()
        or page.css("h1 span::text").get()
        or page.css("meta[property='og:title']::attr(content)").get()
        or page.css("meta[name='title']::attr(content)").get()
        or page.css("title::text").get()
    )


# ---------------- AUTHOR ----------------
def extract_author(page):
    return (
        page.css('[rel="author"]::text').get()
        or page.css('meta[name="author"]::attr(content)').get()
    )


# ---------------- CONTENT ----------------
def extract_content(page):
    paragraphs = (
        page.css("article p::text").getall()
        or page.css("main p::text").getall()
        or page.css("div[class*='content'] p::text").getall()
        or page.css("section p::text").getall()
        or page.css("div.prose p::text").getall()       # HuggingFace
        or page.css("div.markdown p::text").getall()    # HuggingFace alt
        or page.css("p::text").getall()
    )

    cleaned = [p.strip() for p in paragraphs if p and p.strip()]
    return " ".join(cleaned)


# ---------------- MAIN ----------------
def fetch_article_full(url: str):
    page = Fetcher.get(url)

    title = extract_title(page)
    author = extract_author(page)
    content = extract_content(page)

    published_date = extract_date_from_meta(page) or extract_date_from_url(url)

    return {
        "title": title.strip() if title else None,
        "author": author.strip() if author else None,
        "content": content,
        "url": url,
        "published_date": published_date,
        "scraped_at": datetime.now().isoformat()
    }
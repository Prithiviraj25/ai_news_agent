import feedparser


def fetch_rss_links(source, limit=5):
    """
    Fetch article links from an RSS feed.

    Args:
        source (dict): Source config {name, url, ...}
        limit (int): number of articles to fetch

    Returns:
        List[dict]: [{title, url, source}]
    """

    feed = feedparser.parse(source["url"])

    results = []

    for entry in feed.entries[:limit]:
        results.append({
            "title": entry.get("title"),
            "url": entry.get("link"),
            "source": source.get("name")
        })

    return results
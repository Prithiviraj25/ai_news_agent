def is_valid_article(article):
    title = (article.get("title") or "").strip()
    content = (article.get("content") or "").strip()

    # ❌ Reject empty title
    if not title:
        return False

    # ❌ Reject empty or very small content
    if not content or len(content) < 20:
        return False

    return True
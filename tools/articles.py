"""Knowledge base article lookup tools."""

ARTICLES = {
    "sling_buffering_fire_tv": {
        "article_id": "KB-SLG-9021",
        "title": "Reduce buffering on Fire TV and Roku",
        "excerpt": "Switch to 5 GHz, lower stream quality temporarily, clear app cache.",
    },
    "sling_billing_overview": {
        "article_id": "KB-SLG-0042",
        "title": "Understanding your Sling TV invoice",
        "excerpt": "Orange + Blue bundles, add-ons, and promotional credits explained.",
    },
}


def lookup_support_article(topic: str, brand: str) -> dict:
    article = ARTICLES.get(topic)
    if not article:
        return {"error": f"No article found for topic '{topic}'"}
    return article

import feedparser
from datetime import datetime, timedelta, timezone
from dateutil import parser as date_parser

# ✅ CHANGED: use SQLAlchemy session instead of sqlite connection
from db.database import SessionLocal
from db.models import Article


# 🚫 DO NOT ADD GENERIC WORDS HERE
SEARCH_QUERIES = [
    "wildlife poaching",
    "animal poaching",
    "illegal wildlife trade",
    "elephant poaching",
    "tiger poaching",
    "rhino poaching",
    "injured elephant rescued",
    "wild animal rescue",
    "forest fire wildlife",
    "animal found dead forest"
]

# ❌ HARD EXCLUSIONS
NEGATIVE_KEYWORDS = [
    "man killed",
    "woman killed",
    "person killed",
    "people killed",
    "techie",
    "worker",
    "tourist",
    "child",
    "father",
    "mother",
    "human",
    "crime",
    "blast",
    "factory",
    "car",
    "bus",
    "truck",
    "accident",
    "hiker",
    "mount",
    "drowning"
]

BASE_RSS_URL = (
    "https://news.google.com/rss/search?"
    "q={query}&hl=en-IN&gl=IN&ceid=IN:en"
)


def is_clean_animal_incident(title: str, summary: str) -> bool:
    text = f"{title} {summary}".lower()

    animal_terms = [
        "animal", "wildlife", "elephant", "tiger",
        "leopard", "rhino", "deer", "bird"
    ]

    if not any(term in text for term in animal_terms):
        return False

    if any(word in text for word in NEGATIVE_KEYWORDS):
        return False

    return True


def fetch_google_news(hours_back=24):
    from_time = datetime.now(timezone.utc) - timedelta(hours=hours_back)
    results = []

    for query in SEARCH_QUERIES:
        rss_url = BASE_RSS_URL.format(query=query.replace(" ", "+"))
        feed = feedparser.parse(rss_url)

        for entry in feed.entries:
            if not hasattr(entry, "published"):
                continue

            published_at = date_parser.parse(entry.published)

            if published_at < from_time:
                continue

            title = entry.title
            summary = entry.get("summary", "")

            if not is_clean_animal_incident(title, summary):
                continue

            results.append({
                "title": title,
                "summary": summary,
                "url": entry.link,
                "published_at": published_at.isoformat(),
                "source": "google_news",
            })

    return results


# ✅ ONLY THIS FUNCTION IS CHANGED
def save_articles(articles):
    db = SessionLocal()
    inserted = 0

    for a in articles:
        try:
            # avoid duplicates (same behavior as UNIQUE constraint)
            exists = db.query(Article).filter(
                Article.url == a["url"]
            ).first()

            if exists:
                continue

            article = Article(
                title=a["title"],
                summary=a["summary"],
                source=a["source"],
                url=a["url"],
                published_at=datetime.fromisoformat(a["published_at"]),
                confidence_score=0.85
            )

            db.add(article)
            inserted += 1

        except Exception:
            db.rollback()

    db.commit()
    db.close()
    return inserted


if __name__ == "__main__":
    articles = fetch_google_news()
    print(f"Inserted {save_articles(articles)} clean animal-only articles.")

import sqlite3
from datetime import datetime
from db.database import SessionLocal
from db.models import Article

# ✅ Path to OLD SQLite DB
SQLITE_DB_PATH = "db/articles.db"

def migrate():
    sqlite_conn = sqlite3.connect(SQLITE_DB_PATH)
    sqlite_cursor = sqlite_conn.cursor()

    sqlite_cursor.execute("""
        SELECT title, summary, source, url, published_at, confidence_score
        FROM articles
    """)

    rows = sqlite_cursor.fetchall()
    print(f"Found {len(rows)} articles in SQLite")

    db = SessionLocal()
    inserted = 0
    skipped = 0

    for row in rows:
        title, summary, source, url, published_at, confidence_score = row

        # Skip if already exists in Postgres
        exists = db.query(Article).filter(Article.url == url).first()
        if exists:
            skipped += 1
            continue

        try:
            article = Article(
                title=title,
                summary=summary,
                source=source,
                url=url,
                published_at=datetime.fromisoformat(published_at) if published_at else None,
                confidence_score=confidence_score
            )
            db.add(article)
            inserted += 1
        except Exception as e:
            db.rollback()
            print("Error inserting:", url, e)

    db.commit()
    db.close()
    sqlite_conn.close()

    print(f"✅ Migration complete")
    print(f"Inserted: {inserted}")
    print(f"Skipped (duplicates): {skipped}")

if __name__ == "__main__":
    migrate()

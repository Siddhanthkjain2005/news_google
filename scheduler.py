import time
from google_news import fetch_google_news, save_articles

FETCH_INTERVAL_MINUTES = 15

def run():
    print("Google News scheduler started...")
    while True:
        articles = fetch_google_news(hours_back=2)
        inserted = save_articles(articles)
        print(f"[Scheduler] Inserted {inserted} new articles.")
        time.sleep(FETCH_INTERVAL_MINUTES * 60)

if __name__ == "__main__":
    run()

import time
import feedparser
import psycopg2
import os
from datetime import datetime
import schedule

# 1. 環境変数の読み込み
DB_HOST = os.environ.get('DB_HOST', 'db')
DB_NAME = os.environ.get('DB_NAME', 'techboard')
DB_USER = os.environ.get('DB_USER', 'user')
DB_PASS = os.environ.get('DB_PASS', 'password')

USER_AGENT = os.environ.get('APP_USER_AGENT', 'Sadamatsu-Crawler/1.0')
RSS_URLS = [url.strip() for url in os.environ.get('RSS_URLS', 'https://zenn.dev/feed').split(',')]
FETCH_INTERVAL = int(os.environ.get('FETCH_INTERVAL_HOURS', 8))

feed_caches = {}

def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

def init_db():
    """テーブルが存在しない場合の初期化処理"""
    print(f"[{datetime.now()}] Initializing database schema...")
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS articles (
        id SERIAL PRIMARY KEY,
        title VARCHAR(255) NOT NULL,
        link TEXT UNIQUE NOT NULL,
        summary TEXT,
        published_at TIMESTAMP,
        source VARCHAR(50) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(create_table_sql)
                conn.commit()
                print("Success: Database schema is ready.")
    except psycopg2.Error as db_err:
        print(f"Database Error during initialization: {db_err}")
        raise

def fetch_articles():
    print(f"[{datetime.now()}] Fetching articles from {len(RSS_URLS)} sources...")
    
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                total_inserted = 0
                
                # 複数のRSS URLをループで処理
                for rss_url in RSS_URLS:
                    source_name = "Zenn" if "zenn.dev" in rss_url else "Other"
                    
                    # キャッシュ情報の取得
                    cache = feed_caches.get(rss_url, {'etag': None, 'modified': None})
                    
                    feed = feedparser.parse(
                        rss_url, 
                        agent=USER_AGENT, 
                        etag=cache['etag'], 
                        modified=cache['modified']
                    )
                    
                    # ステータスコードが304 (Not Modified) なら、更新がないのでDB処理をスキップ
                    if getattr(feed, 'status', 200) == 304:
                        print(f"Skipped {rss_url}: No new updates (304 Not Modified).")
                        continue
                    
                    # 次回アクセス用にキャッシュを更新
                    feed_caches[rss_url] = {
                        'etag': getattr(feed, 'etag', cache['etag']),
                        'modified': getattr(feed, 'modified', cache['modified'])
                    }

                    inserted_count = 0
                    for entry in feed.entries:
                        title = entry.title
                        link = entry.link
                        summary = entry.get('summary', '')
                        
                        published_parsed = entry.get('published_parsed')
                        if published_parsed:
                            published_at = datetime.fromtimestamp(time.mktime(published_parsed))
                        else:
                            published_at = datetime.now()
                        
                        sql = """
                        INSERT INTO articles (title, link, summary, published_at, source)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (link) DO NOTHING;
                        """
                        cur.execute(sql, (title, link, summary, published_at, source_name))
                        
                        if cur.rowcount > 0:
                            inserted_count += 1
                            total_inserted += 1
                            
                    print(f"Processed {rss_url}: Inserted {inserted_count} new articles.")
                
                conn.commit()
                print(f"[{datetime.now()}] Fetch cycle complete. Total new: {total_inserted}")
                
    except psycopg2.Error as db_err:
        print(f"Database Error: {db_err}")
    except Exception as e:
        print(f"Unexpected Error: {e}")

# 2. 起動シーケンス
init_db()
fetch_articles()

schedule.every(FETCH_INTERVAL).hours.do(fetch_articles)
print(f"Crawler started. Waiting for schedule ({FETCH_INTERVAL} hours interval)...")

while True:
    schedule.run_pending()
    time.sleep(60)
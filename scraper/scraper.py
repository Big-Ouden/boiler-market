import praw
import json
import os
import time
from datetime import datetime, timedelta
from prawcore.exceptions import TooManyRequests

# === Reddit API setup ===
reddit = praw.Reddit(
    client_id="pGW-foOCbBu4jQw7v7qWjg",
    client_secret="wpgQbZHB9NwrsjJKa9kGR5FMHl06Zw",
    password="v`z$cZ&5k%L5HxCWbc`#UN^`FNfS3",
    username="Status-Dragonfruit57",
    user_agent="testing script",
)

# === Configuration ===
OUTPUT_FILE = "scraper/posts.json"
PROGRESS_FILE = "progress.json"
TICKERS_FILE = "tickers.txt"  # One ticker per line
SUBREDDITS = "investing+StockMarket+WallStreetbetsELITE+economy+wallstreetbets+options+Daytrading"
SEARCH_MONTHS_BACK = 1  # How many months back to search
BATCH_SIZE = 100  # Posts per batch
SLEEP_BETWEEN_POSTS = 2  # seconds between processing each post
SLEEP_ON_RATE_LIMIT = 120  # seconds to wait when rate limited

# Tag variable for search query - will search for posts mentioning these tickers
TAG = ""  # Will be built from tickers file

# === Helper functions ===
def load_json(filename, default):
    if os.path.exists(filename):
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def save_json(filename, data):
    tmp = filename + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, filename)

def load_tickers():
    """Load NASDAQ tickers from file"""
    if not os.path.exists(TICKERS_FILE):
        print(f"⚠️  {TICKERS_FILE} not found. Creating sample file...")
        # Create a sample file with some popular tickers
        sample_tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META"]
        with open(TICKERS_FILE, "w") as f:
            f.write("\n".join(sample_tickers))
        return sample_tickers
    
    with open(TICKERS_FILE, "r") as f:
        tickers = [line.strip().upper() for line in f if line.strip()]
    return tickers

def build_search_query(tickers):
    """Build Reddit search query for tickers (max ~512 chars for Reddit API)"""
    # Reddit search has character limits, so we'll search in batches if needed
    # For now, create OR query with $ prefix (common stock notation)
    queries = []
    current_query = []
    current_length = 0
    
    for ticker in tickers:
        # Add both $TICKER and TICKER formats
        term = f"${ticker} OR {ticker}"
        term_length = len(term) + 4  # account for " OR "
        
        if current_length + term_length > 400:  # Leave room for safety
            queries.append(" OR ".join(current_query))
            current_query = [term]
            current_length = term_length
        else:
            current_query.append(term)
            current_length += term_length
    
    if current_query:
        queries.append(" OR ".join(current_query))
    
    return queries

def flatten_comment(comment, max_depth=2, current_depth=0):
    """Recursively extract comment + subcomments"""
    subcomments = []
    if current_depth < max_depth and hasattr(comment, "replies"):
        for reply in comment.replies:
            subcomments.append(flatten_comment(reply))
    return {
        "body": comment.body,
        "date": comment.created_utc,
        "score": comment.score,
        "subcomments": subcomments,
    }

def get_all_comments(submission):
    """Fetch all comments for a submission"""
    try:
        submission.comments.replace_more(limit=None)
        return [flatten_comment(c) for c in submission.comments]
    except Exception as e:
        print(f"    ⚠️  Error loading comments: {e}")
        return []

def contains_ticker(text, tickers):
    """Check if text contains any of the tickers"""
    text_upper = text.upper()
    for ticker in tickers:
        if f"${ticker}" in text_upper or f" {ticker} " in text_upper or text_upper.startswith(f"{ticker} ") or text_upper.endswith(f" {ticker}"):
            return True
    return False

# === Main scraping ===
def main():
    posts_data = load_json(OUTPUT_FILE, {})
    progress = load_json(PROGRESS_FILE, {
        "subreddits_processed": [],
        "current_search_query_index": 0,
        "last_post_timestamp": None
    })
    
    # Load tickers and build search queries
    tickers = load_tickers()
    print(f"📊 Loaded {len(tickers)} tickers from {TICKERS_FILE}")
    
    search_queries = build_search_query(tickers)
    print(f"🔍 Generated {len(search_queries)} search queries")
    
    # Calculate time range
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(days=30 * SEARCH_MONTHS_BACK)
    start_timestamp = int(start_time.timestamp())
    end_timestamp = int(end_time.timestamp())
    
    print(f"📅 Searching from {start_time.strftime('%Y-%m-%d')} to {end_time.strftime('%Y-%m-%d')}")
    print(f"🎯 Subreddits: {SUBREDDITS}")
    
    subreddit = reddit.subreddit(SUBREDDITS)
    total_new_posts = 0
    
    # Process each search query
    for query_idx, query in enumerate(search_queries):
        if query_idx < progress.get("current_search_query_index", 0):
            continue
        
        print(f"\n{'='*60}")
        print(f"Query {query_idx + 1}/{len(search_queries)}: {query[:100]}...")
        print(f"{'='*60}")
        
        try:
            # Search with time filter
            submissions = subreddit.search(
                query,
                sort="new",
                time_filter="week",  # Reddit's built-in filter
                limit=None  # Get all results
            )
            
            batch_count = 0
            for submission in submissions:
                # Double-check timestamp is in range
                if submission.created_utc < start_timestamp or submission.created_utc > end_timestamp:
                    continue
                
                # Skip if already processed
                if submission.id in posts_data:
                    continue
                
                # Verify ticker mention in title or body
                combined_text = f"{submission.title} {submission.selftext}"
                if not contains_ticker(combined_text, tickers):
                    continue
                
                try:
                    print(f"[{batch_count + 1}] Scraping: {submission.title[:60]}")
                    
                    post_entry = {
                        "title": submission.title,
                        "body": submission.selftext,
                        "date": submission.created_utc,
                        "date_readable": datetime.fromtimestamp(submission.created_utc).strftime('%Y-%m-%d %H:%M:%S'),
                        "score": submission.score,
                        "url": submission.url,
                        "subreddit": str(submission.subreddit),
                        "author": str(submission.author) if submission.author else "[deleted]",
                        "num_comments": submission.num_comments,
                        "comments": get_all_comments(submission),
                    }
                    
                    posts_data[submission.id] = post_entry
                    total_new_posts += 1
                    batch_count += 1
                    
                    # Save periodically
                    if batch_count % 10 == 0:
                        save_json(OUTPUT_FILE, posts_data)
                        progress["current_search_query_index"] = query_idx
                        progress["last_post_timestamp"] = submission.created_utc
                        save_json(PROGRESS_FILE, progress)
                        print(f"  💾 Checkpoint: {total_new_posts} total posts saved")
                    
                    time.sleep(SLEEP_BETWEEN_POSTS)
                    
                except TooManyRequests:
                    print(f"⏸️  Rate limit hit, sleeping {SLEEP_ON_RATE_LIMIT}s...")
                    save_json(OUTPUT_FILE, posts_data)
                    save_json(PROGRESS_FILE, progress)
                    time.sleep(SLEEP_ON_RATE_LIMIT)
                    continue
                    
                except Exception as e:
                    print(f"❌ Error on post {submission.id}: {e}")
                    continue
            
            print(f"✅ Completed query {query_idx + 1}: {batch_count} new posts")
            
        except TooManyRequests:
            print(f"⏸️  Rate limit on search, sleeping {SLEEP_ON_RATE_LIMIT}s...")
            time.sleep(SLEEP_ON_RATE_LIMIT)
            continue
            
        except Exception as e:
            print(f"❌ Error on search query {query_idx + 1}: {e}")
            continue
    
    # Final save
    save_json(OUTPUT_FILE, posts_data)
    progress["current_search_query_index"] = len(search_queries)
    save_json(PROGRESS_FILE, progress)
    
    print(f"\n{'='*60}")
    print(f"✅ Complete! Added {total_new_posts} new posts")
    print(f"📊 Total posts in database: {len(posts_data)}")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()

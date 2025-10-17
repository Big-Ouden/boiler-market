import praw
import json
import os
import time
from datetime import datetime
from prawcore.exceptions import TooManyRequests

# === Reddit API setup ===
reddit = praw.Reddit(
    client_id="pGW-foOCbBu4jQw7v7qWjg",
    client_secret="wpgQbZHB9NwrsjJKa9kGR5FMHl06Zw",
    password="v`z$cZ&5k%L5HxCWbc`#UN^`FNfS3",
    username="Status-Dragonfruit57",
    user_agent="realtime monitoring script",
)

# === Configuration ===
OUTPUT_FILE = "posts.json"
TICKERS_FILE = "tickers.txt"
SUBREDDITS = "investing+StockMarket+WallStreetbetsELITE+economy+wallstreetbets+options+Daytrading"
SLEEP_BETWEEN_CHECKS = 1  # seconds between checks for new submissions
SAVE_INTERVAL = 1  # save after every N new posts
UPDATE_INTERVAL = 300  # seconds between updating existing posts (5 minutes)
MAX_POST_AGE_FOR_UPDATE = 86400  # only update posts younger than 24 hours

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
    if not os.path.exists(TICKERS_FILE):
        print(f"⚠️  {TICKERS_FILE} not found. Creating sample file...")
        sample_tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "NDX"]
        with open(TICKERS_FILE, "w") as f:
            f.write("\n".join(sample_tickers))
        return sample_tickers
    with open(TICKERS_FILE, "r") as f:
        return [line.strip().upper() for line in f if line.strip()]

def contains_ticker(text, tickers):
    text_upper = text.upper()
    for ticker in tickers:
        if (f"${ticker}" in text_upper or
            f" {ticker} " in text_upper or
            text_upper.startswith(f"{ticker} ") or
            text_upper.endswith(f" {ticker}")):
            return True
    return False

def get_all_comments(submission):
    try:
        submission.comments.replace_more(limit=None)
        return [{
            "body": c.body,
            "date": c.created_utc,
            "score": c.score,
            "author": str(c.author) if c.author else "[deleted]",
        } for c in submission.comments]
    except Exception as e:
        print(f"⚠️  Error loading comments: {e}")
        return []

def update_existing_posts(posts_data):
    """Update comments and scores for existing posts"""
    current_time = time.time()
    updated_count = 0
    
    for post_id, post_data in list(posts_data.items()):
        # Skip posts older than MAX_POST_AGE_FOR_UPDATE
        post_age = current_time - post_data['date']
        if post_age > MAX_POST_AGE_FOR_UPDATE:
            continue
        
        try:
            submission = reddit.submission(id=post_id)
            old_comment_count = len(post_data.get('comments', []))
            new_comments = get_all_comments(submission)
            
            if len(new_comments) > old_comment_count:
                post_data['comments'] = new_comments
                post_data['num_comments'] = submission.num_comments
                post_data['score'] = submission.score
                post_data['last_updated'] = current_time
                post_data['last_updated_readable'] = datetime.fromtimestamp(current_time).strftime('%Y-%m-%d %H:%M:%S')
                updated_count += 1
                print(f"🔄 Updated {post_id}: {old_comment_count} → {len(new_comments)} comments")
            
            time.sleep(2)  # Be respectful to API
            
        except Exception as e:
            print(f"⚠️  Error updating post {post_id}: {e}")
            continue
    
    if updated_count > 0:
        save_json(OUTPUT_FILE, posts_data)
        print(f"💾 Saved updates for {updated_count} posts")
    
    return updated_count

# === Main real-time loop ===
def main():
    print("🚀 Starting real-time Reddit monitor with comment updates...")
    tickers = load_tickers()
    posts_data = load_json(OUTPUT_FILE, {})
    subreddit = reddit.subreddit(SUBREDDITS)
    
    new_post_count = 0
    last_update_time = time.time()

    while True:
        try:
            # Check if it's time to update existing posts
            current_time = time.time()
            if current_time - last_update_time >= UPDATE_INTERVAL:
                print("\n🔄 Checking existing posts for new comments...")
                update_existing_posts(posts_data)
                last_update_time = current_time
                print("✅ Update check complete. Resuming new post monitoring...\n")
            
            for submission in subreddit.stream.submissions(skip_existing=True):
                if submission.id in posts_data:
                    continue
                
                combined_text = f"{submission.title} {submission.selftext}"
                if not contains_ticker(combined_text, tickers):
                    continue
                
                print(f"🆕 [{submission.subreddit}] {submission.title[:80]}")
                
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
                    "last_updated": submission.created_utc,
                    "last_updated_readable": datetime.fromtimestamp(submission.created_utc).strftime('%Y-%m-%d %H:%M:%S'),
                }

                posts_data[submission.id] = post_entry
                new_post_count += 1

                # Save periodically
                if new_post_count % SAVE_INTERVAL == 0:
                    save_json(OUTPUT_FILE, posts_data)
                    print(f"💾 Saved {len(posts_data)} total posts")

                time.sleep(SLEEP_BETWEEN_CHECKS)
                
                # Check if it's time to update existing posts
                current_time = time.time()
                if current_time - last_update_time >= UPDATE_INTERVAL:
                    print("\n🔄 Checking existing posts for new comments...")
                    update_existing_posts(posts_data)
                    last_update_time = current_time
                    print("✅ Update check complete. Resuming new post monitoring...\n")

        except TooManyRequests:
            print("⏸️  Rate limited. Sleeping for 2 minutes...")
            time.sleep(120)
        except Exception as e:
            print(f"⚠️  Error in stream: {e}")
            time.sleep(10)

if __name__ == "__main__":
    main()

import praw
import json
import os, time

reddit = praw.Reddit(
    client_id="pGW-foOCbBu4jQw7v7qWjg",
    client_secret="wpgQbZHB9NwrsjJKa9kGR5FMHl06Zw",
    password="v`z$cZ&5k%L5HxCWbc`#UN^`FNfS3",
    username="Status-Dragonfruit57",
    user_agent="testing script",
)

OUTPUT_FILE = "posts.json"

class scraping_status: 
    def __init__(self, max_scrape_time):
        self.last_scrape_time = 0
        self.max_scrape_time = max_scrape_time

# https://praw.readthedocs.io/en/stable/code_overview/models/subreddit.html

# .new() for the newest posts
# .top() for the most popular posts
# .hot() for the most active posts

subreddits = "wallstreetbets+stocks+investing"

def load_data(): 
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE) as f:
            return json.load(f)
    return {}

def save_data(data):
    tmp = OUTPUT_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp,OUTPUT_FILE)

def main():
    data = load_data()
    subreddit = reddit.subreddit(subreddits)

    for sub in subreddit.new(limit="Month"):
        if sub.id in data:
            continue 
        data[sub.id] = {
            "title": sub.title ,
            "created_utc": sub.created_utc,
            "score": sub.score, 
            "url": sub.url,
        }
        save_data(data)

    

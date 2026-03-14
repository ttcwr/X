import os
import time
import json
import hashlib
import logging
import feedparser
import tweepy
from datetime import datetime, timezone

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

# ── RSS feeds (free, no auth required) ───────────────────────────────────────
RSS_FEEDS = [
    # Crypto
    {"url": "https://cointelegraph.com/rss", "label": "CoinTelegraph"},
    {"url": "https://coindesk.com/arc/outboundfeeds/rss/", "label": "CoinDesk"},
    {"url": "https://decrypt.co/feed", "label": "Decrypt"},
    # Business & Finance
    {"url": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=^GSPC&region=US&lang=en-US", "label": "Yahoo Finance"},
    {"url": "https://www.investing.com/rss/news_25.rss", "label": "Investing.com Markets"},
    {"url": "https://feeds.marketwatch.com/marketwatch/topstories/", "label": "MarketWatch"},
    {"url": "https://www.ft.com/?format=rss", "label": "FT"},
]

# ── Keyword filter ────────────────────────────────────────────────────────────
KEYWORDS = [
    # Crypto
    "bitcoin", "btc", "ethereum", "eth", "crypto", "blockchain", "defi",
    "nft", "altcoin", "stablecoin", "coinbase", "binance", "solana", "xrp",
    "web3", "token", "dao", "halving", "wallet", "exchange",
    # Finance & Business
    "stock", "market", "shares", "equity", "nasdaq", "s&p", "dow",
    "fed", "interest rate", "inflation", "gdp", "earnings", "ipo",
    "merger", "acquisition", "revenue", "profit", "bond", "yield",
    "hedge fund", "venture", "startup", "fintech", "bank", "trading",
    "recession", "bull", "bear", "rally", "selloff",
]

SEEN_FILE = "seen_ids.json"
MAX_SEEN = 1000  # cap stored IDs to keep file small


def load_seen() -> set:
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE) as f:
            return set(json.load(f))
    return set()


def save_seen(seen: set):
    items = list(seen)[-MAX_SEEN:]
    with open(SEEN_FILE, "w") as f:
        json.dump(items, f)


def item_id(entry) -> str:
    raw = entry.get("id") or entry.get("link") or entry.get("title", "")
    return hashlib.md5(raw.encode()).hexdigest()


def is_relevant(entry) -> bool:
    text = (
        entry.get("title", "") + " " + entry.get("summary", "")
    ).lower()
    return any(kw in text for kw in KEYWORDS)


def format_tweet(entry, label: str) -> str:
    title = entry.get("title", "").strip()
    link = entry.get("link", "").strip()

    # Truncate title so tweet fits within 280 chars (link counts ~23 chars)
    max_title = 280 - 25 - len(f" [{label}]")
    if len(title) > max_title:
        title = title[: max_title - 1] + "…"

    return f"{title} [{label}]\n{link}"


def get_twitter_client():
    return tweepy.Client(
        consumer_key=os.environ["X_API_KEY"],
        consumer_secret=os.environ["X_API_SECRET"],
        access_token=os.environ["X_ACCESS_TOKEN"],
        access_token_secret=os.environ["X_ACCESS_TOKEN_SECRET"],
    )


def fetch_candidates(seen: set) -> list[dict]:
    candidates = []
    for feed in RSS_FEEDS:
        try:
            parsed = feedparser.parse(feed["url"])
            for entry in parsed.entries:
                eid = item_id(entry)
                if eid in seen:
                    continue
                if not is_relevant(entry):
                    continue
                # Prefer fresh items (last 6 hours) but accept any unseen
                candidates.append(
                    {
                        "id": eid,
                        "label": feed["label"],
                        "entry": entry,
                        "published": entry.get(
                            "published_parsed", time.gmtime(0)
                        ),
                    }
                )
        except Exception as e:
            log.warning(f"Feed error [{feed['label']}]: {e}")

    # Sort newest first
    candidates.sort(key=lambda x: x["published"], reverse=True)
    return candidates


def run_once():
    seen = load_seen()
    candidates = fetch_candidates(seen)

    if not candidates:
        log.info("No new relevant items found.")
        return

    best = candidates[0]
    tweet_text = format_tweet(best["entry"], best["label"])

    try:
        client = get_twitter_client()
        client.create_tweet(text=tweet_text)
        log.info(f"✅ Posted: {tweet_text[:80]}…")
    except tweepy.TweepyException as e:
        log.error(f"Twitter error: {e}")
        return

    seen.add(best["id"])
    save_seen(seen)


def main():
    interval = int(os.environ.get("POST_INTERVAL_SECONDS", 1800))  # default 30 min
    log.info(f"Bot started. Posting every {interval // 60} min.")
    while True:
        run_once()
        time.sleep(interval)


if __name__ == "__main__":
    main()

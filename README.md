# 📰 X News Bot — Business, Finance & Crypto

An automated X (Twitter) bot that posts filtered headlines every 30 minutes
from free RSS feeds covering Business, Finance, and Crypto.

## 📡 RSS Sources

| Source | Topic |
|---|---|
| CoinTelegraph | Crypto |
| CoinDesk | Crypto |
| Decrypt | Crypto |
| Yahoo Finance | Finance |
| Investing.com Markets | Finance |
| MarketWatch | Business |
| Financial Times | Business |

## 🚀 Deploy to Railway (Step-by-Step)

### 1. Push to GitHub
```bash
git init
git add .
git commit -m "initial bot"
git remote add origin https://github.com/YOUR_USERNAME/x-news-bot.git
git push -u origin main
```

### 2. Create Railway project
1. Go to [railway.app](https://railway.app) and sign in
2. Click **New Project → Deploy from GitHub repo**
3. Select your `x-news-bot` repo
4. Railway auto-detects Python via Nixpacks

### 3. Set Environment Variables
In your Railway project → **Variables** tab, add:

| Variable | Value |
|---|---|
| `X_API_KEY` | From X Developer Portal |
| `X_API_SECRET` | From X Developer Portal |
| `X_ACCESS_TOKEN` | From X Developer Portal |
| `X_ACCESS_TOKEN_SECRET` | From X Developer Portal |
| `POST_INTERVAL_SECONDS` | `1800` (30 min) |

### 4. Set service type to Worker
In Railway → your service → **Settings → Service Type → Worker**
(This ensures it runs as a background process, not a web server)

### 5. Deploy
Click **Deploy** — Railway will build and start the bot automatically.

## 🔑 Getting X API Keys

1. Go to [developer.twitter.com](https://developer.twitter.com)
2. Create a new App inside a Project
3. Under **App Permissions**, set to **Read and Write**
4. Generate **API Key & Secret** + **Access Token & Secret**
5. Copy all 4 values into Railway's Variables

> ⚠️ The Free X API tier allows **1,500 tweets/month** (~2/hour).
> At 30-min intervals = ~1,440/month — safely within limits.

## ➕ Adding Your Own RSS Feed

Open `bot.py` and add to the `RSS_FEEDS` list:

```python
{"url": "https://your-news-terminal.com/rss", "label": "MyTerminal"},
```

## ⚙️ Customising Keywords

Edit the `KEYWORDS` list in `bot.py` to add or remove filter terms.

## 📁 File Structure

```
x-news-bot/
├── bot.py              # Main bot logic
├── requirements.txt    # Python dependencies
├── Procfile            # Railway process definition
├── railway.toml        # Railway config
├── .env.example        # Env var template
├── .gitignore
└── README.md
```

import requests
from bs4 import BeautifulSoup
import re
from config import NEWS_API_KEY


class SentimentAgent:
    POSITIVE_WORDS = {
        "surge", "jump", "soar", "gain", "rally", "bull", "upgrade",
        "beat", "record", "high", "growth", "profit", "boost", "rise",
        "positive", "strong", "outperform", "buy", "up", "momentum",
    }
    NEGATIVE_WORDS = {
        "crash", "drop", "fall", "plunge", "decline", "bear", "downgrade",
        "miss", "low", "loss", "cut", "sell", "down", "weak", "risk",
        "fear", "recession", "layoff", "negative", "underperform",
    }

    def analyze(self, ticker):
        headlines = self._fetch_headlines(ticker)
        if not headlines:
            return {"ticker": ticker, "sentiment": "NEUTRAL", "score": 0, "headline_count": 0, "top_headlines": []}

        scores = [self._score_headline(h) for h in headlines]
        avg_score = sum(scores) / len(scores) if scores else 0

        if avg_score > 0.2:
            sentiment = "BULLISH"
        elif avg_score < -0.2:
            sentiment = "BEARISH"
        else:
            sentiment = "NEUTRAL"

        return {
            "ticker": ticker,
            "sentiment": sentiment,
            "score": round(avg_score, 3),
            "headline_count": len(headlines),
            "top_headlines": headlines[:5],
        }

    def _fetch_headlines(self, ticker):
        headlines = []
        try:
            url = "https://finance.yahoo.com/quote/" + ticker + "/"
            headers = {"User-Agent": "Mozilla/5.0"}
            resp = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup.find_all("h3"):
                text = tag.get_text(strip=True)
                if len(text) > 20:
                    headlines.append(text)
        except Exception:
            pass

        if NEWS_API_KEY:
            try:
                url = "https://newsapi.org/v2/everything?q=" + ticker + "&sortBy=publishedAt&pageSize=10&apiKey=" + NEWS_API_KEY
                resp = requests.get(url, timeout=10)
                data = resp.json()
                for article in data.get("articles", []):
                    if article.get("title"):
                        headlines.append(article["title"])
            except Exception:
                pass
        return headlines

    def _score_headline(self, headline):
        words = set(re.findall(r"[a-z]+", headline.lower()))
        pos = len(words & self.POSITIVE_WORDS)
        neg = len(words & self.NEGATIVE_WORDS)
        total = pos + neg
        if total == 0:
            return 0.0
        return (pos - neg) / total

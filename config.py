import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")

DEFAULT_TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"]
ANALYSIS_PERIOD = "6mo"
RSI_PERIOD = 14
SHORT_MA = 20
LONG_MA = 50
RISK_FREE_RATE = 0.05
MAX_POSITION_SIZE = 0.20

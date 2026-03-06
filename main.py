import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from config import DEFAULT_TICKERS, OPENAI_API_KEY
from agents.market_data import MarketDataAgent
from agents.technical_analysis import TechnicalAnalysisAgent
from agents.sentiment import SentimentAgent
from agents.risk_management import RiskManagementAgent
from agents.portfolio import PortfolioAgent

console = Console()


def print_banner():
    console.print(Panel.fit(
        "[bold cyan]Multi-Agent AI Trading Intelligence System[/bold cyan]\n"
        "[dim]Powered by CrewAI + Technical Analysis + Sentiment Analysis[/dim]",
        border_style="cyan",
    ))


def display_market_data(summary):
    table = Table(title="Market Overview", show_header=True, header_style="bold magenta")
    table.add_column("Ticker", style="cyan", width=8)
    table.add_column("Price", justify="right")
    table.add_column("1D Change %", justify="right")
    table.add_column("52W High", justify="right")
    table.add_column("52W Low", justify="right")
    table.add_column("Volatility %", justify="right")

    for ticker, data in summary.items():
        change = data["change_1d"]
        change_style = "green" if change >= 0 else "red"
        table.add_row(
            ticker,
            "$" + str(data["current_price"]),
            "[" + change_style + "]" + format(change, "+.2f") + "%[/" + change_style + "]",
            "$" + str(data["high_52w"]),
            "$" + str(data["low_52w"]),
            str(data["volatility"]) + "%" if data["volatility"] else "N/A",
        )
    console.print(table)


def display_technical(results):
    table = Table(title="Technical Analysis", show_header=True, header_style="bold magenta")
    table.add_column("Ticker", style="cyan", width=8)
    table.add_column("Signal", justify="center")
    table.add_column("RSI", justify="right")
    table.add_column("MACD", justify="center")
    table.add_column("Trend", justify="center")
    table.add_column("Bollinger", justify="center")

    for r in results:
        if "error" in r:
            continue
        sig = r["signal"]
        if sig == "BUY":
            sig_style = "bold green"
        elif sig == "SELL":
            sig_style = "bold red"
        else:
            sig_style = "yellow"
        table.add_row(
            r["ticker"],
            "[" + sig_style + "]" + sig + "[/" + sig_style + "]",
            str(r["rsi"]["value"]) + " (" + r["rsi"]["condition"] + ")",
            r["macd"]["crossover"],
            r["moving_averages"]["trend"],
            r["bollinger"]["position"],
        )
    console.print(table)


def display_sentiment(results):
    table = Table(title="Sentiment Analysis", show_header=True, header_style="bold magenta")
    table.add_column("Ticker", style="cyan", width=8)
    table.add_column("Sentiment", justify="center")
    table.add_column("Score", justify="right")
    table.add_column("Headlines", justify="right")

    for r in results:
        sent = r["sentiment"]
        if sent == "BULLISH":
            style = "green"
        elif sent == "BEARISH":
            style = "red"
        else:
            style = "yellow"
        table.add_row(
            r["ticker"],
            "[" + style + "]" + sent + "[/" + style + "]",
            str(r["score"]),
            str(r["headline_count"]),
        )
    console.print(table)


def display_risk(results):
    table = Table(title="Risk Assessment", show_header=True, header_style="bold magenta")
    table.add_column("Ticker", style="cyan", width=8)
    table.add_column("Risk Level", justify="center")
    table.add_column("Sharpe", justify="right")
    table.add_column("Annual Vol %", justify="right")
    table.add_column("Max DD %", justify="right")
    table.add_column("Position Size %", justify="right")

    for r in results:
        if "error" in r:
            continue
        level = r["risk_level"]
        if level == "HIGH":
            style = "bold red"
        elif level == "LOW":
            style = "green"
        else:
            style = "yellow"
        table.add_row(
            r["ticker"],
            "[" + style + "]" + level + "[/" + style + "]",
            str(r["sharpe_ratio"]),
            str(r["annual_volatility"]),
            str(r["max_drawdown"]),
            str(r["suggested_position_size"]),
        )
    console.print(table)


def main():
    print_banner()

    tickers = sys.argv[1:] if len(sys.argv) > 1 else DEFAULT_TICKERS
    console.print("\n[bold]Analyzing: " + ", ".join(tickers) + "[/bold]\n")

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
        task1 = progress.add_task("Fetching market data...", total=None)
        market_agent = MarketDataAgent(tickers)
        data = market_agent.fetch_all()
        summary = market_agent.get_summary()
        progress.update(task1, completed=True)

        task2 = progress.add_task("Running technical analysis...", total=None)
        ta_agent = TechnicalAnalysisAgent()
        technical_results = [ta_agent.analyze(t, df) for t, df in data.items()]
        progress.update(task2, completed=True)

        task3 = progress.add_task("Analyzing market sentiment...", total=None)
        sent_agent = SentimentAgent()
        sentiment_results = [sent_agent.analyze(t) for t in tickers]
        progress.update(task3, completed=True)

        task4 = progress.add_task("Evaluating risk metrics...", total=None)
        risk_agent = RiskManagementAgent()
        risk_results = [risk_agent.analyze(t, df) for t, df in data.items()]
        progress.update(task4, completed=True)

    console.print()
    display_market_data(summary)
    console.print()
    display_technical(technical_results)
    console.print()
    display_sentiment(sentiment_results)
    console.print()
    display_risk(risk_results)

    if OPENAI_API_KEY:
        console.print("\n[bold cyan]Generating AI Portfolio Recommendation...[/bold cyan]\n")
        portfolio_agent = PortfolioAgent()
        recommendation = portfolio_agent.generate_recommendation(
            summary, technical_results, sentiment_results, risk_results
        )
        console.print(Panel(recommendation, title="AI Portfolio Recommendation", border_style="green"))
    else:
        console.print("\n[yellow]Set OPENAI_API_KEY in .env to enable AI portfolio recommendations.[/yellow]")


if __name__ == "__main__":
    main()

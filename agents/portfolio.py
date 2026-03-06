from crewai import Agent, Task, Crew
from langchain_openai import ChatOpenAI
from config import OPENAI_API_KEY


class PortfolioAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=OPENAI_API_KEY,
            temperature=0.3,
        )

    def generate_recommendation(self, market_summary, technical, sentiment, risk):
        analyst = Agent(
            role="Senior Portfolio Analyst",
            goal="Provide actionable trading recommendations based on multi-source analysis",
            backstory="You are a seasoned portfolio analyst with 20 years of experience. "
                      "You synthesize technical, sentiment, and risk data to make recommendations.",
            llm=self.llm,
            verbose=False,
        )

        report = self._build_report(market_summary, technical, sentiment, risk)

        task = Task(
            description="Analyze the following trading intelligence report and provide: "
                        "1. A summary of market conditions for each asset "
                        "2. Specific BUY / HOLD / SELL recommendations with reasoning "
                        "3. Suggested portfolio allocation percentages "
                        "4. Key risks to monitor. "
                        "Here is the data: " + report,
            expected_output="A structured portfolio recommendation report with clear actions.",
            agent=analyst,
        )

        crew = Crew(agents=[analyst], tasks=[task], verbose=False)
        result = crew.kickoff()
        return str(result)

    def _build_report(self, market, technical, sentiment, risk):
        lines = ["=== MARKET DATA ==="]
        for ticker, data in market.items():
            lines.append(ticker + ": Price=$" + str(data["current_price"]) +
                         ", 1d Change=" + str(data["change_1d"]) + "%" +
                         ", Volatility=" + str(data.get("volatility", "N/A")) + "%")

        lines.append("")
        lines.append("=== TECHNICAL ANALYSIS ===")
        for t in technical:
            if "error" in t:
                continue
            lines.append(t["ticker"] + ": Signal=" + t["signal"] +
                         ", RSI=" + str(t["rsi"]["value"]) + " (" + t["rsi"]["condition"] + ")" +
                         ", MACD=" + t["macd"]["crossover"] +
                         ", Trend=" + t["moving_averages"]["trend"])

        lines.append("")
        lines.append("=== SENTIMENT ANALYSIS ===")
        for s in sentiment:
            lines.append(s["ticker"] + ": " + s["sentiment"] + " (score=" + str(s["score"]) + ")")

        lines.append("")
        lines.append("=== RISK METRICS ===")
        for r in risk:
            if "error" in r:
                continue
            lines.append(r["ticker"] + ": Risk=" + r["risk_level"] +
                         ", Sharpe=" + str(r["sharpe_ratio"]) +
                         ", MaxDD=" + str(r["max_drawdown"]) + "%" +
                         ", Suggested Size=" + str(r["suggested_position_size"]) + "%")

        return "\n".join(lines)

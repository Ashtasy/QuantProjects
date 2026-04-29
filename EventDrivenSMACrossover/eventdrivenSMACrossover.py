import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib.pyplot as plt

spy = yf.Ticker("SPY")
spy_historical = spy.history(period="2y",interval="1d")

df = pd.DataFrame(spy_historical)
trimmed = df.drop(columns=["High","Open","Low","Volume","Dividends","Stock Splits","Capital Gains"])
trimmed["Slow_SMA"] = trimmed["Close"].rolling(window=20).mean()
trimmed["Fast_SMA"] = trimmed["Close"].rolling(window=5).mean()
trimmed["Signal"] = np.where(trimmed["Fast_SMA"]>trimmed["Slow_SMA"], 1 , 0)
trimmed["Position"] = trimmed["Signal"].shift(1)
final = trimmed.dropna()
# print(final.tail(10))


data = final
data['Market_Return'] = data['Close'].pct_change()
data['Strategy_Return'] = data['Market_Return'] * data['Position']
data.dropna(inplace=True)
data['Cumulative_Market'] = (1 + data['Market_Return']).cumprod()
data['Cumulative_Strategy'] = (1 + data['Strategy_Return']).cumprod()

market_profit = (data['Cumulative_Market'].iloc[-1] - 1) * 100
strategy_profit = (data['Cumulative_Strategy'].iloc[-1] - 1) * 100
print("\nPerformance:")
print(f"Buy & Hold SPY Return:   {market_profit:.2f}%")
print(f"SMA Crossover Return:    {strategy_profit:.2f}%")

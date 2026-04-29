import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Historical Data
ticker = "SPY"
print(f"Downloading data for {ticker}...")
data = yf.download(ticker, start="2015-01-01", end="2024-01-01")

# formatting
if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.droplevel(1)

fast_window = 20
slow_window = 50

data['Fast_SMA'] = data['Close'].rolling(window=fast_window).mean()
data['Slow_SMA'] = data['Close'].rolling(window=slow_window).mean()

# Signal
data['Signal'] = 0.0

# If Fast is above Slow, (1)
data['Signal'] = np.where(data['Fast_SMA'] > data['Slow_SMA'], 1.0, 0.0)

# shift by one day, look-ahead bias
data['Position'] = data['Signal'].shift(1)

# returns
data['Market_Return'] = data['Close'].pct_change()

data['Strategy_Return'] = data['Position'] * data['Market_Return']

# Performance Testing
data['Cumulative_Market'] = (1 + data['Market_Return']).cumprod()
data['Cumulative_Strategy'] = (1 + data['Strategy_Return']).cumprod()

data.dropna(inplace=True)

market_total = (data['Cumulative_Market'].iloc[-1] - 1) * 100
strategy_total = (data['Cumulative_Strategy'].iloc[-1] - 1) * 100

print(f"--- BACKTEST RESULTS (2015 - 2024) ---")
print(f"Buy & Hold Return: {market_total:.2f}%")
print(f"SMA Crossover Return: {strategy_total:.2f}%")

# Visualisation
plt.figure(figsize=(12, 6))
plt.plot(data.index, data['Cumulative_Market'], label='Buy & Hold (SPY)', color='blue', alpha=0.6)
plt.plot(data.index, data['Cumulative_Strategy'], label=f'SMA {fast_window}/{slow_window} Strategy', color='orange', linewidth=2)
plt.title(f"{ticker} - Simple Moving Average Crossover Backtest")
plt.xlabel('Date')
plt.ylabel('Cumulative Return (Multiplier)')
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()

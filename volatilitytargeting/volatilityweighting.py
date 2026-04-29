import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ticker = "SPY"
target_volatility = 0.15  # smooth 15% annualized risk profile
lookback_window = 20
max_leverage = 1.0        # Max 100% invested

raw_data = yf.download(ticker, start="2005-01-01", end="2024-01-01")

if isinstance(raw_data.columns, pd.MultiIndex):
    raw_data.columns = raw_data.columns.droplevel(1)

df = pd.DataFrame()
df['Close'] = raw_data['Close'].dropna()

df['Market_Return'] = df['Close'].pct_change()

# Rolling Annualized Volatility
# 252 trading days in a year
df['Current_Volatility'] = df['Market_Return'].rolling(window=lookback_window).std() * np.sqrt(252)

# Volatility Targeting Logic
# Weight = Target Vol / Current Vol
df['Target_Weight'] = target_volatility / df['Current_Volatility']

# Cap the weight at maximum leverage
df['Target_Weight'] = df['Target_Weight'].clip(upper=max_leverage)

df['Actual_Weight'] = df['Target_Weight'].shift(1)

# Portfolio Returns
df['Strategy_Return'] = df['Actual_Weight'] * df['Market_Return']

# Clean up and Calculate Cumulative Growth
df = df.dropna()
df['Cum_Market'] = (1 + df['Market_Return']).cumprod()
df['Cum_Strategy'] = (1 + df['Strategy_Return']).cumprod()

# Max Drawdowns
rolling_max_market = df['Cum_Market'].cummax()
drawdown_market = (df['Cum_Market'] - rolling_max_market) / rolling_max_market

rolling_max_strat = df['Cum_Strategy'].cummax()
drawdown_strat = (df['Cum_Strategy'] - rolling_max_strat) / rolling_max_strat

print("\n--- VOLATILITY TARGETING BACKTEST (2005-2024) ---")
print(f"Buy & Hold Return:      {(df['Cum_Market'].iloc[-1] - 1) * 100:.2f}%")
print(f"Vol Target Return:      {(df['Cum_Strategy'].iloc[-1] - 1) * 100:.2f}%")
print(f"Buy & Hold Max Drawdown: {drawdown_market.min() * 100:.2f}%")
print(f"Vol Target Max Drawdown: {drawdown_strat.min() * 100:.2f}%")

# Visualisation
plt.figure(figsize=(14, 10))

plt.subplot(3, 1, 1)
plt.plot(df.index, df['Cum_Market'], label='Buy & Hold (100% SPY)', color='gray', alpha=0.6)
plt.plot(df.index, df['Cum_Strategy'], label=f'Vol Targeted (Target: {target_volatility*100}%)', color='blue')
plt.title('Equity Curve: Buy & Hold vs Volatility Targeting')
plt.legend()
plt.grid(True, alpha=0.3)

plt.subplot(3, 1, 2)
plt.plot(df.index, df['Actual_Weight'], color='orange')
plt.title('Dynamic Capital Allocation (1.0 = 100% Invested, 0.0 = 100% Cash)')
plt.ylabel('Allocation Weight')
plt.fill_between(df.index, df['Actual_Weight'], 0, color='orange', alpha=0.3)
plt.grid(True, alpha=0.3)

plt.subplot(3, 1, 3)
plt.plot(df.index, df['Current_Volatility'], color='red')
plt.axhline(target_volatility, color='black', linestyle='--', label='Target Volatility')
plt.title('Rolling 20-Day Market Volatility')
plt.ylabel('Annualized Volatility')
plt.legend()
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

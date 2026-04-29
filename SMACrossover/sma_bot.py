import yfinance as yf
import pandas as pd
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce
import os
API_KEY = os.environ.get("API_KEY")
SECRET_KEY = os.environ.get("SECRET_KEY")

if not API_KEY or not SECRET_KEY:
    raise ValueError("API keys not found. Check environment variables.")

TICKER = "SPY"
FAST_WINDOW = 20
SLOW_WINDOW = 50

trading_client = TradingClient(API_KEY, SECRET_KEY, paper=True)

# data ingestion
print("Fetching market data...")

# 60 days of data to calculate a 50-day moving average
data = yf.download(TICKER, period="60d", progress=False)

if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.droplevel(1)

# calc  SMAs
data['Fast_SMA'] = data['Close'].rolling(window=FAST_WINDOW).mean()
data['Slow_SMA'] = data['Close'].rolling(window=SLOW_WINDOW).mean()

# Get the most recent values
current_price = data['Close'].iloc[-1]
current_fast = data['Fast_SMA'].iloc[-1]
current_slow = data['Slow_SMA'].iloc[-1]


# target signal
target_is_bullish = current_fast > current_slow

# Checking State
print("Checking current portfolio state...")
we_own_asset = False
current_qty = 0

try:
    # Attempt to get open position. If it fails, don't own it.
    position = trading_client.get_open_position(TICKER)
    we_own_asset = True
    current_qty = float(position.qty)
    print(f"Current Position: {current_qty} shares of {TICKER}.")
except Exception as e:
    print(f"Current Position: 0 shares of {TICKER}.")

# execution

if target_is_bullish and not we_own_asset:
    print("SIGNAL: Golden Cross Observed. Executing BUY order.")
    # Calculate how many shares can buy with current affordability
    account = trading_client.get_account()
    usable_cash = float(account.cash) * 0.90
    qty_to_buy = int(usable_cash // current_price)
    
    if qty_to_buy > 0:
        order = MarketOrderRequest(
            symbol=TICKER,
            qty=qty_to_buy,
            side=OrderSide.BUY,
            time_in_force=TimeInForce.DAY
        )
        trading_client.submit_order(order_data=order)
        print(f"SUCCESS: Submitted BUY order for {qty_to_buy} shares.")
    else:
        print("Insufficient funds to buy.")

elif not target_is_bullish and we_own_asset:
    print("SIGNAL: Death Cross. Executing SELL order.")
    order = MarketOrderRequest(
        symbol=TICKER,
        qty=current_qty,
        side=OrderSide.SELL,
        time_in_force=TimeInForce.DAY
    )
    trading_client.submit_order(order_data=order)
    print(f"SUCCESS: Submitted SELL order for {current_qty} shares.")

else:
    print("SIGNAL: HOLD. No action required today.")

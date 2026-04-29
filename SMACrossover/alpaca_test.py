from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce

API_KEY = "API_KEY"
SECRET_KEY = "SECRET_KEY"

trading_client = TradingClient(API_KEY, SECRET_KEY, paper=True)

# Check
account = trading_client.get_account()
print(f"Connection Successful!")
print(f"Available Buying Power: ${account.buying_power}")
print(f"Current Cash: ${account.cash}")

# Test Order
print("\nSubmitting Market Order for 1 share of SPY...")

# Order Request
market_order_data = MarketOrderRequest(
    symbol="SPY",
    qty=1,
    side=OrderSide.BUY,
    time_in_force=TimeInForce.DAY
)


try:
    market_order = trading_client.submit_order(order_data=market_order_data)
    print(f"Success! Order ID: {market_order.id}")
    print(f"Order Status: {market_order.status}")
except Exception as e:
    print(f"Order failed. Error: {e}")

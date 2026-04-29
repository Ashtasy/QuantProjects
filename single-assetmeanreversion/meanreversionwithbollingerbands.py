import pandas as pd
import numpy as np
import yfinance as yf


tsla = yf.Ticker("TSLA")
# print(ticker)

data = pd.DataFrame(tsla.history(period='2y',interval='1d'))
trimmed = data.drop(columns=['Open','High','Low','Volume','Dividends','Stock Splits'])

trimmed['SMA'] = trimmed['Close'].rolling(window=20).mean()

trimmed['Rolling_Std'] = trimmed['Close'].rolling(window=20).std()

# Upper Band: SMA + (2*std)
# Lowed Band: SMA - (2*std)
trimmed['Upper_Band'] = trimmed['SMA'] + (2*trimmed['Rolling_Std'])
trimmed['Lower_Band'] = trimmed['SMA'] - (2*trimmed['Rolling_Std'])

conditions = [
        (trimmed['Close'] < trimmed['Lower_Band']),
        (trimmed['Close'] > trimmed['Upper_Band'])
         ]

trimmed['Signal'] = np.select(conditions, [1,-1], default=0)
trimmed['Position'] = trimmed['Signal'].shift(1)

final = trimmed.dropna()
print(final.tail())
print(len(final))


# Performance Testing

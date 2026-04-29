import pandas as pd
import numpy as np
import yfinance as yf
from pykalman import KalmanFilter

visa = yf.Ticker('V')
mastercard = yf.Ticker('MA')
# print(ticker)

vdata = pd.DataFrame(visa.history(period='2y',interval='1d'))
mdata = pd.DataFrame(mastercard.history(period='2y',interval='1d'))

v = vdata.drop(columns=['Open','High','Low','Volume','Dividends','Stock Splits'])
m = mdata.drop(columns=['Open','High','Low','Volume','Dividends','Stock Splits'])
beta = (v['Close']/m['Close']).mean() # Hedge Ratio
# print(v.head())
# print(m.head())
comb = pd.merge(v,m,how='outer', on='Date')
comb = comb.rename(columns = {'Close_x': 'Visa_Close','Close_y':'Mastercard_Close'})

comb['Spread'] = comb['Visa_Close'] - (beta*comb['Mastercard_Close'])

comb['SMA'] = comb['Spread'].rolling(window=20).mean()

comb['Rolling_Std'] = comb['Spread'].rolling(window=20).std()

# Upper Band: SMA + (2*std)
# Lowed Band: SMA - (2*std)
comb['Upper_Band'] = comb['SMA'] + (2*comb['Rolling_Std'])
comb['Lower_Band'] = comb['SMA'] - (2*comb['Rolling_Std'])

conditions = [
        (comb['Spread'] < comb['Lower_Band']),
        (comb['Spread'] > comb['Upper_Band'])
        ]

comb['Signal'] = np.select(conditions, [1,-1], default=0)
comb['Position'] = comb['Signal'].shift(1)


# Kalman Filters Implementation
y = comb['Visa_Close']
x = comb['Mastercard_Close']

obs_mat = np.vstack([x, np.ones(x.shape)]).T[:, np.newaxis]

kf = KalmanFilter(
        n_dim_obs = 1,
        n_dim_state = 2,
        initial_state_mean = np.zeros(2),
        initial_state_covariance = np.ones((2,2)),
        transition_matrices = np.eye(2),
        observation_matrices = obs_mat,
        observation_covariance = 1.0,
        transition_covariance = np.eye(2)*1e-3
        )

state_means, _ = kf.filter(y.values)
comb['Dynamic_Beta'] = state_means[:,0]

comb['Spread_kf'] = y - (comb['Dynamic_Beta']*x)

comb['Position_kf'] = comb['Spread_kf'].shift(1)

#  if Signal == 1, we buy the spread
final = comb.dropna()


# Performance Testing

final['V_Ret'] = final['Visa_Close'].pct_change()
final['MA_Ret'] = final['Mastercard_Close'].pct_change()

final['Strategy_Return'] = final['Position'] * (final['V_Ret'] - final['MA_Ret'])
final['Strategy_Return_kf'] = final['Position_kf']*(final['V_Ret'] - final['MA_Ret'])

final.dropna(inplace=True)
final['Cum_Strategy'] = (1 + final['Strategy_Return']).cumprod()
final['Cum_Strategy_kf'] = (1 + final['Strategy_Return_kf']).cumprod()

final_return = (final['Cum_Strategy'].iloc[-1] - 1) * 100
final_return_kf = (final['Cum_Strategy_kf'].iloc[-1]-1)*100
print(f"\nTotal Pairs Trading Return: {final_return:.2f}%")
print(f"\nTotal Pairs Trading Return with Kalman Filters: {final_return_kf:.2f}%")

print("\nTop 5 Most Profitable Trades:")
print(final.sort_values(by='Strategy_Return', ascending=False)[['Strategy_Return', 'Position']].head())
print(final.sort_values(by='Strategy_Return_kf', ascending=False)[['Strategy_Return_kf', 'Position_kf']].head())

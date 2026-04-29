import pandas as pd
import numpy as np

file_name = 'Data_260226.xlsx'

# Reading each sheet
macro_df = pd.read_excel(file_name, sheet_name='Macro')
prices_df = pd.read_excel(file_name, sheet_name='Prices')
yield_df = pd.read_excel(file_name, sheet_name='Yield')

# Standard Dates
for df in [macro_df, prices_df, yield_df]:
    df['Date'] = pd.to_datetime(df['Date'])
    df.set_index('Date', inplace=True)

# Clean Data and Fill Forward Value (Prevents Look-Ahead Bias)
macro_df['GDP YOY'] = macro_df['GDP YOY'].ffill()
macro_df.dropna(inplace=True)

# Assuming we use a 6 Month Timefrae, we find the rate of change
lookback = 6
macro_df['GDP_Trend'] = macro_df['GDP YOY'] - macro_df['GDP YOY'].shift(lookback)
macro_df['CPI_Trend'] = macro_df['CPI YOY'] - macro_df['CPI YOY'].shift(lookback)
macro_df.dropna(inplace=True)

# Regimes
def categorize_regime(row):
    g_up = row['GDP_Trend'] > 0
    i_up = row['CPI_Trend'] > 0
    
    if g_up and not i_up:
        return '1_Goldilocks'    
    elif g_up and i_up:
        return '2_Reflation'     
    elif not g_up and i_up:
        return '3_Stagflation'   
    else:
        return '4_Deflation'     

macro_df['Regime'] = macro_df.apply(categorize_regime, axis=1)

# Some daily price alignment and resample to last busines day of the mth
prices_monthly = prices_df.resample('M').last()
yield_monthly = yield_df.resample('M').last()

# Gets the monthly return
prices_monthly['SP500_Return'] = prices_monthly['S&P 500'].pct_change()
prices_monthly['Gold_Return'] = prices_monthly['Gold'].pct_change()

# Assuming durationo of 7.5 year, finding bond returns
duration = 7.5
yield_monthly['Yield_Change'] = yield_monthly['US 10YR Bonds'].diff()
yield_monthly['Treasury_Return'] = (-duration * (yield_monthly['Yield_Change'] / 100)) + (yield_monthly['US 10YR Bonds'].shift(1) / 100 / 12)

# Merge All to Master Dataframe and shift them a month ahead
macro_df['Trade_Regime'] = macro_df['Regime'].shift(1)

# A coloumn to show what the prev month was
macro_df['Next_Regime'] = macro_df['Regime'].shift(-1)

# State Transition Matrix to show the probabilities of next regimes with respect to the current regime
transition_matrix = pd.crosstab(macro_df['Regime'], macro_df['Next_Regime'], normalize='index')
# print(transition_matrix)
transition_matrix.to_csv('Transition_Matrix.csv')


master_df = prices_monthly.join(yield_monthly).join(macro_df[['Trade_Regime']])
master_df.dropna(subset=['Trade_Regime', 'SP500_Return', 'Gold_Return', 'Treasury_Return'], inplace=True)
master_df.to_csv('Master_Data_Regimes.csv')

# # Checking
# print("--- Master DataFrame Ready ---")
# print(master_df[['Trade_Regime', 'SP500_Return', 'Gold_Return', 'Treasury_Return']].head(10))

# -----------

# BASIC Optimisation

# # OPTIMISATION
# regimes = sorted(master_df['Trade_Regime'].unique())


# final_results = []

# for regime in regimes:
#     regime_data = master_df[master_df['Trade_Regime'] == regime]
    
#     best_sharpe = -np.inf
#     best_weight_gold = 0
    

#     for w_gold in np.arange(0.0, 1.01, 0.01):
#         w_treasury = 1.0 - w_gold
#         port_returns = 0.5 * regime_data['SP500_Return'] + 0.5 * (w_gold * regime_data['Gold_Return'] + w_treasury * regime_data['Treasury_Return'])
#         if port_returns.std() == 0:
#             continue
#         sharpe_ratio = (port_returns.mean() / port_returns.std()) * np.sqrt(12)
#         if sharpe_ratio > best_sharpe:
#             best_sharpe = sharpe_ratio
#             best_weight_gold = w_gold
#     w_t = 1.0 - best_weight_gold
#     print(f"\nRegime: {regime} (Sample Size = {len(regime_data)} months)")
#     print(f"Optimal Hedge: {best_weight_gold*100:.0f}% Gold / {w_t*100:.0f}% Treasuries")
#     print(f"Maximized Sharpe Ratio: {best_sharpe:.2f}")
#     final_results.append({
#         'Regime': regime, 
#         'Gold_Weight': best_weight_gold, 
#         'Treasury_Weight': w_t, 
#         'Sharpe_Ratio': best_sharpe
#     })
# results_df = pd.DataFrame(final_results)
# results_df.to_csv('Optimised_Hedge_Weights.csv', index=False)
# print("\nFinal Results saved to 'Optimised_Hedge_Weights.csv'")

# --------------------------


# Improved Optimisation - Uses Time-Decay
import warnings
warnings.filterwarnings('ignore')

final_results = []
regimes = sorted(master_df['Trade_Regime'].unique())

# Discount Factor
# The most recent row gets the highest weight, older rows get exponentially less
# with normalisation
half_life = 120 
decay_rate = np.log(2) / half_life

final_results = []

for regime in regimes:
    regime_data = master_df[master_df['Trade_Regime'] == regime].copy()  
    # We start our main loop. Pandas filters the master dataset so 
    # regime_data contains only the rows (months) that belong to the current regime being tested.
    n_months = len(regime_data)
    time_steps = np.arange(n_months - 1, -1, -1)
    weights = np.exp(-decay_rate * time_steps)
    weights = weights / weights.sum()
    # time_steps creates a countdown array (e.g., [80, 79, 78 ... 2, 1, 0]). The 0 represents the most recent month.

    # np.exp() applies the decay formula to create a curved array of weights.

    # We divide the entire array by its own sum. This normalizes the data, ensuring all the weights add up to exactly 1.0
    
    best_score = -np.inf
    best_weight_gold = 0
    best_metrics = {}

    # We initialize our trackers. best_score starts at negative infinity so 
    # that the very first calculation is guaranteed to overwrite it.
    
    for w_gold in np.arange(0.0, 1.01, 0.01):
        w_treasury = 1.0 - w_gold
        # This is a brute-force grid search. np.arange generates numbers from 0.0 to 1.0 in steps of 0.01. 
        # Because the hedge allocation must equal 100%, the Treasury weight is simply 1 - Gold weight.
        # portfolio returns
        port_returns = 0.5 * regime_data['SP500_Return'] + 0.5 * (w_gold * regime_data['Gold_Return'] + w_treasury * regime_data['Treasury_Return'])
        
        if port_returns.std() == 0: continue
        # This is the most computationally important line. Instead of a slow for loop, NumPy uses vectorization. 
        # It takes the entire array of S&P 500 returns, Gold returns, and Treasury returns, multiplies them 
        # by their respective weights, and calculates the total portfolio return for all months simultaneously
            
        # Time-Decayed Mean and Std Dev for Sharpe Ratio
        weighted_mean = np.sum(weights * port_returns)
        weighted_variance = np.sum(weights * (port_returns - weighted_mean)**2)
        weighted_std = np.sqrt(weighted_variance)
        weighted_sharpe = (weighted_mean / weighted_std) * np.sqrt(12)
        # A standard mean is just the sum divided by N. A weighted mean multiplies every individual monthly return 
        # by its corresponding exponential weight before summing them up. We do the same to find the variance and 
        # standard deviation. Finally, we multiply by sqrt(12) to convert the monthly Sharpe ratio into an annualised figure (which is the industry standard).
        
        # Maximum Drawdown
        cumulative_returns = (1 + port_returns).cumprod() # cumprod() calculates the compound growth. It shows how $1 grows over time in this simulated portfolio
        peak = cumulative_returns.cummax() # tracks the "high-water mark"—the highest value the portfolio has ever reached up to that specific month.
        drawdown = (cumulative_returns - peak) / peak # calculates the percentage drop from that high-water mark
        max_drawdown = drawdown.min() # grabs the deepest negative plunge the portfolio ever experienced in this regime
        
        # Cumulative Return
        total_return = cumulative_returns.iloc[-1] - 1
        
        # custom score grades High Sharpe and Low Drawdown
        custom_score = weighted_sharpe + (max_drawdown * 2)  # multilpied by 2 to show its importance and added to sharpe ratio
        # the algorithm mathematically penalises any weight combination that causes a severe crash. 
        # It forces the loop to find a balance between making money and protecting capital
        
        if custom_score > best_score:
            best_score = custom_score
            best_weight_gold = w_gold
            best_metrics = {
                'Sharpe': weighted_sharpe,
                'Max_DD': max_drawdown,
                'Cum_Return': total_return
            }
            
    w_t = 1.0 - best_weight_gold
    
    print(f"\nRegime: {regime} (N = {n_months} months)")
    print(f"Optimal Hedge: {best_weight_gold*100:.0f}% Gold / {w_t*100:.0f}% Treasuries")
    print(f"Weighted Sharpe Ratio: {best_metrics['Sharpe']:.2f}")
    print(f"Maximum Drawdown: {best_metrics['Max_DD']*100:.2f}%")
    print(f"Cumulative Regime Return: {best_metrics['Cum_Return']*100:.2f}%")
    final_results.append({
    'Regime': regime, 
    'Gold_Weight': best_weight_gold*100, 
    'Treasury_Weight': w_t*100, 
    'Sharpe_Ratio': best_metrics['Sharpe'],
    'Maximum Drawdown (%)': best_metrics['Max_DD']*100,
    'Cumulative Regime Return (%)': best_metrics['Cum_Return']*100
})




results_df = pd.DataFrame(final_results)
results_df.to_csv('Optimised_Hedge_Weights.csv', index=False)
print("Results saved to CSV")

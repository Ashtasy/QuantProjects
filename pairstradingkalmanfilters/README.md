Extension from pairstrading.py

Now its just we use Kalman filters to update the Beta dynamically

The Problem with Static Beta

In the previous script, calculated one single beta for the entire history. This assumes the relationship between Visa and Mastercard never changes. In reality, one company might launch a new product or face a regulation that permanently shifts its relationship to the other. A static model will keep trading based on "old" rules.

The Kalman Solution

The Kalman Filter treats the relationship (Beta) as a "Hidden State."  Every day, it looks at the new prices and asks: "How much of this price change was just random noise, and how much was a permanent shift in the relationship?" It then updates the Beta dynamically.

Performance:

Total Pairs Trading Return: 6.34%

Total Pairs Trading Return with Kalman Filters: -0.25%

Top 5 Most Profitable Trades:
                           Strategy_Return  Position
Date
2024-11-01 00:00:00-04:00         0.013923      -1.0
2025-01-27 00:00:00-05:00         0.013380      -1.0
2025-12-04 00:00:00-05:00         0.013009       1.0
2025-04-01 00:00:00-04:00         0.012439      -1.0
2024-06-10 00:00:00-04:00         0.011826      -1.0
                           Strategy_Return_kf  Position_kf
Date
2024-10-31 00:00:00-04:00            0.016019     0.607219
2024-11-06 00:00:00-05:00            0.010342     0.597366
2024-10-16 00:00:00-04:00            0.009348     0.584890
2024-07-10 00:00:00-04:00            0.009239     0.589295
2025-12-11 00:00:00-05:00            0.009178     0.588016

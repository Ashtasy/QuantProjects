The Strategy: The Rubber Band Effect

Trend-following (like your SMA crossover) bets that a stock will keep going in the same direction. Mean Reversion bets the exact opposite: it assumes the stock's price is attached to a rubber band. If it stretches too far up or down from its average, it will eventually snap back.

The math:

    The Mean: A 20-day Simple Moving Average (SMA).

    The Bands (The Rubber Band): We calculate the 20-day standard deviation (σ) of the price.

        Upper Band: SMA+(2×σ)

        Lower Band: SMA−(2×σ)

The Logic:

    If the price drops below the Lower Band, the stock is mathematically "oversold." We Buy (Signal = 1).

    If the price shoots above the Upper Band, the stock is "overbought." We Sell/Short (Signal = -1).

    If it's inside the bands, we do nothing (Signal = 0).

Performance:

Top 5 out 482 Rows from the Final Dataframe:

                                Close         SMA  Rolling_Std  Upper_Band  Lower_Band  Signal  Position
Date
2026-04-22 00:00:00-04:00  387.510010  369.529002    18.569114  406.667231  332.390773       0       0.0
2026-04-23 00:00:00-04:00  373.720001  368.917502    18.197548  405.312598  332.522405       0       0.0
2026-04-24 00:00:00-04:00  376.299988  369.127002    18.260247  405.647496  332.606508       0       0.0
2026-04-27 00:00:00-04:00  378.670013  369.969003    18.294289  406.557581  333.380425       0       0.0
2026-04-28 00:00:00-04:00  376.019989  371.006003    18.003332  407.012667  334.999339       0       0.0
482

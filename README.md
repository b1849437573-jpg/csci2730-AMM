AMM Liquidity Provider vs. HODL Simulation

Project Overview
This project studies the performance of providing liquidity in a Uniswap V3 ETH/USDC pool and compares it with a simple HODL strategy.
The simulation looks at how different price ranges, fee tiers, and market volatility affect LP returns. It also considers trading fee income and impermanent loss when evaluating the overall performance of an LP position.
Project Structure
The project contains three main Python scripts:
File
Description
amm_model.py

Main AMM simulation model. Calculates LP positions, fee income, portfolio value, and impermanent loss.
experiment.py

Runs the experiments with different parameter combinations and multiple replications.
anova.py

Performs a three-factor ANOVA to examine the effects of the experimental factors on relative performance.

The following CSV files are also required:
eth_usdc_v3_005_daily_volume.csv
eth_usdc_v3_030_daily_volume.csv
eth_usdc_v3_100_daily_volume.csv

These files contain daily trading volume data for the three fee tiers. The CSV files should be placed in the same directory as the Python scripts and must contain a volumeUSD column.

Experimental Design
Three factors are considered in the experiment:

1. Price Range
Narrow: ±10%
Medium: ±20%
Wide: ±30%

2. Fee Tier
0.05%
0.30%
1.00%

3. Volatility
Low: 0.30
Medium: 0.60
High: 0.90

This gives a total of 27 experimental combinations. Each combination is tested with 500 replications, resulting in 13,500 simulation runs.

The simulation uses a 365-day period. The random seed starts at 42 to make the experiments reproducible.

Performance Measures
The model records several performance measures:

LP Return
HODL Return
Relative Performance
Impermanent Loss
Cumulative Trading Fees
Active Days
The experiment script also calculates the mean, standard deviation, and 95% confidence interval for each measure.

How to Run
1. Install the required packages
pip install matplotlib scipy pandas statsmodels

2. Run the main simulation
python amm_model.py

This runs a single simulation and displays the performance results and plots.

3. Run the experiments
python experiment.py

This runs all 27 experimental combinations with 500 replications each.
The raw experimental results are saved as:
amm_experiment.csv

4. Run ANOVA
After the experiment is completed, run:
python anova.py
This performs a three-factor ANOVA using relative performance as the response variable. It reports the F-statistics, p-values, and partial eta squared values.

Notes
Make sure all three daily volume CSV files are in the same directory as the Python scripts.
Run experiment.py before anova.py, since the ANOVA script reads amm_experiment.csv.
The simulation uses a simplified fee calculation based on the LP's share of active pool liquidity.
The model does not include gas fees or active liquidity rebalancing.
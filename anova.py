import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
input_file = PROJECT_DIR /"amm_experiment.csv"

df = pd.read_csv(input_file)
print("amm analysis")
formula = """
relative_performance ~
C(price_range, Sum) *
C(fee_level, Sum) *
C(volatility_level, Sum)
"""
model= smf.ols(formula=formula, data=df).fit()
anova_table=sm.stats.anova_lm(model,typ=3)
effect_row = [
    "C(price_range, Sum)",
    "C(fee_level, Sum)",
    "C(volatility_level, Sum)",
    "C(price_range, Sum):C(fee_level, Sum)",
    "C(price_range, Sum):C(volatility_level, Sum)",
    "C(fee_level, Sum):C(volatility_level, Sum)",
    "C(price_range, Sum):C(fee_level, Sum):C(volatility_level, Sum)"
]
result=anova_table.loc[effect_row,["sum_sq","df","F","PR(>F)"]].copy()
residual=anova_table.loc["Residual", "sum_sq"]
result["mean_sq"] = (result["sum_sq"] / result["df"])
result["partial_eta_squared"] = (result["sum_sq"] /(result["sum_sq"] + residual))
result=result[["df","sum_sq","mean_sq","F","PR(>F)","partial_eta_squared"]]
result.rename(columns={"df": "df","sum_sq": "Sum of Squares","mean_sq": "Mean Squares","F": "F-statistic","PR(>F)": "p-value","partial_eta_squared": "Partial Eta Squared"}, inplace=True)
print("\nThree factorial ANOVA")
print(
    result.to_string(
        formatters={
            "df": lambda x: f"{x:.0f}",
            "Sum of Squares": lambda x: f"{x:.6e}",
            "Mean Squares": lambda x: f"{x:.6e}",
            "F-statistic": lambda x: f"{x:.6f}",
            "p-value": lambda x: f"{x:.10e}",
            "Partial Eta Squared": lambda x: f"{x:.6f}"}))
a=0.05
print("significance test")
effect_name={
    effect_row[0]: "Price Range",
    effect_row[1]: "Fee Level",
    effect_row[2]: "Volatility",
    effect_row[3]: "Price Range x Fee Level",
    effect_row[4]: "Price Range x Volatility",
    effect_row[5]: "Fee Level x Volatility",
    effect_row[6]: "Price Range x Fee Level x Volatility"}
for t in effect_row:

    f_value = result.loc[t, "F-statistic"]
    p_value = result.loc[t, "p-value"]
    eta = result.loc[t, "Partial Eta Squared"]
    if p_value < a:
        c = "Significant"
    else:
        c = "Not Significant"
    print("\nEffect:", effect_name[t])
    print(f"F-statistic: {f_value:.6f}")
    if p_value == 0:
        print("p-value: < 1e-300 (numerical underflow)")
    else:
        print(f"p-value: {p_value:.6e}")
    print(f"Partial Eta Squared: {eta:.6f}")
    print("Conclusion:", c)
print("\nANALYSIS COMPLETED")



import amm_model as amm
import math
import statistics
import itertools
from scipy.stats import t
import csv
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent

volume_files = {
    "0.05%": "eth_usdc_v3_005_daily_volume.csv",
    "0.30%": "eth_usdc_v3_030_daily_volume.csv",
    "1.00%": "eth_usdc_v3_100_daily_volume.csv"
}

def load_daily_volume(filename):
    with open(DATA_DIR / filename, newline="", encoding="utf-8") as f:
        return [float(row["volumeUSD"]) for row in csv.DictReader(f)]
daily_vol_by_tier = {
    tier: load_daily_volume(filename)
    for tier, filename in volume_files.items()
}
R=500
base_seed=42
P0 = amm.initial_price
price_ranges = [
    {"name": "Narrow", "lower": round(P0 * 0.90, 2), "upper": round(P0 * 1.10, 2)},
    {"name": "Medium", "lower": round(P0 * 0.80, 2), "upper": round(P0 * 1.20, 2)},
    {"name": "Wide",   "lower": round(P0 * 0.70, 2), "upper": round(P0 * 1.30, 2)},
]

fee_levels = [
    {"name": "Low", "value": 0.0005, "tier": "0.05%"},
    {"name": "Medium", "value": 0.003, "tier": "0.30%"},
    {"name": "High", "value": 0.01, "tier": "1.00%"}
]

volatility_levels = [
    {"name": "Low", "value": 0.30},
    {"name": "Medium", "value": 0.60},
    {"name": "High", "value": 0.90}]
combine=list(itertools.product(price_ranges,fee_levels,volatility_levels))

metrics=["lp_return","hodl_return","relative_performance","impermanent_loss","total_fees","active_day"]
data={}
for p,f,v in combine:
    key=(p["name"],f["name"],v["name"])
    data[key]={m: [] for m in metrics}
row=[]

def confidence(values,level=0.95):
    n=len(values)
    mean=statistics.mean(values)
    std=statistics.stdev(values)
    se=std/math.sqrt(len(values))
    tc=t.ppf(1-(1-level)/2,df=n-1)
    margin=tc*se
    lower,upper=mean-margin,mean+margin
    return mean,std,lower,upper

for r in range(R):
    seed=base_seed+r
    for p,f,v in combine:
        key=(p["name"],f["name"],v["name"])
        result = amm.simulation(lower=p["lower"],upper=p["upper"],fee_tier=f["tier"],sig=v["value"],seed=seed,daily_vol=daily_vol_by_tier[f["tier"]])
        final=result[-1]
        active_day=sum(1 for item in result[1:] if item["in_range"])
        val={"lp_return":final["lp_return"],
             "hodl_return":final["hodl_return"],
             "relative_performance":final["relative_performance"],
             "impermanent_loss":final["impermanent_loss"],
             "total_fees":final["cumulative_fees"],
             "active_day":active_day}
        for m in metrics:
            data[key][m].append(val[m])
        row.append({"replication": r + 1,
                    "seed": seed,"price_range": p["name"],
                    "lower_price": p["lower"],"upper_price": p["upper"],
                    "fee_level": f["name"],"fee_rate": f["value"],
                    "volatility_level":v["name"],"sigma": v["value"],**val})
        output_file = DATA_DIR / "amm_experiment.csv"

        with open(output_file, "w", newline="", encoding="utf-8-sig") as f:
            fieldnames = list(row[0].keys())

            writer = csv.DictWriter(f, fieldnames=fieldnames)

            writer.writeheader()
            writer.writerows(row)

        print("\nRaw experiment data saved successfully!")
        print("Total observations:", len(row))
        print("File:", output_file)

for p, f, v in combine:
    key = (p["name"], f["name"], v["name"])
    print("\n========================")
    print("Price Range:", p["name"])
    print("Fee Rate:", f["value"])
    print("Volatility:", v["value"])
    print("========================")
    for m in metrics:
        mean, std, lower, upper = confidence(data[key][m])
        scale = 100 if m in [
            "lp_return",
            "hodl_return",
            "relative_performance",
            "impermanent_loss"] else 1
        print("\n", m)
        print("Mean:", round(mean * scale, 3))
        print("SD:", round(std * scale, 3))
        print("95% CI:", (round((lower * scale), 3),round((upper * scale), 3)))
    rp_val = data[key]["relative_performance"]
    win_count = sum(1 for x in rp_val if x > 0)
    win_rate = win_count / len(rp_val) * 100
    print("\nLP Win Rate:", round(win_rate, 2), "%")
    print("LP Beats HODL:", win_count, "/", len(rp_val))










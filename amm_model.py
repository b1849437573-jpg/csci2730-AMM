import math
import random
import matplotlib.pyplot as plt

initial_price= 2273.17
initial_capital=20000
lower_price = initial_price*0.7
upper_price = initial_price*1.3
lower=lower_price
upper=upper_price
POOL_LIQUIDITY_RANGE = {
    "0.05%": {
        (1591.22, 1818.54): 2656067.38,
        (1818.54, 2045.85): 10601444.67,
        (2045.85, 2500.49): 6040716.48,
        (2500.49, 2727.80): 2425433.34,
        (2727.80, 2955.12): 1690815.15,
    },
    "0.30%": {
        (1591.22, 1818.54): 438203.05,
        (1818.54, 2045.85): 769128.11,
        (2045.85, 2500.49): 1550139.65,
        (2500.49, 2727.80): 991755.38,
        (2727.80, 2955.12): 744294.28,
    },
    "1.00%": {
        (1591.22, 1818.54): 13745.08,
        (1818.54, 2045.85): 16333.06,
        (2045.85, 2500.49): 16221.12,
        (2500.49, 2727.80): 15183.96,
        (2727.80, 2955.12): 14630.21,
    },
}

FEE_RATES = {
    "0.05%": 0.0005,
    "0.30%": 0.003,
    "1.00%": 0.01
}
average_daily_volume = {
    "0.05%": 100762822.99,
    "0.30%": 6295344.45,
    "1.00%": 19087.39,
}
#trading volume



mu=0.00
sigma=0.60
days=365
dt=1/365

def initial_position(initial_price,initial_capital,lower_price,upper_price):
    sqrt_p=math.sqrt(initial_price)
    sqrt_pa=math.sqrt(lower_price)
    sqrt_pb=math.sqrt(upper_price)
    denominator=(2*sqrt_p- initial_price / sqrt_pb- sqrt_pa)
    initial_liquid=initial_capital/denominator
    initial_eth=initial_liquid *(1/sqrt_p-1/sqrt_pb)
    initial_usdc=initial_liquid *(sqrt_p-sqrt_pa)
    initial_val=initial_eth*initial_price +initial_usdc
    return initial_liquid,initial_eth,initial_usdc

def calculate_performance(eth,usdc,market_price,c_fees,hodl_eth,hodl_usdc,initial_capital):
    position_val=eth*market_price+usdc
    lp_val= position_val+c_fees
    hodl_val= hodl_eth*market_price+hodl_usdc
    lp_return=lp_val/initial_capital-1
    hodl_return=hodl_val/initial_capital-1
    imper_loss= position_val/hodl_val-1
    relate_perform=lp_val/hodl_val-1
    return  {"lp_value":lp_val,
             "hodl_value":hodl_val,
             "lp_return":lp_return,
             "hodl_return":hodl_return,
             "impermanent_loss":imper_loss,
             "relative_performance":relate_perform,
             "cumulative_fees":c_fees}

def update_position(market_price,liquidity,lower_price,upper_price):
    sqrt_p=math.sqrt(market_price)
    sqrt_pa=math.sqrt(lower_price)
    sqrt_pb=math.sqrt(upper_price)
    if market_price<lower_price:
        eth=liquidity*(1/sqrt_pa-1/sqrt_pb)
        usdc=0
        inRange=False
    elif market_price>=upper_price:
        eth=0
        usdc=liquidity*(sqrt_pb-sqrt_pa)
        inRange=False
    else:
        eth=liquidity*(1/sqrt_p-1/sqrt_pb)
        usdc=liquidity*(sqrt_p-sqrt_pa)
        inRange=True
    return eth,usdc,inRange

def calculate_fee(inRange,market_price,trade_vol,fee_rate,position_liquidity,pool_liquid_range):
    if not inRange:
        return 0
    pool_active_liquidity = None
    for (l, u), tl in pool_liquid_range.items():
        if l <= market_price < u:
            pool_active_liquidity = tl
            break

    total_active_liquidity = (pool_active_liquidity + position_liquidity)
    liquidity_share = (position_liquidity / total_active_liquidity)
    pool_fee = trade_vol * fee_rate
    fee_income = pool_fee * liquidity_share
    return fee_income

def generate_price_path(mu,sigma,days,dt,initial_price,seed=None):
    r=random.Random(seed)
    price=initial_price
    prices=[price]
    for i in range(days):
        z=r.gauss(0,1)
        price=price*math.exp((mu-sigma**2/2)*dt+sigma*math.sqrt(dt)*z)
        prices.append(price)
    return prices

def simulation(lower=lower, upper=upper, fee_tier="0.30%", sig=sigma, seed=None, daily_vol=None):
    if fee_tier not in FEE_RATES:
        raise ValueError(f"Invalid fee tier: {fee_tier}")

    fee_rate = FEE_RATES[fee_tier]
    pool_liquid_range = POOL_LIQUIDITY_RANGE[fee_tier]
    if daily_vol is None:
        daily_vol = [average_daily_volume[fee_tier]] * days
    if len(daily_vol)!=days:
        raise ValueError("daily volume insufficient")
    initial_liquid,initial_eth,initial_usdc=initial_position(initial_price,initial_capital,lower,upper)
    hodl_eth=initial_eth
    hodl_usdc=initial_usdc

    prices=generate_price_path(mu,sig,days,dt,initial_price,seed)
    c_fees=0
    results=[]

    for i,market_price in enumerate(prices):
        eth,usdc, inRange=update_position(market_price,initial_liquid,lower,upper)
        if i==0:
            fee_income=0
        else:
            daily_trade_vol=daily_vol[i-1]
            fee_income = calculate_fee(inRange, market_price, daily_trade_vol, fee_rate, initial_liquid,pool_liquid_range)
        c_fees=c_fees+fee_income
        result=calculate_performance(eth,usdc,market_price,c_fees,hodl_eth,hodl_usdc,initial_capital)
        result["day"]=i
        result["market_price"]=market_price
        result["eth"]=eth
        result["usdc"]=usdc
        result["in_range"]=inRange
        result["daily_fee_income"]=fee_income
        results.append(result)
    return results

def plot_results(results):
    time=[r["day"] for r in results]
    prices=[r["market_price"] for r in results]
    lp_values=[r["lp_value"] for r in results]
    hodl_values=[r["hodl_value"] for r in results]
    imper_loss=[r["impermanent_loss"]*100 for r in results]
    relative_performs = [r["relative_performance"] * 100 for r in results]
    plt.figure(figsize=(10,5))
    plt.plot(time,prices,label="eth price")
    plt.xlabel("Day")
    plt.ylabel("ETH Price")
    plt.title("ETH Market Price ")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(10,5))
    plt.plot(time,lp_values,label="LP")
    plt.plot(time,hodl_values,label="HODL")
    plt.xlabel("Day")
    plt.ylabel("Portfolio Value")
    plt.title("LP VS HODL Portfolio Value")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(10,5))
    plt.plot(time,imper_loss,label="Impermanent loss")
    plt.xlabel("Day")
    plt.ylabel("Impermanent Loss")
    plt.title("Impermanent Loss over time")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(10,5))
    plt.plot(time,relative_performs,label="Relative Performance")
    plt.xlabel("Day")
    plt.ylabel("Relative Performance")
    plt.title("Relative Performance over time")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()



if __name__ == "__main__":
    results = simulation(lower=lower, upper=upper,fee_tier="0.30%", sig=0.6, seed=42)
    final = results[-1]
    active_days = sum(1 for r in results[1:] if r["in_range"])
    print("===== AMM Simulation =====")
    print("Total Records:", len(results))
    print("Active Days:", active_days)
    print("Final ETH Price:",round(final["market_price"], 2))
    print("Total Fees:",round(final["cumulative_fees"], 4))
    print("LP Value:",round(final["lp_value"], 2))
    print("HODL Value:",round(final["hodl_value"], 2))
    print("LP Return:",round(final["lp_return"] * 100, 2), "%")
    print("HODL Return:",round(final["hodl_return"] * 100, 2), "%")
    print("Impermanent Loss:",round(final["impermanent_loss"] * 100, 2), "%")
    print("Relative Performance:",round(final["relative_performance"] * 100, 2), "%")
    plot_results(results)

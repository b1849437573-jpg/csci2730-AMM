def run_experiment(mu,sigma,days,dt,trade_vol,replications):
    final_results=[]
    for i in range(replications):
        results=simulation(mu,sigma,days,dt,trade_vol)
        final_results.append(results[-1])

    lp_returns=[r["lp_return"] for r in final_results]
    hodl_returns=[r["hodl_return"] for r in final_results]
    imper_losses=[r["impermanent_loss"] for r in final_results]
    relative_performs=[r["relative_performance"] for r in final_results]
    metrics = {
        "LP Return": lp_returns,
        "HODL Return": hodl_returns,
        "Impermanent Loss": imper_losses,
        "Relative Performance": relative_performs
    }
    for name,val in metrics.items():
        mean=statistics.mean(val)
        sd=statistics.stdev(val)
        half_width=1.96*sd/math.sqrt(replications)
        lower,upper=mean-half_width,mean+half_width
        print(name)
        print("Mean:",round(mean,4))
        print("SD:",round(sd,4))
        print("95% CI:",[round(lower,4),round(upper,4)])
        print()
    outperform=sum(1 for r in relative_performs if r>0)
    out_prob=outperform/replications
    print("LP outperformance probability:",round(out_prob,4))

    return final_results
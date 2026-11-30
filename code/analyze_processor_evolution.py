"""Phase 5 extension: processor evolution and exploratory out-of-time forecasts.
Only historical release years 2017-2025 are used for fit. 2026 is a partial year and only a diagnostic.
Public score provenance is incomplete; all projections are conditional scenario estimates, not product predictions.
"""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import theilslopes
import json, hashlib
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'CPU_Cleaned_Modeling_Data.csv'
OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
FIG=ROOT/'figures';FIG.mkdir(exist_ok=True)
RNG=np.random.default_rng(20261130)
TARGS={'passmark_single_thread':'PassMark single-thread','passmark_multi_core':'PassMark multi-core'}
# These benchmark-specific figures are not comparable as absolute scores.
D=pd.read_csv(DATA,low_memory=False)
D=D[D.manufacturer.isin(['Intel','AMD']) & D.match_status.eq('matched') & (D.category_master=='Desktop')].copy()
D['year']=pd.to_numeric(D.release_year_safe_for_chronological_test,errors='coerce')
D['cores']=pd.to_numeric(D.cores,errors='coerce')
for t in TARGS:D[t]=pd.to_numeric(D[t],errors='coerce')
D=D[(D.year.between(2017,2026)) & (D.cores.between(4,16))]
D=D[~D.cpu_name.str.contains(r'\b(?:Threadripper|EPYC|Xeon)\b',case=False,regex=True,na=False)]
D=D.drop_duplicates(['manufacturer','cpu_name','year'])
assert len(D)>300
summary=[]; evolution=[]; growth=[]; backtests=[]; forecasts=[]; diagnostics=[]; scaling=[]

def fit_slope(hist):
    years=np.array(sorted(hist),float);y=np.log(np.array([hist[x] for x in years],float))
    # Robust Theil-Sen log-linear trend. Retain annual evidence for interpretability.
    return float(theilslopes(y,years)[0]) if len(years)>=3 else 0.0

def predict(hist,year,method):
    anchor=max(hist);v=hist[anchor]
    rate=fit_slope(hist) if method=='theil_sen' else 0.0
    return float(v*np.exp(rate*(year-anchor)))

# Notebook/training never estimates scores from other benchmark targets.
for manu in ['Intel','AMD']:
 for target,label in TARGS.items():
    sub=D[(D.manufacturer==manu)&(D[target]>0)].copy()
    for yr,gg in sub.groupby('year'):
       summary.append({'manufacturer':manu,'target':target,'year':int(yr),'cpu_models':len(gg),'median_score':float(gg[target].median()),'p75_score':float(gg[target].quantile(.75)),'p90_score':float(gg[target].quantile(.9)),'median_cores':float(gg.cores.median())})
    annual={int(y):float(g[target].quantile(.75)) for y,g in sub.groupby('year') if int(y)<=2025 and len(g)>=8 and int(y)>=2017}
    assert 2019 in annual and 2025 in annual, (manu,target,annual)
    for year in range(2018,2026):
       if year in annual and year-1 in annual:
         growth.append({'manufacturer':manu,'target':target,'from_year':year-1,'to_year':year,'p75_gain_pct':100*(annual[year]/annual[year-1]-1)})
    evolution.append({'manufacturer':manu,'target':target,'p75_2019':annual[2019],'p75_2025':annual[2025], 'change_2019_2025_pct':100*(annual[2025]/annual[2019]-1), 'observed_CAGR_pct':100*((annual[2025]/annual[2019])**(1/6)-1), 'cpu_models_2019':len(sub[sub.year==2019]),'cpu_models_2025':len(sub[sub.year==2025])})
    # Rolling-origin one-year hindcast, no peeking into future of origin.
    for origin in [2021,2022,2023,2024]:
        hist={y:v for y,v in annual.items() if 2017<=y<=origin}
        if origin+1 not in annual or len(hist)<4:continue
        observed=annual[origin+1]
        for method in ['persistence','theil_sen']:
            pred=predict(hist,origin+1,method)
            backtests.append({'manufacturer':manu,'target':target,'training_through':origin,'forecast_year':origin+1,'method':method,'predicted_p75':pred,'observed_p75':observed,'absolute_pct_error':100*abs(pred-observed)/observed,'error_pct':100*(pred/observed-1)})
    group_bt=[r for r in backtests if r['manufacturer']==manu and r['target']==target]
    med_errors={m:float(np.median([x['absolute_pct_error'] for x in group_bt if x['method']==m])) for m in ['persistence','theil_sen']}
    method=min(med_errors,key=med_errors.get)
    hist={y:v for y,v in annual.items() if 2019<=y<=2025}
    historical_2019_2025_log_growth=np.log(annual[2025]/annual[2019])/6.0
    original_slope=fit_slope(hist) if method=='theil_sen' else 0.0
    one_year_error=max(float(med_errors[method])/100,.08)
    # CPU-level within-release-year bootstrap for sampling variability (not a formal calibrated forecasting CI)
    boot=[]
    for i in range(400):
       by_year={}
       for yr in range(2019,2026):
          vals=sub.loc[sub.year==yr,target].dropna().to_numpy(dtype=float)
          if len(vals)<8:continue
          sample=RNG.choice(vals,size=len(vals),replace=True)
          by_year[yr]=float(np.quantile(sample,.75))
       if 2025 in by_year and len(by_year)>=5:
          boot.append((by_year[2025],fit_slope(by_year) if method=='theil_sen' else 0.))
    anchor=annual[2025]
    for year in [2026,2027,2028,2030]:
        horizon=year-2025
        central=predict(hist,year,method)
        samples=np.array([v*np.exp(rate*horizon) for v,rate in boot])
        # Extra uncertainty from observed rolling backtest errors; floor 8%/year, scaling with sqrt(h).
        lo,hi=np.quantile(samples,[.1,.9])
        widen=one_year_error*np.sqrt(horizon)
        lower=max(0.,float(lo*(1-widen)))
        upper=float(hi*(1+widen))
        forecasts.append({'manufacturer':manu,'benchmark':target,'year':year,'observed_2025_p75':anchor,'chosen_method':method,'trained_on_years':'2019-2025','projected_p75':central,'plausible_low_scenario':lower,'plausible_high_scenario':upper,'growth_vs_2025_pct':100*(central/anchor-1),'if_2019_2025_CAGR_continued_score':float(anchor*np.exp(historical_2019_2025_log_growth*horizon)),'if_2019_2025_CAGR_continued_growth_pct':100*(np.exp(historical_2019_2025_log_growth*horizon)-1),'annual_log_slope_pct':100*original_slope,'historical_2019_2025_CAGR_pct':100*(np.exp(historical_2019_2025_log_growth)-1),'backtest_median_abs_pct_error':med_errors[method],'warning':'illustrative scenario, not individual future CPU score or formal probabilistic CI; inputs unverified'})
    current=sub[sub.year==2026]
    diagnostics.append({'manufacturer':manu,'target':target,'decision_rule':'choose best median 1y rolling-origin APE', 'chosen_method':method,'persistence_median_APE_pct':med_errors['persistence'],'theil_sen_median_APE_pct':med_errors['theil_sen'],'forecast_2026':predict(hist,2026,method),'partial_year_2026_n':len(current),'partial_year_2026_p75':float(current[target].quantile(.75)) if len(current) else np.nan,'note':'2026 partial-year diagnostic only, not full prospective validation'})

# Within-benchmark multicore/single proxy: not physical scaling or energy efficiency.
ratio=D[(D.passmark_single_thread>0)&(D.passmark_multi_core>0)].copy()
ratio['multi_to_single_ratio']=ratio.passmark_multi_core/ratio.passmark_single_thread
ratio['multi_per_core']=ratio.passmark_multi_core/ratio.cores
for (man,year),grp in ratio.groupby(['manufacturer','year']):
 if 2019<=year<=2026 and len(grp)>=8:
    scaling.append({'manufacturer':man,'year':int(year),'n_models':len(grp),'median_multi_to_single_ratio':grp.multi_to_single_ratio.median(),'median_multi_per_core':grp.multi_per_core.median(),'median_cores':grp.cores.median(), 'warning':'cross-model composition confounds, not parallel efficiency measurement'})

pd.DataFrame(summary).to_csv(OUT/'13_Annual_CPU_Performance_Evolution.csv',index=False)
pd.DataFrame(evolution).to_csv(OUT/'14_2019_2025_Observed_Performance_Growth.csv',index=False)
pd.DataFrame(growth).to_csv(OUT/'15_Annual_Year_On_Year_Gains.csv',index=False)
pd.DataFrame(backtests).to_csv(OUT/'16_Rolling_Origin_Forecast_Backtests.csv',index=False)
pd.DataFrame(forecasts).to_csv(OUT/'17_2027_2030_Scenario_Projections.csv',index=False)
pd.DataFrame(diagnostics).to_csv(OUT/'18_Forecast_Selection_And_2026_Diagnostics.csv',index=False)
pd.DataFrame(scaling).to_csv(OUT/'19_Multi_vs_Single_Scaling_Proxy.csv',index=False)

# Key figures: observed evolution in 2019–2025 with independently distinguished 2026 partial sample; future scenario bands.
for target,label in TARGS.items():
    df=pd.DataFrame(summary);df=df[(df.target==target)&df.year.between(2017,2026)]
    fig,ax=plt.subplots(figsize=(9,4.8))
    for manu in ['Intel','AMD']:
        a=df[(df.manufacturer==manu)&(df.year<=2025)].sort_values('year')
        ax.plot(a.year,a.p75_score,marker='o',label=manu+' observed 75th percentile')
        b=df[(df.manufacturer==manu)&(df.year==2026)]
        if len(b):ax.scatter(b.year,b.p75_score,marker='x',s=65,label=manu+' 2026 partial')
    ax.set(title=label+': annual observed upper-quartile scores',xlabel='CPU release year',ylabel=label+' score (not other-suite comparable)')
    ax.legend(fontsize=8);ax.grid(alpha=.2);fig.tight_layout();fig.savefig(FIG/('evolution_'+target+'.png'),dpi=170);plt.close(fig)

    fig,ax=plt.subplots(figsize=(9,4.8))
    for manu in ['Intel','AMD']:
        h=df[(df.manufacturer==manu)&df.year.between(2019,2025)].sort_values('year')
        ff=pd.DataFrame(forecasts);ff=ff[(ff.manufacturer==manu)&(ff.benchmark==target)].sort_values('year')
        col=ax.plot(h.year,h.p75_score,marker='o',label=manu+' observed to 2025')[0].get_color()
        ax.plot([2025]+ff.year.tolist(),[h[h.year==2025].p75_score.iloc[0]]+ff.projected_p75.tolist(),linestyle='--',marker='.',color=col,label=manu+' projection')
        ax.fill_between(ff.year,ff.plausible_low_scenario,ff.plausible_high_scenario,color=col,alpha=.12)
    for manu in ['Intel','AMD']:
        ff=pd.DataFrame(forecasts);ff=ff[(ff.manufacturer==manu)&(ff.benchmark==target)].sort_values('year')
        ax.plot(ff.year,ff.if_2019_2025_CAGR_continued_score,linestyle=':',linewidth=1.5,alpha=.6,label=manu+' historical-CAGR what-if')
    ax.axvline(2025,linestyle=':',color='black',alpha=.6)
    ax.set(title=label+': conditional 2026–2030 scenarios',xlabel='Release year (2026 onward are hypothetical scenarios)',ylabel=label+' score')
    ax.legend(fontsize=8);ax.grid(alpha=.2);fig.tight_layout();fig.savefig(FIG/('future_'+target+'.png'),dpi=170);plt.close(fig)

fig,ax=plt.subplots(figsize=(9,4.7))
ss=pd.DataFrame(scaling)
for manu in ['Intel','AMD']:
 a=ss[(ss.manufacturer==manu)&(ss.year<=2025)].sort_values('year')
 ax.plot(a.year,a.median_multi_to_single_ratio,marker='o',label=manu)
ax.set(title='Multicore-to-single-score ratio across CPU release cohorts',xlabel='Release year',ylabel='Median PassMark multi / single score ratio');ax.legend();ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(FIG/'multicore_scaling_proxy.png',dpi=170);plt.close(fig)

summary_manifest={'input_sha256':hashlib.sha256(DATA.read_bytes()).hexdigest(),'scope':'Intel/AMD; matched Desktop 4–16-core mainstream segment, excluding Xeon/EPYC/Threadripper; 2017–2025 history; 2026 partial diagnostic' ,'forecast_targets':list(TARGS),'history_years':'2019–2025','model_selection':'rolling-origin 2021–2024 1-year median absolute percentage error comparing persistence with Theil-Sen log trend','forecast_years':[2026,2027,2028,2030], 'forecast_band':'within-year CPU bootstrap 10th–90th quantile broadened by empirical backtest error; indicative scenario range NOT confidence interval', 'important_qualification':'forecast is conditional extrapolation of historical cohort 75th percentile; separate historic CAGR extrapolation is a counterfactual what-if, not prediction of particular unreleased CPU or 2027 technology','source_verification':'benchmark score sources not comprehensively independent; indicative only'}
(OUT/'20_Future_Study_Methodology.json').write_text(json.dumps(summary_manifest,indent=2))
print('RESULTS: observed growth 2019 to 2025\n',pd.DataFrame(evolution).to_string(index=False))
print('\nROLLING BACKTEST SELECTION\n',pd.DataFrame(diagnostics).to_string(index=False))
print('\n2027 and 2030 projections\n',pd.DataFrame(forecasts).query('year in [2027,2030]')[['manufacturer','benchmark','year','chosen_method','projected_p75','plausible_low_scenario','plausible_high_scenario','growth_vs_2025_pct']].to_string(index=False))
print('\nGenerated evolution/forecast results successfully.')

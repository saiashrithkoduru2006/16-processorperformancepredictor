"""Student-scale CPU research data story. All figures are drawn from the frozen uploaded dataset and prior executed experiments.
No model is trained here; training is reproducible in evaluate_prediction_models.py. All future numbers are scenario assumptions.
"""
# STEP 1 - Reading our actual files
from pathlib import Path
import json, re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
RES=ROOT/'results'
FIG=ROOT/'figures'
FIG.mkdir(exist_ok=True)
plt.rcParams.update({'figure.dpi':115,'savefig.dpi':165,'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':False})
COLORS={'Intel':'#21618c','AMD':'#d35400','Apple':'#239b56','Qualcomm':'#8e44ad'}
TARGS=['passmark_single_thread','passmark_multi_core','geekbench7_single_core','geekbench7_multi_core','cinebench_2026_multi','cinebench_2024_multi','cinebench_r23_multi']
LABELS=['PassMark single','PassMark multi','GB7 single','GB7 multi','CB 2026 multi','CB 2024 multi','CB R23 multi']
d=pd.read_csv(DATA/'CPU_Cleaned_Modeling_Data.csv',low_memory=False)
master=pd.read_csv(DATA/'CPU_Master_Specifications_2026.csv',low_memory=False)
source=pd.read_csv(DATA/'Benchmark_Source_Log.csv',low_memory=False)
for c in TARGS+['release_year','cores','threads','base_clock_ghz','max_boost_ghz','l2_cache_mb','l3_cache_mb','tdp_w']:
    d[c]=pd.to_numeric(d[c],errors='coerce')
d['release_year']=d['release_year'].where(d.release_year.between(2000,2026))
for c in TARGS:
    d.loc[d[c]<=0,c]=np.nan
figures=[]
def finish(fig,name,question,meaning):
    fig.tight_layout(pad=1.4)
    fig.savefig(FIG/name,bbox_inches='tight')
    plt.close(fig)
    figures.append({'file':name,'question':question,'interpretation':meaning})

# STEP 2 - How much information have we collected?
annual=(d[d.release_year.notna()].groupby(['release_year','manufacturer']).size().unstack(fill_value=0).reindex(columns=list(COLORS),fill_value=0))
fig,ax=plt.subplots(figsize=(10.2,4.1))
bottom=np.zeros(len(annual))
for m in COLORS:
    vals=annual[m].to_numpy();ax.bar(annual.index.astype(int),vals,bottom=bottom,label=m,color=COLORS[m]);bottom+=vals
ax.set(title='How many benchmark-linked CPU models are represented each year?',xlabel='Recorded release year',ylabel='Number of CPU rows');ax.legend(ncol=4,fontsize=8)
finish(fig,'01_year_coverage.png','When does our collected dataset cover the most CPUs?','Coverage is uneven. Small early-year cohorts cannot support confident industry-wide claims.')
valid=d[TARGS].notna().sum()
fig,ax=plt.subplots(figsize=(9,4.6)); ax.barh(LABELS,valid.values,color='#21618c');ax.invert_yaxis()
for i,v in enumerate(valid):ax.text(v+12,i,str(int(v)),va='center',fontsize=9)
ax.set(xlim=(0,1500),xlabel='Rows with a positive score',title='How much data exists for each benchmark?')
finish(fig,'02_scores_by_benchmark.png','Which outcome can we model reliably?','PassMark targets have much broader coverage than most Cinebench and Geekbench targets.')
cover=d.groupby('manufacturer')[TARGS].apply(lambda g:g.notna().mean()*100).reindex(list(COLORS))
fig,ax=plt.subplots(figsize=(10.5,3.8));im=ax.imshow(cover.to_numpy(),vmin=0,vmax=100,cmap='Blues',aspect='auto')
ax.set(yticks=range(4),yticklabels=cover.index,xticks=range(7),xticklabels=LABELS,title='Benchmark coverage within each manufacturer (%)')
plt.setp(ax.get_xticklabels(),rotation=25,ha='right')
for i in range(4):
 for j in range(7):ax.text(j,i,f'{cover.iloc[i,j]:.0f}%',ha='center',va='center',color='white' if cover.iloc[i,j]>58 else 'black',fontsize=8)
fig.colorbar(im,ax=ax,label='% of that manufacturer’s rows')
finish(fig,'03_vendor_coverage_heatmap.png','Are all manufacturers equally represented?','Cross-architecture tests are limited by very small Apple/Qualcomm cohorts and missing targets.')
features=['release_year','cores','threads','base_clock_ghz','max_boost_ghz','l2_cache_mb','l3_cache_mb','tdp_w']
missing=d.groupby('manufacturer')[features].apply(lambda g:g.isna().mean()*100).reindex(list(COLORS))
fig,ax=plt.subplots(figsize=(10.4,3.8));im=ax.imshow(missing.to_numpy(),vmin=0,vmax=100,cmap='Oranges',aspect='auto')
ax.set(yticks=range(4),yticklabels=missing.index,xticks=range(len(features)),xticklabels=['Year','Cores','Threads','Base GHz','Boost GHz','L2','L3','TDP'],title='Which hardware specifications are missing? (%)')
for i in range(4):
 for j in range(len(features)):ax.text(j,i,f'{missing.iloc[i,j]:.0f}',ha='center',va='center',fontsize=7)
fig.colorbar(im,ax=ax,label='Missing %')
finish(fig,'04_missing_hardware_heatmap.png','Which features need special handling?','Missingness differs by vendor; imputations must be learned on training folds only.')
source_counts=d.source_status.fillna('No status').value_counts()
fig,ax=plt.subplots(figsize=(8.3,3.5)); ax.barh(['Logged addition, not web-checked','Original, not rechecked'],[int(source_counts.get('logged_addition_not_independently_verified',0)),int(source_counts.get('uploaded_value_not_rechecked',0))],color=['#c17b28','#5c677d']);ax.invert_yaxis();ax.set(xlabel='CPU rows',title='Evidence strength: compilation is not source-level verification')
finish(fig,'05_source_verification_gap.png','Can we claim every value is independently checked?','No. Logs are useful provenance, but mostly link to listings rather than model-specific score evidence.')

# STEP 3 - Looking at historical CPU performance: describe cohorts, not an entire market
history=pd.read_csv(RES/'13_Annual_CPU_Performance_Evolution.csv')
history=history[history['year'].between(2017,2026)]
for t,label,fname in [('passmark_single_thread','Single-thread','06_single_core_evolution.png'),('passmark_multi_core','Multi-core','07_multi_core_evolution.png')]:
 fig,ax=plt.subplots(figsize=(9.5,4.6))
 for m in ['Intel','AMD']:
  x=history[(history.manufacturer==m)&(history.target==t)&(history.year<=2025)].sort_values('year')
  ax.plot(x.year,x.p75_score,'o-',label=m+' observed P75',color=COLORS[m])
  if len(x):
   for _,r in x.iterrows():
    if r.year in [2019,2025]:ax.annotate(f'n={int(r.cpu_models)}',(r.year,r.p75_score),textcoords='offset points',xytext=(4,7),fontsize=8)
 ax.axvline(2025,color='#999999',linestyle=':',lw=1);ax.set(title=f'{label} performance from 2017 to 2025 (matched 4–16 core desktop cohort)',xlabel='Release year',ylabel='PassMark score (75th percentile)');ax.legend()
 finish(fig,fname,'How did upper-quartile scores change over recent generations?','Scores describe the processors present in each year; models, prices and workload conditions are not held fixed.')
growth=pd.read_csv(RES/'14_2019_2025_Observed_Performance_Growth.csv')
fig,ax=plt.subplots(figsize=(9.5,4.2))
xx=np.arange(4)
ax.bar(xx,growth['change_2019_2025_pct'],color=[COLORS.get(m,'#444') for m in growth.manufacturer])
for i,r in growth.iterrows():ax.text(i,r.change_2019_2025_pct+3,f'{r.change_2019_2025_pct:.0f}%\n(n={int(r.cpu_models_2019)} → {int(r.cpu_models_2025)})',ha='center',fontsize=8)
ax.set(xticks=xx,xticklabels=[r.manufacturer+'\n'+('single' if 'single' in r.target else 'multi') for _,r in growth.iterrows()],ylabel='Change in annual P75 (%)',title='2019 → 2025: how much did the observed CPU cohort change?',ylim=(0,max(growth['change_2019_2025_pct'])*1.22))
finish(fig,'08_2019_2025_cohort_gain.png','What was the 2019–2025 relative change?','Multi-core gains can reflect increasing cores and shifts in sampled products; this is not a same-CPU speedup.')
# The early years provide historical context, not a reliable annual growth model.
early=d[d.manufacturer.isin(['Intel','AMD']) & d.release_year.between(2005,2026)].copy()
early['period']=pd.cut(early.release_year,bins=[2004,2009,2014,2019,2023,2026],labels=['2005–09','2010–14','2015–19','2020–23','2024–26'])
values=[]
for p,g in early.groupby('period',observed=True):
 z=g[['passmark_single_thread','passmark_multi_core']].notna().sum()
 values.append({'release_period':str(p),'n_CPUs':len(g),'PassMark_single_n':int(z.iloc[0]),'PassMark_multi_n':int(z.iloc[1]),'single_median':float(g.passmark_single_thread.median()),'multi_median':float(g.passmark_multi_core.median())})
periods=pd.DataFrame(values);periods.to_csv(RES/'21_Historical_Cohort_2005_2026.csv',index=False)
fig,axs=plt.subplots(1,2,figsize=(10,3.7))
axs[0].bar(periods.release_period,periods.single_median,color='#21618c');axs[0].set(title='Median single-thread',ylabel='PassMark score')
axs[1].bar(periods.release_period,periods.multi_median,color='#d35400');axs[1].set(title='Median multi-core',ylabel='PassMark score')
for ax in axs:ax.tick_params(axis='x',rotation=23)
fig.suptitle('2005–2026 historical context (different CPUs, not controlled cohorts)',fontsize=12)
finish(fig,'09_early_to_current.png','How different are the early and modern CPU cohorts?','Long-run gains are visible but historical sampling changes; not a Moore’s Law estimate or fixed-workload experiment.')

# STEP 4 - Hardware relationships, and why they are not automatically causal
s=d[(d.cores.between(1,64))&(d.passmark_multi_core.notna())&d.manufacturer.isin(['Intel','AMD','Apple','Qualcomm'])]
fig,ax=plt.subplots(figsize=(9,4.8))
for m,g in s.groupby('manufacturer'):
 ax.scatter(g.cores,g.passmark_multi_core,label=f'{m} (n={len(g)})',s=20,alpha=.52,color=COLORS[m])
ax.set(xlabel='CPU physical core count',ylabel='PassMark multi-core score',title='More cores help, but different architectures also matter');ax.legend(fontsize=8)
finish(fig,'10_cores_vs_multicore.png','How is performance associated with core count?','Core count is a useful predictor, but architecture, clocks and sampling are important confounders.')
s=d[d.max_boost_ghz.between(1,8)&d.passmark_single_thread.notna()].copy()
fig,ax=plt.subplots(figsize=(9,4.8))
for m,g in s.groupby('manufacturer'):
 ax.scatter(g.max_boost_ghz,g.passmark_single_thread,label=f'{m} (n={len(g)})',s=20,alpha=.5,color=COLORS[m])
ax.set(xlabel='Advertised max boost (GHz)',ylabel='PassMark single-thread',title='Boost frequency does not explain everything');ax.legend(fontsize=8)
finish(fig,'11_boost_vs_single.png','Does GHz alone predict performance?','No single specification determines performance across different architectures and workloads.')
s=d[d.passmark_single_thread.gt(0)&d.passmark_multi_core.gt(0)&d.cores.between(1,64)].copy()
s['multi_single_ratio']=s.passmark_multi_core/s.passmark_single_thread
fig,ax=plt.subplots(figsize=(9,4.5))
for m,g in s.groupby('manufacturer'):
 ax.scatter(g.cores,g.multi_single_ratio,label=f'{m} (n={len(g)})',s=17,alpha=.45,color=COLORS[m])
ax.set(xlabel='Physical cores',ylabel='PassMark multi / PassMark single',title='A workload-specific scaling proxy (not parallel efficiency)');ax.legend(fontsize=8)
finish(fig,'12_scaling_proxy.png','Do more cores produce proportionately larger multi-core scores?','The ratio is an index, NOT CPU core efficiency, speedup, power efficiency, or an apples-to-apples runtime ratio.')

# STEP 5 - Is our model good only when train and test look alike?
abl=pd.read_csv(RES/'02_Grouped_CV_Ablation_Summary.csv')
chrn=pd.read_csv(RES/'03_Chronological_Holdout_2024_to_2026.csv')
fig,ax=plt.subplots(figsize=(10,4.5))
labels=['PassMark single','PassMark multi','GB7 single','GB7 multi']
x=np.arange(4); w=.25
for j,key in enumerate(['F0_year_manufacturer','F1_common_hardware','F3_full_documented_specs']):
 y=[abl[(abl.target==t)&(abl.feature_set==key)].R2_mean.iloc[0] for t in TARGS[:4]]
 ax.bar(x+(j-1)*w,y,w,label=['Year + maker','Basic hardware','All documented'][j])
ax.set(xticks=x,xticklabels=labels,ylabel='Grouped cross-validation mean R²',ylim=(0,1.06),title='Does adding documented CPU features improve generalization?');ax.legend(ncol=3,fontsize=8)
finish(fig,'13_feature_set_r2.png','Does feature engineering actually improve prediction?','The basic hardware features provide most gains; added attributes require missing-data-aware processing.')
fig,ax=plt.subplots(figsize=(9.5,4.7));x=np.arange(4)
a=[abl[(abl.target==t)&(abl.feature_set=='F3_full_documented_specs')].R2_mean.iloc[0] for t in TARGS[:4]]
b=[chrn[(chrn.target==t)&(chrn.model=='rf')].R2.iloc[0] for t in TARGS[:4]]
ax.bar(x-.18,a,.36,label='Grouped CV (different CPUs)');ax.bar(x+.18,b,.36,label='2024–26 unseen years')
ax.axhline(0,color='#444',lw=.7);ax.set(xticks=x,xticklabels=labels,ylabel='R² (higher better)',title='The headline discovery: good validation ≠ good future-generation performance');ax.legend(fontsize=8)
finish(fig,'14_cv_vs_future_r2.png','Do models predict new processor generations as well as ordinary unseen CPUs?','Not necessarily; test populations and distributions differ, so scores should not be treated as paired identical conditions.')
fig,ax=plt.subplots(figsize=(9.5,4.6));subset=chrn[chrn.model.isin(['mean','ridge','rf'])&chrn.target.isin(TARGS[:4])]
x=np.arange(4);w=.22
for j,m in enumerate(['mean','ridge','rf']):
 y=[subset[(subset.target==t)&(subset.model==m)].MAE.iloc[0] for t in TARGS[:4]]
 # Scaling within benchmark target only: normalize MAE to mean-model error for each target.
 yy=[100*y[i]/subset[(subset.target==t)&(subset.model=='mean')].MAE.iloc[0] for i,t in enumerate(TARGS[:4])]
 ax.bar(x+(j-1)*w,yy,w,label=m.title())
ax.set(xticks=x,xticklabels=labels,ylabel='MAE as % of same-target mean-baseline MAE',title='Relative error on new-generation CPUs (lower is better)');ax.legend()
finish(fig,'15_future_normalized_mae.png','Does the model beat a trivial prediction on newer hardware?','Normalization compares improvement within benchmark types, not their raw units.')
loc=pd.read_csv(RES/'05_Leave_One_Manufacturer_Out.csv')
fig,axs=plt.subplots(1,2,figsize=(11,4.8))
for k,t in enumerate(['passmark_single_thread','geekbench7_single_core']):
 dd=loc[(loc.target==t)&(loc.model=='rf')].copy().set_index('held_out_manufacturer').reindex(list(COLORS))
 axs[k].bar(dd.index,dd.R2,color=[COLORS[m] for m in dd.index]);axs[k].axhline(0,lw=.8,color='#555')
 axs[k].set(title=t.replace('_',' ').title(),ylabel='R² with manufacturer held out')
 axs[k].tick_params(axis='x',rotation=22)
 for i,(m,r) in enumerate(dd.iterrows()):
  if pd.notna(r.R2):axs[k].annotate(f'n={int(r.n_test)}',(i,r.R2),textcoords='offset points',xytext=(0,5 if r.R2>0 else -13),ha='center',fontsize=8)
fig.suptitle('Transfer to an unseen manufacturer can be much harder',fontsize=12)
finish(fig,'16_cross_architecture_transfer.png','Will Intel/AMD-trained rules generalize to Apple/Qualcomm?','Small vendor test samples and different platforms mean large uncertainty; poor transfer is informative.')
preds=pd.read_csv(RES/'04_Chronological_Predictions.csv')
for t,label,fn in [('passmark_multi_core','PassMark multi-core','17_new_cpu_scatter_passmark.png'),('geekbench7_single_core','Geekbench 7 single-core','18_new_cpu_scatter_geekbench.png')]:
 gg=preds[(preds.target==t)&(preds.model=='rf')].copy()
 fig,ax=plt.subplots(figsize=(6.6,5.4))
 for m,g in gg.groupby('manufacturer'):ax.scatter(g.actual,g.predicted,label=f'{m} n={len(g)}',color=COLORS[m],s=28,alpha=.7)
 lim=max(gg.actual.max(),gg.predicted.max());ax.plot([0,lim],[0,lim],'--',color='#666',label='Perfect prediction')
 ax.set(xlabel='Actual score',ylabel='Predicted score',title='2024–2026 unseen CPU scores: '+label);ax.legend(fontsize=8)
 finish(fig,fn,'Which newer CPU scores are badly over- or under-predicted?','Points far from the 45-degree line are errors; these can expose regime shifts or incorrect source records.')

# STEP 6 - Statistical evidence and what fails
bt=pd.read_csv(RES/'16_Rolling_Origin_Forecast_Backtests.csv')
fig,ax=plt.subplots(figsize=(10,4.4))
g=bt.groupby(['manufacturer','target','method'])['absolute_pct_error'].median().reset_index()
ind=np.arange(4);names=[f'{m}\n'+('single' if 'single' in t else 'multi') for m,t in [('Intel','passmark_single_thread'),('Intel','passmark_multi_core'),('AMD','passmark_single_thread'),('AMD','passmark_multi_core')]]
for j,m in enumerate(['persistence','theil_sen']):
 vals=[g[(g.manufacturer==a)&(g.target==b)&(g.method==m)].absolute_pct_error.iloc[0] for a,b in [('Intel','passmark_single_thread'),('Intel','passmark_multi_core'),('AMD','passmark_single_thread'),('AMD','passmark_multi_core')]]
 ax.bar(ind+(-.16 if j==0 else .16),vals,.32,label=m)
ax.set(xticks=ind,xticklabels=names,ylabel='Median 1-year absolute percentage error (%)',title='Can we beat simply carrying last year’s score forward?');ax.legend()
finish(fig,'19_forecast_backtest_comparison.png','Which simple forecasting strategy is less misleading on recent history?','Short one-year backtests favor persistence for several series; long-run extrapolation is therefore unsafe.')
ci=pd.read_csv(RES/'08_Paired_Bootstrap_Test_Intervals.csv')
fig,ax=plt.subplots(figsize=(9.4,4.5));order=ci.target.tolist();vals=ci.positive_MAE_improvement.to_numpy();low=vals-ci.CI95_lower;hi=ci.CI95_upper-vals
ax.errorbar(vals,np.arange(len(ci)),xerr=[low,hi],fmt='o',capsize=4,color='#21618c');ax.axvline(0,color='#555',lw=.7)
ax.set(yticks=range(len(ci)),yticklabels=[s.replace('_',' ') for s in order],xlabel='MAE improvement over baseline, in its own benchmark points',title='Post-hoc paired bootstrap on the earlier Phase 4 held-out predictions')
finish(fig,'20_bootstrap_intervals.png','How stable was the apparent improvement on the reused held-out set?','CIs are conditional on Phase 4 tested CPUs, not evidence of unseen-generation performance or data quality.')
imp=pd.read_csv(RES/'09_Permutation_Importance_Posthoc.csv')
print('IMPORTANCE COLUMNS',list(imp.columns))
if {'feature','MAE_increase_on_shuffle','target'}.issubset(imp.columns):
 t='passmark_multi_core'
 q=imp[imp.target==t].nlargest(10,'MAE_increase_on_shuffle')
 if len(q):
  fig,ax=plt.subplots(figsize=(9.2,4.5))
  ax.barh(q.feature.iloc[::-1],q.MAE_increase_on_shuffle.iloc[::-1],color='#21618c')
  ax.set(xlabel='Change in MAE when feature is shuffled (benchmark points)',title='Which features were important to PassMark multi-core prediction?')
  finish(fig,'21_permutation_importance.png','What increases model error when a feature is shuffled?','Permutation importance measures prediction reliance in one previous holdout, not physical causation.')

# STEP 7 - Apple M-series: measured rows + one-year illustrative M7 scenario
# Select only the base M-family chip and avoid Pro/Max/Ultra variants. M5 has no release year in uploaded table;
# Apple officially announced base M5 in 2025. M6 announced in 2026. The benchmark values remain compiled data.
base_models=[('M1',2020,2191),('M2',2022,2402),('M3',2023,2752),('M4',2024,3278),('M5',2025,3580),('M6',2026,4005)]
base=pd.DataFrame(base_models,columns=['chip','launch_year','geekbench7_single_core'])
base['source_status']='compiled project benchmark; score not individually verified here'
base['data_type']='observed_compiled'
base['gain_vs_previous_chip_pct']=100*base.geekbench7_single_core.pct_change()
# Simple transparent proposal: median of the 3 observed one-generation percentage gains M3->M4, M4->M5, M5->M6.
recent=base.gain_vs_previous_chip_pct.iloc[-3:]
gain=float(recent.median()/100)
last=float(base.geekbench7_single_core.iloc[-1]);m7_guess=last*(1+gain)
m7_lower=last*(1+max(.0,float(recent.min()/100)))
m7_upper=last*(1+float(recent.max()/100))
scenario=pd.DataFrame([{'chip':'M7 (hypothetical)','launch_year':2027,'geekbench7_single_core':m7_guess,'data_type':'conditional_scenario_not_observed','gain_vs_previous_chip_pct':gain*100,'illustrative_low':m7_lower,'illustrative_high':m7_upper,'method':'M6 score × (1 + median last three generational gains)','source_status':'not announced; not a leaked CPU benchmark or calibrated forecast'}])
base.to_csv(RES/'22_Apple_Base_M_Series_Compiled.csv',index=False)
scenario.to_csv(RES/'23_Apple_M7_What_If.csv',index=False)
fig,ax=plt.subplots(figsize=(9.5,4.5));ax.plot(base.chip,base.geekbench7_single_core,'o-',color=COLORS['Apple'],label='Compiled base M1–M6 scores')
ax.plot([5,6],[last,m7_guess],'o--',color='#d35400',label='M7 what-if (NOT measured)')
ax.fill_between([5.9,6.1],[m7_lower,m7_lower],[m7_upper,m7_upper],alpha=.25,color='#d35400')
ax.set_xticks(range(7),list(base.chip)+['M7?']);ax.set(ylabel='Geekbench 7 single-core',title='Apple base M-series (compiled data) and a transparent M7 what-if');ax.legend(fontsize=8)
finish(fig,'22_apple_m1_m7.png','How much did base Apple M-series single-core scores change?','M7 figure is a conditional illustrative extrapolation; the dataset has only six observed generations.')
# name/core mismatch audit (concrete evidence of why source validation matters)
ap=d[d.manufacturer=='Apple'].copy()
ap['named_cores']=pd.to_numeric(ap.cpu_name.str.extract(r'\b(\d+)\s+Core\b')[0],errors='coerce')
mismatch=ap[ap.named_cores.notna()&ap.cores.notna()&ap.named_cores.ne(ap.cores)]
mismatch[['cpu_name','named_cores','cores','manufacturer','release_year']].to_csv(RES/'24_Apple_Name_vs_Cores_Review.csv',index=False)
fig,ax=plt.subplots(figsize=(9.2,3.5));ax.bar(['No name/core conflict','Needs review'],[len(ap)-len(mismatch),len(mismatch)],color=['#239b56','#d35400'])
ax.set(ylabel='Apple CPU rows',title=f'An important data-quality catch: {len(mismatch)} of {len(ap)} Apple rows need core-count review')
finish(fig,'23_apple_core_count_conflicts.png','Can we trust every specification in the merged dataset?','No. This systematic mismatch check identifies rows for manual verification before architecture conclusions.')

# STEP 8 - 10/15/20-year conditional what-ifs, not made-up future chip names
# Three ASSUMED annual improvements, not fitted scientific confidence intervals.
anchor=2026
baseline=float(last)
years=[2026,2031,2036,2041,2046]
rows=[]
for rate in [0.02,0.05,0.08]:
 for y in years:
  rows.append({'baseline_chip':'Apple M6 base','baseline_year':anchor,'scenario_year':y,'annual_assumed_growth_pct':rate*100,'scenario_gb7_single_score':baseline*(1+rate)**(y-anchor),'warning':'Pure arithmetic conditional scenario; not calibrated or technologically established'})
long=pd.DataFrame(rows);long.to_csv(RES/'25_10_15_20_Year_Conditional_Scenarios.csv',index=False)
fig,ax=plt.subplots(figsize=(9.7,4.6))
for rt,g in long.groupby('annual_assumed_growth_pct'):
 ax.plot(g.scenario_year,g.scenario_gb7_single_score,'o--',label=f'Assume {rt:.0f}%/yr')
ax.axvline(2026,color='#555',linestyle=':');ax.set(xlabel='Calendar year',ylabel='Illustrative single-core score',title='What would 10–20 years look like IF a fixed growth rate continued?')
ax.legend(title='Not predicted probabilities')
finish(fig,'24_long_horizon_what_if.png','What can long-run forecasts tell us without future architecture data?','They show sensitivity to assumptions, not plausible M-series or future processor specifications.')

# STEP 9 - Export audit and notebook-friendly metrics
summary={
 'master_records':len(master),'benchmark_rows':len(d),
 'positive_scores':int(d[TARGS].notna().sum().sum()),
 'benchmarks_by_type':{x:int(d[x].notna().sum()) for x in TARGS},
 'source_log_entries':len(source),
 'manufacturers':{x:int(v) for x,v in d.manufacturer.value_counts().items()},
 'earliest_release_year':int(d.release_year.min()),'latest_release_year':int(d.release_year.max()),
 'missing_release_years':int(d.release_year.isna().sum()),
 'unverified_benchmark_rows':int(d.benchmark_score_publicly_verified.eq(False).sum()),
 'apple_cores_review_rows':len(mismatch),
 'm7_illustrative_center':round(m7_guess,1),'m7_illustrative_min_recent_gains':round(m7_lower,1),'m7_illustrative_max_recent_gains':round(m7_upper,1),
 'm7_growth_assumption_pct':round(gain*100,2),
 'figures':figures}
(RES/'26_Visual_Story_Metrics.json').write_text(json.dumps(summary,indent=2))
pd.DataFrame(figures).to_csv(RES/'27_Figure_Guide.csv',index=False)
print('FINAL METRICS:',json.dumps({k:v for k,v in summary.items() if k not in ['figures']},indent=2))
print('Figures generated',len(figures))

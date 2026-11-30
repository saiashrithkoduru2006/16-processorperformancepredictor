"""Phase 5: reproducible controlled experiments for CPU performance study.
Scope: uploaded CPU records; published scores are NOT independently verified for most rows.
No benchmark/price/name/provenance columns are permitted as model inputs.
Split groups are stable CPU identities. All model metrics are provisional research observations.
"""
import os, json, hashlib, warnings
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupKFold
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.inspection import permutation_importance
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'CPU_Cleaned_Modeling_Data.csv'
PH4=ROOT/'data'/'Initial_Model_Test_Predictions.csv'
OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
FIG=ROOT/'figures';FIG.mkdir(exist_ok=True)
SEED=42
TARGETS=['passmark_single_thread','passmark_multi_core','geekbench7_single_core','geekbench7_multi_core']
ALL_TARGETS=TARGETS+['cinebench_2026_multi','cinebench_2024_multi','cinebench_r23_multi']
BASE_NUM=['release_year','cores','threads','base_clock_ghz','max_boost_ghz']
BASE_CAT=['manufacturer','isa_family']
CACHE_NUM=['l1_cache_mb','l2_cache_mb','l3_cache_mb','performance_cores','efficiency_cores']
FULL_NUM=BASE_NUM+CACHE_NUM+['tdp_w']
FULL_CAT=BASE_CAT+['cpu_family','architecture','socket','process_technology']
FEATURE_SETS={
 'F0_year_manufacturer':['release_year','manufacturer'],
 'F1_common_hardware':BASE_NUM+BASE_CAT,
 'F2_plus_cache_and_core_type':BASE_NUM+CACHE_NUM+BASE_CAT,
 'F3_full_documented_specs':FULL_NUM+FULL_CAT
}
NUMERIC=FULL_NUM
CATEGORICAL=FULL_CAT
assert not set(sum(FEATURE_SETS.values(),[])).intersection(ALL_TARGETS)
assert not set(sum(FEATURE_SETS.values(),[])).intersection(['cpu_name','cpu_model','benchmark_row','price_usd_reference_only'])
# Known reasonable physical ranges, excluding erroneous values from input features only.
RANGES={'release_year':(1970,2026),'cores':(1,256),'threads':(1,512),
 'base_clock_ghz':(.1,8),'max_boost_ghz':(.1,9),'l1_cache_mb':(.001,512),
 'l2_cache_mb':(.001,2048),'l3_cache_mb':(.001,4096),
 'performance_cores':(0,256),'efficiency_cores':(0,256),'tdp_w':(1,2500)}

def load():
 d=pd.read_csv(DATA,low_memory=False)
 d=d[d.manufacturer.isin(['Intel','AMD','Apple','Qualcomm'])].copy()
 d=d[d.match_status.eq('matched')].copy()
 for col in NUMERIC+ALL_TARGETS+['release_year_safe_for_chronological_test']:
  d[col]=pd.to_numeric(d[col],errors='coerce')
 for c,(lo,hi) in RANGES.items():d.loc[~d[c].between(lo,hi),c]=np.nan
 for c in CATEGORICAL:d[c]=d[c].astype('string').fillna('Unknown').replace({'':'Unknown'}).astype(str)
 d['cpu_identity']=d.manufacturer.astype(str)+' | '+d.cpu_name.astype(str).str.lower().str.replace(r'\s+',' ',regex=True).str.strip()
 return d

def cohort(d,target):
 return d[d[target].notna()&(d[target]>0)].copy().reset_index(drop=True)

def build_pipe(cols, model='rf'):
 nums=[s for s in cols if s in NUMERIC]
 cats=[s for s in cols if s in CATEGORICAL]
 trans=[]
 if nums:trans.append(('num',Pipeline([('impute',SimpleImputer(strategy='median',keep_empty_features=True,add_indicator=True)),('scale',StandardScaler())]),nums))
 if cats:trans.append(('cat',Pipeline([('impute',SimpleImputer(strategy='most_frequent')),('onehot',OneHotEncoder(handle_unknown='ignore',min_frequency=3,sparse_output=False))]),cats))
 prep=ColumnTransformer(trans,remainder='drop',sparse_threshold=0)
 est={'mean':DummyRegressor(strategy='mean'),'ridge':Ridge(alpha=20),
      'rf':RandomForestRegressor(n_estimators=70,min_samples_leaf=2,max_features=.85,random_state=SEED,n_jobs=2)}[model]
 return Pipeline([('features',prep),('regressor',est)])

def metric(y,p):
 return {'MAE':float(mean_absolute_error(y,p)),'RMSE':float(np.sqrt(mean_squared_error(y,p))),
 'R2':float(r2_score(y,p)) if len(y)>1 else np.nan}

def savefig(name):
 plt.tight_layout();plt.savefig(FIG/name,dpi=170,bbox_inches='tight');plt.close()

def evaluate_ablation(d):
 rows=[];details=[]
 for target in TARGETS:
  c=cohort(d,target)
  folds=GroupKFold(n_splits=3)
  for f,(itr,ite) in enumerate(folds.split(c,groups=c.cpu_identity),1):
   tr,te=c.iloc[itr],c.iloc[ite]
   assert set(tr.cpu_identity).isdisjoint(te.cpu_identity)
   for feat,cols in FEATURE_SETS.items():
    p=build_pipe(cols,'rf');p.fit(tr[cols],tr[target]);pred=p.predict(te[cols]);s=metric(te[target],pred)
    rows.append({'target':target,'fold':f,'feature_set':feat,'n_train':len(tr),'n_test':len(te),**s})
   # mean baseline for interpretable reference
   p=build_pipe(FEATURE_SETS['F1_common_hardware'],'mean');p.fit(tr[FEATURE_SETS['F1_common_hardware']],tr[target]);pred=p.predict(te[FEATURE_SETS['F1_common_hardware']])
   details.append({'target':target,'fold':f,'feature_set':'Mean baseline','n_train':len(tr),'n_test':len(te),**metric(te[target],pred)})
  print('Ablation',target,flush=True)
 tab=pd.DataFrame(rows+details);tab.to_csv(OUT/'01_Grouped_CV_Feature_Ablation_All_Folds.csv',index=False)
 summary=tab.groupby(['target','feature_set'],as_index=False).agg(folds=('fold','count'),n_mean_test=('n_test','mean'),MAE_mean=('MAE','mean'),MAE_sd=('MAE','std'),RMSE_mean=('RMSE','mean'),R2_mean=('R2','mean'))
 summary.to_csv(OUT/'02_Grouped_CV_Ablation_Summary.csv',index=False)
 for target in TARGETS:
  s=summary[summary.target.eq(target)].sort_values('MAE_mean')
  plt.figure(figsize=(8.4,4));plt.barh(s.feature_set,s.MAE_mean,xerr=s.MAE_sd,capsize=3)
  plt.gca().invert_yaxis();plt.xlabel('Mean held-out MAE across 3 grouped folds (lower is better)');plt.title('Feature ablation: '+target.replace('_',' ').title())
  savefig('ablation_'+target+'.png')
 return tab,summary

def evaluate_chrono(d):
 rows=[]; preds=[]
 for target in TARGETS:
  c=cohort(d,target)
  c=c[c.release_year_safe_for_chronological_test.between(1970,2026)].copy()
  tr=c[c.release_year_safe_for_chronological_test<=2023]
  te=c[c.release_year_safe_for_chronological_test>=2024]
  if len(tr)<100 or len(te)<20:continue
  assert tr.cpu_identity.isin(te.cpu_identity).sum()==0
  for model in ['mean','ridge','rf']:
   cols=FEATURE_SETS['F3_full_documented_specs']
   pipe=build_pipe(cols,model);pipe.fit(tr[cols],tr[target]);pr=pipe.predict(te[cols])
   rows.append({'target':target,'model':model,'training_release_years':'<=2023','test_release_years':'2024-2026',
    'n_train':len(tr),'n_test':len(te),'n_test_Intel':int((te.manufacturer=='Intel').sum()),
    'n_test_AMD':int((te.manufacturer=='AMD').sum()),'n_test_Apple':int((te.manufacturer=='Apple').sum()),
    'n_test_Qualcomm':int((te.manufacturer=='Qualcomm').sum()),**metric(te[target],pr)})
   if model in ['mean','rf']:
    p=te[['benchmark_row','cpu_identity','cpu_name','manufacturer','release_year_safe_for_chronological_test']].copy()
    p['target']=target;p['model']=model;p['actual']=te[target].values;p['predicted']=pr;p['abs_error']=np.abs(p.actual-p.predicted)
    preds.append(p)
  print('Chronological',target,len(tr),len(te),flush=True)
 pd.DataFrame(rows).to_csv(OUT/'03_Chronological_Holdout_2024_to_2026.csv',index=False)
 if preds:pd.concat(preds).to_csv(OUT/'04_Chronological_Predictions.csv',index=False)
 for target in TARGETS:
  s=pd.DataFrame(rows);s=s[s.target==target]
  if not len(s):continue
  plt.figure(figsize=(6.5,3.8));plt.bar(s.model,s.MAE);plt.ylabel('MAE (lower better)');plt.title('Unseen 2024–2026: '+target.replace('_',' ').title())
  savefig('chronological_'+target+'.png')
 return pd.DataFrame(rows)

def evaluate_lomo(d):
 rows=[];p_all=[]
 for target in TARGETS:
  c=cohort(d,target)
  for manu in ['Intel','AMD','Apple','Qualcomm']:
   te=c[c.manufacturer.eq(manu)];tr=c[~c.manufacturer.eq(manu)]
   if len(te)<8 or len(tr)<60:continue
   cols=FEATURE_SETS['F1_common_hardware'] # avoids overfitting to vendor-specific socket/architecture identifiers
   for model in ['mean','ridge','rf']:
    m=build_pipe(cols,model);m.fit(tr[cols],tr[target]);p=m.predict(te[cols]);s=metric(te[target],p)
    rows.append({'target':target,'held_out_manufacturer':manu,'model':model,'n_train':len(tr),'n_test':len(te),**s})
    if model=='rf':
     q=te[['benchmark_row','cpu_name','manufacturer']].copy();q['target']=target;q['predicted']=p;q['actual']=te[target].values;q['abs_error']=(q.actual-q.predicted).abs();p_all.append(q)
   print('LOMO',target,manu,'n',len(te),flush=True)
 pd.DataFrame(rows).to_csv(OUT/'05_Leave_One_Manufacturer_Out.csv',index=False)
 if p_all:pd.concat(p_all).to_csv(OUT/'06_LOMO_RF_Predictions.csv',index=False)
 z=pd.DataFrame(rows);z=z[z.model=='rf']
 if len(z):
  fig,ax=plt.subplots(figsize=(9,4.7))
  piv=z.pivot(index='held_out_manufacturer',columns='target',values='MAE')
  # plot normalize by median target score to compare separate scales; compute per target in a second table below
  norm=[]
  for _,r in z.iterrows():
   med=float(cohort(d,r['target'])[r['target']].median());norm.append({**r.to_dict(),'nMAE_pct':100*r['MAE']/med})
  pd.DataFrame(norm).to_csv(OUT/'07_LOMO_RF_Normalized_MAE.csv',index=False)
  zz=pd.DataFrame(norm).pivot(index='held_out_manufacturer',columns='target',values='nMAE_pct')
  zz.plot(kind='bar',ax=ax);ax.set_ylabel('MAE / target median score (%)');ax.set_title('Cross-manufacturer transfer: normalized error');ax.legend(fontsize=8);ax.tick_params(axis='x',rotation=0)
  savefig('lomo_normalized_mae.png')
 return pd.DataFrame(rows)

def bootstrap_phase4():
 if not PH4.exists():return pd.DataFrame()
 p=pd.read_csv(PH4)
 rng=np.random.default_rng(2026);out=[]
 for target in TARGETS:
  c=p[p.benchmark==target].copy()
  baseline=c[c.model=='Mean baseline'][['group_cpu','actual','prediction']].rename(columns={'prediction':'baseline_pred'})
  other=c[c.model!='Mean baseline'][['group_cpu','actual','prediction','model']].rename(columns={'prediction':'model_pred'})
  m=other.merge(baseline,on=['group_cpu','actual'])
  if len(m)<12:continue
  err_base=np.abs(m.actual-m.baseline_pred).to_numpy();err_model=np.abs(m.actual-m.model_pred).to_numpy()
  improv=err_base-err_model;n=len(improv)
  ids=rng.integers(0,n,size=(2000,n));means=improv[ids].mean(axis=1)
  ci=np.percentile(means,[2.5,97.5])
  out.append({'target':target,'phase4_selected_model':m.model.iloc[0],'n_paired_test_CPUs':n,
  'MAE_baseline':float(err_base.mean()),'MAE_model':float(err_model.mean()),
  'positive_MAE_improvement':float(improv.mean()),'CI95_lower':float(ci[0]),'CI95_upper':float(ci[1]),
  'bootstrap_probability_improvement_nonpositive':float(np.mean(means<=0)),
  'bootstrap_resamples':2000,
  'note':'Exploratory bootstrap conditional on prior Phase4 held-out split. Benchmark scores not fully verified.'})
 df=pd.DataFrame(out);df.to_csv(OUT/'08_Paired_Bootstrap_Test_Intervals.csv',index=False)
 if len(df):
  fig,ax=plt.subplots(figsize=(8,4.2));y=np.arange(len(df))
  ax.errorbar(df.positive_MAE_improvement,y,xerr=[df.positive_MAE_improvement-df.CI95_lower,df.CI95_upper-df.positive_MAE_improvement],fmt='o',capsize=4)
  ax.axvline(0,linestyle='--',linewidth=1);ax.set_yticks(y,df.target);ax.set_xlabel('MAE improvement vs mean predictor, with 95% bootstrap CI');ax.set_title('Paired uncertainty on prior held-out predictions');savefig('paired_bootstrap_improvement.png')
 return df

def permutation_ph4(d):
 rows=[]
 for target in ['passmark_multi_core','geekbench7_single_core']:
  phase4pred=pd.read_csv(PH4)
  te_ids=phase4pred[(phase4pred.benchmark==target)&(phase4pred.model!='Mean baseline')].group_cpu.unique()
  co=cohort(d,target)
  co['group_cpu']=co.manufacturer+'|'+co.cpu_name.astype(str).str.lower().str.replace('®','',regex=False).str.replace('™','',regex=False).str.replace(r'\s+',' ',regex=True).str.strip()
  tr=co[~co.group_cpu.isin(te_ids)];te=co[co.group_cpu.isin(te_ids)]
  if len(te)<30 or len(tr)<70:continue
  cols=FEATURE_SETS['F3_full_documented_specs']
  model=build_pipe(cols,'rf');model.fit(tr[cols],tr[target])
  importance=permutation_importance(model,te[cols],te[target],n_repeats=10,random_state=42,scoring='neg_mean_absolute_error',n_jobs=1)
  for c,v,sd in zip(cols,importance.importances_mean,importance.importances_std):rows.append({'target':target,'feature':c,'MAE_increase_on_shuffle':float(v),'SD_across_10_shuffles':float(sd),'n_test':len(te)})
 df=pd.DataFrame(rows)
 if len(df):
  df.to_csv(OUT/'09_Permutation_Importance_Posthoc.csv',index=False)
  for target in df.target.unique():
   s=df[df.target==target].nlargest(12,'MAE_increase_on_shuffle').sort_values('MAE_increase_on_shuffle')
   plt.figure(figsize=(8,5));plt.barh(s.feature,s.MAE_increase_on_shuffle,xerr=s.SD_across_10_shuffles)
   plt.xlabel('Increase in held-out MAE when feature shuffled');plt.title('Post-hoc importance: '+target.replace('_',' '));savefig('permutation_'+target+'.png')
 return df

def profile_data(d):
 out=[]
 for target in ALL_TARGETS:
  c=cohort(d,target);src=target+'__source_class'
  for manu,grp in c.groupby('manufacturer'):
   out.append({'target':target,'manufacturer':manu,'n_positive_scores':len(grp),'n_missing_years':int(grp.release_year.isna().sum()),
       'n_post_2023':int((grp.release_year>=2024).sum()),
       'n_ambiguous_source_or_general_chart':int(grp[src].isin(['listing_or_chart','no_url']).sum()),
       'n_nonempty_core':int(grp.cores.notna().sum()),'n_nonempty_L2':int(grp.l2_cache_mb.notna().sum())})
 pd.DataFrame(out).to_csv(OUT/'10_Data_Coverage_By_Manufacturer_And_Benchmark.csv',index=False)
 y=[]
 for target in TARGETS:
  c=cohort(d,target)
  for b,grp in c.groupby(pd.cut(c.release_year,bins=[1990,2009,2014,2019,2023,2026],labels=['<=2009','2010–14','2015–19','2020–23','2024–26'])):
   if len(grp):y.append({'target':target,'release_period':str(b),'n_CPUs':len(grp)})
 pd.DataFrame(y).to_csv(OUT/'11_Time_Coverage.csv',index=False)

def error_exemplars():
 fp=OUT/'04_Chronological_Predictions.csv'
 if fp.exists():
  a=pd.read_csv(fp);a=a[a.model=='rf'].sort_values('abs_error',ascending=False)
  a.groupby('target').head(10).to_csv(OUT/'12_Largest_Chronological_Prediction_Errors.csv',index=False)

if __name__=='__main__':
 print('Phase5 start',flush=True);d=load()
 profile_data(d)
 ab,summary=evaluate_ablation(d)
 chrono=evaluate_chrono(d)
 lomo=evaluate_lomo(d)
 boot=bootstrap_phase4()
 pi=permutation_ph4(d)
 error_exemplars()
 manifest={'dataset_rows':len(d),'original_score_values':int(sum((pd.to_numeric(d[x],errors='coerce')>0).sum() for x in ALL_TARGETS)),
  'targets':TARGETS,'feature_sets':FEATURE_SETS,'random_seed':SEED,'group_k_fold':3,'n_bootstrap_resamples':2000,
  'source_verified_numeric_scores_in_previous_audit':5,
  'independent_online_verification_complete':False,
  'model_performance_status':'PROVISIONAL: many benchmark values from general listings or unverified import',
  'phase4_test_reuse_disclosure':'Phase 4 held-out test sets were already inspected in Phase 4; bootstrap and permutation diagnostics are post hoc, not new untouched tests.',
  'data_hash_sha256':hashlib.sha256(DATA.read_bytes()).hexdigest(),
  'methods':'paired bootstrap on Phase4 predictions; GroupKFold RF feature ablation; chronological <=2023 vs 2024-26; manufacturer holdout; permutation importance'}
 (OUT/'00_Experiment_Manifest.json').write_text(json.dumps(manifest,indent=2))
 print('FINAL SUMMARY:')
 print(summary[summary.feature_set.eq('F3_full_documented_specs')][['target','MAE_mean','R2_mean']].to_string(index=False))
 print('CHRONOLOGICAL:')
 print(chrono[['target','model','n_test','MAE','R2']].to_string(index=False))
 print('LOMO:')
 print(lomo[lomo.model=='rf'][['target','held_out_manufacturer','n_test','R2']].to_string(index=False))
 print('FINISHED PHASE5',flush=True)

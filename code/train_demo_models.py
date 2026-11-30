"""Fit DISPLAY-ONLY demo models to all available records. NEVER use these fitted scores for evaluation."""
import json,hashlib
from pathlib import Path
import joblib
from evaluate_prediction_models import load,cohort,FEATURE_SETS,build_pipe
R=Path(__file__).resolve().parents[1]
modeldir=R/'demo';modeldir.mkdir(exist_ok=True)
d=load();fields=FEATURE_SETS['F3_full_documented_specs']
summary=[]
for t in ['passmark_multi_core','geekbench7_single_core']:
 c=cohort(d,t);pipe=build_pipe(fields,'rf');pipe.fit(c[fields],c[t]);fn=f'{t}_IN_SAMPLE_DEMO_ONLY.joblib';joblib.dump(pipe,modeldir/fn,compress=3)
 summary.append({'target':t,'training_rows':len(c),'model':fn,'warning':'This is a final in-sample demo model. Not a separate held-out evaluation. Most numeric targets are not independently web-verified.'})
(modeldir/'DEMO_MODEL_CARD.json').write_text(json.dumps(summary,indent=2))
print(summary)

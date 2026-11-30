from pathlib import Path
import argparse
import pandas as pd
import joblib

ROOT=Path(__file__).resolve().parent
COLUMNS=['release_year','cores','threads','base_clock_ghz','max_boost_ghz','l1_cache_mb','l2_cache_mb','l3_cache_mb','performance_cores','efficiency_cores','tdp_w','manufacturer','isa_family','cpu_family','architecture','socket','process_technology']
parser=argparse.ArgumentParser(description='Neural Nexus Team 16 CPU model demo')
parser.add_argument('--manufacturer',default='AMD',choices=['Intel','AMD','Apple','Qualcomm'])
parser.add_argument('--year',default=2024,type=int)
parser.add_argument('--cores',default=8,type=int)
parser.add_argument('--threads',default=16,type=int)
parser.add_argument('--base',default=3.5,type=float)
parser.add_argument('--boost',default=5.0,type=float)
parser.add_argument('--l2',default=8,type=float)
parser.add_argument('--l3',default=32,type=float)
parser.add_argument('--isa',default='x86-64')
args=parser.parse_args()
row=dict.fromkeys(COLUMNS,None)
row.update(manufacturer=args.manufacturer,release_year=args.year,cores=args.cores,threads=args.threads,base_clock_ghz=args.base,max_boost_ghz=args.boost,l2_cache_mb=args.l2,l3_cache_mb=args.l3,isa_family=args.isa)
frame=pd.DataFrame([row])
for c in ['manufacturer','isa_family','cpu_family','architecture','socket','process_technology']:
    frame[c]=frame[c].fillna('Unknown')
print('Neural Nexus | Team 16 - CPU Prediction Demonstration')
for name,file in [('PassMark multi-core','PassMark_Multi_Core_Demo_Model.joblib'),('Geekbench 7 single-core','Geekbench7_Single_Core_Demo_Model.joblib')]:
    model=joblib.load(ROOT/'demo'/file)
    print(name,':',round(float(model.predict(frame)[0])))
print('Estimates only: these are not measured benchmark scores or independent test results.')

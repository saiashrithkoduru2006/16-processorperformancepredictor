"""Final structural checks for the packaged project."""
import json, zipfile
from pathlib import Path
import pandas as pd, nbformat
from pptx import Presentation
from pypdf import PdfReader
R=Path(__file__).resolve().parents[1]
need=[
'report/01_Research_Paper.pdf','report/01_Research_Paper.docx',
'report/03_Research_Proposal.pdf','report/02_Visualization_Appendix.pdf',
'notebooks/01_Data_Exploration_and_Visualizations.ipynb','notebooks/02_Model_Comparison_and_Experiments.ipynb','notebooks/03_Processor_Evolution_and_Forecasts.ipynb',
'presentation/01_Project_Presentation.pptx','presentation/01_Project_Presentation.pdf','presentation/02_Viva_Question_Guide.pdf',
'data/CPU_Benchmark_Observations.csv','audit/02_CPU_Specification_Crosschecks_120.csv',
'code/create_data_visualizations.py','code/evaluate_prediction_models.py','code/analyze_processor_evolution.py']
for n in need:assert (R/n).exists() and (R/n).stat().st_size>1000,n
assert len(Presentation(R/'presentation/01_Project_Presentation.pptx').slides)==20
assert len(PdfReader(str(R/'report/01_Research_Paper.pdf')).pages)>=12
assert len(PdfReader(str(R/'report/02_Visualization_Appendix.pdf')).pages)>=12
assert len([p for p in (R/'figures').glob('*.png') if p.name[:2].isdigit() and 1<=int(p.name[:2])<=24]) >= 24
for nbfile in (R/'notebooks').glob('*.ipynb'):
 n=nbformat.read(nbfile,as_version=4)
 assert sum(out.get('output_type')=='error' for cell in n.cells if cell.cell_type=='code' for out in cell.get('outputs',[]))==0,nbfile
score=pd.read_csv(R/'data/CPU_Cleaned_Modeling_Data.csv',low_memory=False)
cols=['passmark_single_thread','passmark_multi_core','geekbench7_single_core','geekbench7_multi_core','cinebench_2026_multi','cinebench_2024_multi','cinebench_r23_multi']
assert len(score)==1340
assert sum((pd.to_numeric(score[c],errors='coerce')>0).sum() for c in cols)==4380
assert len(pd.read_csv(R/'audit/02_CPU_Specification_Crosschecks_120.csv'))==120
m=json.loads((R/'results/26_Visual_Story_Metrics.json').read_text())
assert len(m['figures'])==24
assert 4400<m['m7_illustrative_center']<4550
print('VALIDATED report, figures, notebooks, slides, source counts, audit sheet; 0 notebook execution errors')

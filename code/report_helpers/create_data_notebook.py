from pathlib import Path
import nbformat,json,re
from nbclient import NotebookClient
R=Path(__file__).resolve().parents[2]
source=(R/'code/create_data_visualizations.py').read_text()
metrics=json.loads((R/'results/26_Visual_Story_Metrics.json').read_text())
chunks=re.split(r'(?=^# STEP \d+ - )',source,flags=re.M)
blocks=[x for x in chunks if x.startswith('# STEP')]
# Source has a header docstring and STEP 1 includes code imports.
md={
1:('Our final data files','We use the frozen uploaded CSVs. The earlier Phase 5 CSVs are the results from the executed training scripts. We do not guess or fill any missing benchmark scores. A zero score is treated as unavailable, not a real performance score. [What we learn] The results below only describe the rows represented in the dataset.'),
2:('What is actually in the dataset?','Before modelling, we check which years, brands, benchmarks and hardware specifications have evidence. If these are unbalanced, even an impressive accuracy number may be misleading.'),
3:('How processor scores have changed','The charts use the 75th percentile of sampled 4–16 core desktop CPUs. This is useful for understanding trends, but it is not a controlled experiment where the exact same CPU is tested every year. We also show the longer 2005–2026 coverage as historical context.'),
4:('What specifications matter?','We expect more cores to be associated with higher multi-core scores, but that is not a causal proof. A ratio of two PassMark scores is a simple descriptive scaling proxy, never true parallel efficiency or watts consumed.'),
5:('Do the models work on newer processors?','This is the central result. We compare three-fold CPU-grouped validation with a 2024–2026 test set trained only on earlier years. Negative R² is possible: it means a model is worse than predicting the average score of those held-out CPUs.'),
6:('Does the evidence survive harder tests?','We compare one-year trend forecasts against simply repeating the previous year. We also show earlier holdout bootstrap intervals and permutation importance. These are post-hoc tests, not newly untouched data.'),
7:('Apple M-series and an M7 what-if','The base M1–M6 values come from our compiled dataset (not a full independent numeric-score audit). Apple announced M5 in 2025 and M6 in 2026. For M7, we apply a very simple median of the last three generation-to-generation gains. This is NOT an official prediction or a leak.'),
8:('Can we say anything about processors in 10–20 years?','Only conditional scenarios are justified. We assume three possible annual growth rates and calculate how different the numbers become. No architecture, workload, manufacturing process, software, or economic factors are forecasted.'),
9:('Summary of what was actually measured','This is our research checklist: count source quality, preserve missing values, separate benchmark scales, and say what the experiments support. The numbers are provisional because most benchmark entries are from compiled sources.')
}
outputs={
2:['01_year_coverage.png','02_scores_by_benchmark.png','03_vendor_coverage_heatmap.png','04_missing_hardware_heatmap.png','05_source_verification_gap.png'],
3:['06_single_core_evolution.png','07_multi_core_evolution.png','08_2019_2025_cohort_gain.png','09_early_to_current.png'],
4:['10_cores_vs_multicore.png','11_boost_vs_single.png','12_scaling_proxy.png'],
5:['13_feature_set_r2.png','14_cv_vs_future_r2.png','15_future_normalized_mae.png','16_cross_architecture_transfer.png','17_new_cpu_scatter_passmark.png','18_new_cpu_scatter_geekbench.png'],
6:['19_forecast_backtest_comparison.png','20_bootstrap_intervals.png','21_permutation_importance.png'],
7:['22_apple_m1_m7.png','23_apple_core_count_conflicts.png'],
8:['24_long_horizon_what_if.png']}
nb=nbformat.v4.new_notebook()
nb.metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}}
nb.cells.append(nbformat.v4.new_markdown_cell('''# CPU Performance Research — Data Story & Results\n**CS5113 | Essentials of Data Science**  
**Team:** SE24UMCS003, SE24UMCS047, SE24UMCS058, SE24UMCS098\n\n**Research question:** Can processor specifications predict CPU benchmark performance outside the training generation and manufacturer?  
\nWe follow the instructor's pipeline: **data sources → cleaning → statistics → baselines → experiments → results → limitations**.\n\n> Important: the uploaded dataset is a compiled source, not 1,340 independently scraped CPUs. Figures and scores remain provisional pending CPU-specific source verification. This notebook runs from the extracted project directory.\n\n### What each plot includes\nEvery section asks a specific question, shows the relevant evidence and says what we can (or cannot) conclude. This notebook draws figures from frozen data and the separately executed model experiments. Model code is in `code/evaluate_prediction_models.py` and `notebooks/02_Model_Comparison_and_Experiments.ipynb`.'''))
for i,block in enumerate(blocks,1):
 title,exp=md[i]
 nb.cells.append(nbformat.v4.new_markdown_cell(f'## {i}. {title}\n\n{exp}'))
 if i==1:
  block=block.replace("ROOT=Path(__file__).resolve().parents[1]","ROOT=Path.cwd()\nif not (ROOT/'data'/'CPU_Master_Specifications_2026.csv').exists(): ROOT=ROOT.parent")
 nb.cells.append(nbformat.v4.new_code_cell(block))
 if i in outputs:
  images=outputs[i]
  for j in range(0,len(images),3):
   temp=images[j:j+3]
   code='from IPython.display import display, Image\n'
   for fn in temp:code+=f'display(Image(filename=str(FIG/"{fn}"), width=730))\n'
   nb.cells.append(nbformat.v4.new_code_cell(code))
 if i==5:nb.cells.append(nbformat.v4.new_markdown_cell('''**Interpretation to discuss in the viva:** The dramatic fall from ordinary validation to the 2024–2026 cohort is the main reason for doing this project. We should **not** say that 0.95 R² means 95% correct. R² is a coefficient of determination, not a percentage accuracy. Both populations differ, and the release-year metadata require continued checking.'''))
 if i==7:nb.cells.append(nbformat.v4.new_markdown_cell(f'''**Apple M7 example:** M6 compiled single-core score = **4,005**. The last three observed generation-to-generation gains imply a median gain of **{metrics['m7_growth_assumption_pct']:.2f}%**. Applying that same rate once gives about **{metrics['m7_illustrative_center']:,.0f} points**, with **{metrics['m7_illustrative_min_recent_gains']:,.0f}–{metrics['m7_illustrative_max_recent_gains']:,.0f}** as a *sensitivity range from the smallest and largest recent gains*. This is not a confidence interval, and the assumed M7 generation has not been observed.'''))
 if i==8:nb.cells.append(nbformat.v4.new_markdown_cell('''**Viva caution:** A 20-year calculation depends on guessed growth rates. It is a sensitivity exercise, **not a prediction of 2046 chips**. Never call the scenario band a confidence interval. The model is not making assumptions about new ISA designs, fabrication costs, memory bottlenecks or software changes.'''))
nb.cells.append(nbformat.v4.new_markdown_cell('''## Final takeaways and remaining work\n1. There are 4,380 usable positive benchmark cells, but not 4,380 independently verified measurements.\n2. Hardware specifications are predictive within similar data, while cross-generation and cross-vendor performance is harder.\n3. We only make historical **cohort** comparisons, not controlled same-CPU percentage improvements.\n4. M7 and long-range values are transparent conditional illustrations, not verified future chip predictions.\n5. The 120 AMD specification comparisons are separate-file checks, **not 120 independently verified benchmark scores**. The verification queue and source log are included for human review.\n\n**Reproducibility:** run `python code/evaluate_prediction_models.py` and `python code/analyze_processor_evolution.py` from the project root to re-create model and trend CSVs, then execute this notebook. Original dataset inputs are frozen in `data/`.'''))
p=R/'notebooks/01_Data_Exploration_and_Visualizations.ipynb'
nbformat.write(nb,p)
client=NotebookClient(nb,timeout=180,kernel_name='python3',resources={'metadata':{'path':str(R)}})
client.execute()
nbformat.write(nb,p)
print('notebook:',p,'cells',len(nb.cells),'execution-errors',sum('error'==a.output_type for c in nb.cells if c.cell_type=='code' for a in c.get('outputs',[])))

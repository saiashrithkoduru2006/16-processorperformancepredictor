from pathlib import Path
import json, pandas as pd, math
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_BREAK
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[2]; FIG=ROOT/'figures';OUT=ROOT/'report';OUT.mkdir(exist_ok=True)
metrics=json.loads((ROOT/'results/26_Visual_Story_Metrics.json').read_text())
abl=pd.read_csv(ROOT/'results/02_Grouped_CV_Ablation_Summary.csv')
chrn=pd.read_csv(ROOT/'results/03_Chronological_Holdout_2024_to_2026.csv')
lomo=pd.read_csv(ROOT/'results/05_Leave_One_Manufacturer_Out.csv')
growth=pd.read_csv(ROOT/'results/14_2019_2025_Observed_Performance_Growth.csv')
bt=pd.read_csv(ROOT/'results/18_Forecast_Selection_And_2026_Diagnostics.csv')
BLUE=RGBColor(29,64,100);GRAY=RGBColor(84,93,105)
doc=Document();s=doc.sections[0];s.top_margin=Inches(.75);s.bottom_margin=Inches(.7);s.left_margin=Inches(.86);s.right_margin=Inches(.86)
styles=doc.styles
styles['Normal'].font.name='Calibri';styles['Normal'].font.size=Pt(10.2)
styles['Normal'].paragraph_format.space_after=Pt(6)
for k,sz in [('Title',21),('Heading 1',15),('Heading 2',12),('Heading 3',10.5)]:
 st=styles[k];st.font.name='Calibri';st.font.size=Pt(sz);st.font.bold=True;st.font.color.rgb=BLUE
 st.paragraph_format.space_before=Pt(11 if k!='Title' else 0);st.paragraph_format.space_after=Pt(5)
styles['Caption'].font.size=Pt(8.5);styles['Caption'].font.italic=True;styles['Caption'].font.color.rgb=GRAY
# header/footer
h=s.header.paragraphs[0];h.alignment=WD_ALIGN_PARAGRAPH.RIGHT;h.add_run('CS5113  •  CPU performance research  •  November 2026').font.size=Pt(8)
f=s.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.CENTER
f.add_run('Mahindra University | Team project | Page ').font.size=Pt(8)
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');f._p.append(fld)
def p(text='',strong=False):
 q=doc.add_paragraph();run=q.add_run(text);run.bold=strong
 return q
def title(text):doc.add_heading(text,level=1)
def sub(text):doc.add_heading(text,level=2)
def bullet(text):doc.add_paragraph(text,style='List Bullet')
def table(headers,rows,widths=None):
 t=doc.add_table(rows=1, cols=len(headers));t.style='Light Shading Accent 1';t.alignment=WD_TABLE_ALIGNMENT.CENTER
 for i,h in enumerate(headers):t.rows[0].cells[i].text=str(h)
 for row in rows:
  cells=t.add_row().cells
  for i,v in enumerate(row):cells[i].text=str(v)
 for r in t.rows:
  for c in r.cells:
   c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   for pp in c.paragraphs:
    pp.paragraph_format.space_after=Pt(1)
    for run in pp.runs:run.font.size=Pt(8.4)
 doc.add_paragraph('')
fig_n=0
def fig(file,caption,conclusion='',width=5.8):
 global fig_n
 fig_n+=1
 q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER
 q.add_run().add_picture(str(FIG/file),width=Inches(width))
 c=doc.add_paragraph(style='Caption');c.alignment=WD_ALIGN_PARAGRAPH.CENTER;c.add_run(f'Figure {fig_n}. {caption}')
 if conclusion:p('What we noticed: '+conclusion)
def section_break():doc.add_page_break()
# COVER
for i in range(2):p('')
q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.add_run('ESSENTIALS OF DATA SCIENCE | CS5113').bold=True
q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=q.add_run('Beyond Random Splits: How Reliable Is CPU Performance Prediction Across Generations and Architectures?');r.bold=True;r.font.color.rgb=BLUE;r.font.size=Pt(22)
q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.add_run('Final course project report • Academic year 2026').font.size=Pt(11)
p('')
q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.add_run('Team members\nSE24UMCS003  |  SE24UMCS047  |  SE24UMCS058  |  SE24UMCS098')
q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.add_run('Mahindra University, Hyderabad')
p('')
p('Our main question is not just whether an ML model gives a high score. We wanted to know whether it still works on CPUs from a later generation or a different manufacturer. We also studied changes in the collected processor data from 2005 to 2026 and tested what can, and cannot, reasonably be projected into the future.')
p('Data version: revised benchmark file with 1,340 CPU rows, frozen as of this project package. Results are provisional because many imported benchmark values do not have individually verified CPU-specific source pages.')
section_break()
# ABSTRACT
title('Abstract')
p('We studied CPU benchmark prediction using hardware specifications and a compiled Intel, AMD, Apple and Qualcomm dataset. The full manufacturer catalog had 4,717 processors; after integrating benchmark sources, 1,340 CPU rows contained 4,380 positive values across seven benchmark types. We compared a mean baseline, Ridge Regression and Random Forest, plus feature ablations. We also tested prediction on 2024–2026 releases after training on earlier processors and held out manufacturers one at a time. On grouped validation, Random Forest achieved R² of 0.957 on Geekbench 7 single-core, but it fell to −0.160 on the newer-generation set. This was the main finding: a strong within-dataset fit is not proof that future processors can be predicted accurately. We also analyzed sampled 2005–2026 hardware trends, a comparable 2019–2025 desktop cohort, forecasting backtests and simple, explicitly hypothetical Apple M7 and 10–20-year scenarios. The work includes a source and uncertainty audit; most benchmark values still require CPU-specific checking, and long-horizon forecasts are only sensitivity calculations.')
p('Keywords: CPU benchmarks, processor generations, regression, generalization, feature ablation, cross-architecture, trend analysis.')
title('1. Introduction and research problem')
p('A processor is often described by its number of cores, clock frequencies, cache and architecture. Those numbers sound comparable across CPUs, but real benchmark performance is affected by workload, microarchitecture, memory, software, cooling and other details. We wanted to check how far simple specification-based prediction can go, instead of assuming that a higher boost clock or more cores always means a faster processor.')
p('We started from semiconductor/CPU-performance research. During data collection, our work changed from an Intel–AMD desktop comparison into a four-manufacturer study because Apple and Qualcomm data gave us a chance to test whether a model transfers between x86 and ARM-based processors. We retained the simpler Intel/AMD desktop subset for historical comparisons, since those are not meaningfully interchangeable with all laptop and SoC products.')
sub('Questions we set out to answer')
for q in ['RQ1. What performance changes are visible in our collected CPU cohorts between 2005 and 2026?','RQ2. How much do added hardware specifications improve benchmark prediction over basic features or a mean baseline?','RQ3. Do models generalize to 2024–2026 CPUs and to manufacturers excluded from their training set?','RQ4. What do one-year forecasting backtests support, and what remains speculative about Apple M7 or 10–20-year future performance?']:bullet(q)
p('Why this matters: these comparisons help distinguish a useful technical estimate from an impressive-looking number that works only within the original dataset.')
title('2. Prior related work and research gap')
p('Our principal reference is Wang, Lee, Wei and Brooks (2019), “Predicting New Workload or CPU Performance by Analyzing Public Datasets,” ACM Transactions on Architecture and Code Optimization, DOI: 10.1145/3284127. That paper investigated prediction of CPU/workload performance using processor and benchmark information, including datasets such as Geekbench 3 and SPEC CPU2006. It is not a direct experiment on Geekbench 7 or modern Apple M-series devices.')
p('We adapted the general idea to explainable student-scale models and more recent publicly compiled CPU records. The main research difference is evaluation rather than just maximum random-split accuracy: grouped validation, an explicit newer-generation holdout, leave-one-manufacturer-out tests, and feature ablation. We also report weak and negative results instead of hiding them.')
p('Our work is not a faithful full reproduction of the 2019 experiments. We use different benchmark versions, CPU populations, feature availability and time periods. We do not claim to have developed a new processor architecture or a new ML algorithm.')
# DATA
title('3. Dataset: collection, sources and limitations')
p('We began with historical CPU specification files, then added newer AMD specifications, an Intel processor archive and a benchmark CSV. After combining the sources into a master and doing name matching, release-year decisions and missing-value checks, our revised benchmark dataset contained 1,340 CPU rows from Intel (712), AMD (583), Apple (30) and Qualcomm (15). The separate full specification master contains 4,717 rows. The source log contains 3,746 additional recorded field entries. This is a compiled and enriched dataset, not 1,340 CPUs scraped afresh by our team.')
table(['Data item','Count','What it means'],[['Full specification master','4,717','May include CPUs without any benchmark'],['Enriched benchmark rows','1,340','Rows with one or more imported scores'],['Usable positive score entries','4,380','Across seven different scales; not 4,380 CPUs'],['Source-log additions','3,746','Provenance entries, mostly pending exact-score checking'],['AMD second-file cross-checks','120','Core/thread/date comparisons, not live benchmark audit']])
fig('01_year_coverage.png','CPU rows by recorded release year and manufacturer.','The 2005–2009 records are present, but samples in some single years are small.')
fig('02_scores_by_benchmark.png','Seven target variables and their available positive measurements.','PassMark provides substantially more labelled rows than the other benchmark types.')
sub('Source journey, challenges and pivots')
for item in [
 'Initially: searched for accessible CPU specifications and identified the limitations of directly obtaining a consistent manufacturer dataset.',
 'Collected: historical CPU specifications, AMD CSV, Intel archive, public benchmark sources and the revised added-values log.',
 'Challenge: name aliases, cooler-bundle variants, inconsistent launch-year formats and missing L1/L2 information. We used controlled name matching and kept exceptions in review tables.',
 'Challenge: benchmark pages often provided general chart links. The source log preserves the claimed origin, but it does not independently establish every numerical value.',
 'Pivot: expanded from Intel/AMD-only desktop processors to four manufacturers for transfer tests; retained a narrower comparable desktop cohort for trends.',
 'Pivot: separated seven benchmark targets instead of mixing values from different scoring systems or inventing missing labels.']:
 bullet(item)
fig('03_vendor_coverage_heatmap.png','Relative benchmark availability by manufacturer.','The Apple/Qualcomm sample sizes are a serious limitation for strong generalization claims.')
fig('04_missing_hardware_heatmap.png','Missing specifications by manufacturer.','We did not replace missing hardware measurements with zero. Training-only median imputation was used in the modelling pipeline.')
sub('Original-data rule and verification honesty')
p('The instructor asks us to discover and collect data rather than rely only on downloads and also suggests 100–500 manual annotations. We retained the collection/retrieval record, a 120-row AMD second-file specification cross-check and a manual verification queue. However, second-file comparisons do not prove 120 individually checked public benchmark results. Five earlier numeric values were checked separately. We additionally read eight model-level values on Geekbench’s public Mac chart on 30 November 2026 and recorded a comparison log; some differed from the compiled values by 1–4 points as the dynamic averages changed. These chart checks are not proof of the original raw submissions or 100 manually annotated benchmark records. Most individual scores remain provisional. Before claiming comprehensive manual annotation or externally verified measurements, the team must manually inspect and sign the prepared review sheet.')
fig('23_apple_core_count_conflicts.png','A name-to-core-count consistency check in Apple rows.','Six rows need manual review; we do not silently claim their architectural specifications are correct.')
# METHODOLOGY
title('4. Methodology and experimental controls')
p('Our input features are manufacturer, release year, core count, thread count, advertised base/boost clocks, selected caches, core-type fields, TDP/base-power metadata and documented architecture descriptors when available. The outputs are *separate* scores for PassMark single-thread, PassMark multi-core, Geekbench 7 single-core, Geekbench 7 multi-core, and the three Cinebench multi-core tests. We do not place any benchmark score inside the input features for another benchmark target. That would make the prediction deceptively easy.')
sub('Models and the reason for each')
table(['Model','Reason to use it'],[['Mean baseline','Checks that ML does better than a trivial constant prediction'],['Ridge Regression','Simple, regularized linear model; a good reference for interpreting difficulties'],['Random Forest','Learns nonlinear feature interactions without a large neural network']])
p('Features were cleaned using numeric plausibility checks, training-fold median imputation and categorical one-hot encoding. Each model pipeline was fitted separately on its training split. CPUs were grouped by normalized CPU identity so the same identity could not appear on both sides of a grouped split. This does not eliminate every near-duplicate alias; the data-quality audit still matters.')
p('Metrics were MAE = mean(|actual − prediction|), RMSE = sqrt(mean((actual − prediction)²)), and R² = 1 − SSE/SST. Lower MAE/RMSE is better. R² can be negative, especially for a shifted test population. We never interpret R² as classification accuracy.')
sub('Five experiment families')
for item in [
 'E1 — Grouped three-fold evaluation: compare the mean predictor with models using hardware specifications.',
 'E2 — Feature ablation: F0 year/manufacturer; F1 basic hardware; F2 add cache/core types; F3 full documented features. Test whether new features help.',
 'E3 — Future-generation stress test: train through 2023; evaluate 2024–2026. No later test samples used to train the model.',
 'E4 — Manufacturer holdout: train on three manufacturers, test the fourth, and report the actual test group size.',
 'E5 — Post-hoc errors and uncertainty: prediction plots, permutation importance and 2,000-resample paired bootstrap on the previously examined Phase 4 holdout. Do not treat reused test data as a fresh prospective validation.']:
 bullet(item)
p('We made one extra study of annual CPU performance cohorts and Apple M-series. Those are descriptive and forecasting-sensitivity exercises, not additional independently verified hardware experiments.')
fig('10_cores_vs_multicore.png','Core count versus PassMark multi-core score.','The pattern is strong but cannot establish that cores alone caused every performance gain.')
fig('11_boost_vs_single.png','Boost clocks versus single-thread scores.','Cross-architecture performance is not determined by advertised GHz alone.')
# RESULTS
title('5. Experiments and results')
sub('5.1 Grouped cross-validation and ablation')
rows=[]
for t,label in zip(['passmark_single_thread','passmark_multi_core','geekbench7_single_core','geekbench7_multi_core'],['PassMark single','PassMark multi','GB7 single','GB7 multi']):
 a=abl[(abl.target==t)&(abl.feature_set=='F3_full_documented_specs')].iloc[0]
 b=abl[(abl.target==t)&(abl.feature_set=='Mean baseline')].iloc[0]
 rows.append([label,f'{a.MAE_mean:,.0f}',f'{a.R2_mean:.3f}',f'{b.MAE_mean:,.0f}'])
table(['Target','RF full MAE','RF grouped R²','Mean baseline MAE'],rows)
fig('13_feature_set_r2.png','Grouped three-fold R² with different feature sets.','The extra documented features help, but most gain comes from basic specifications rather than sophisticated feature lists.')
sub('5.2 The difficult test: newer processor generations')
rows=[]
for t,label in zip(['passmark_single_thread','passmark_multi_core','geekbench7_single_core','geekbench7_multi_core'],['PassMark single','PassMark multi','GB7 single','GB7 multi']):
 a=chrn[(chrn.target==t)&(chrn.model=='rf')].iloc[0]
 rows.append([label,int(a.n_train),int(a.n_test),f'{a.MAE:,.0f}',f'{a.R2:.3f}'])
table(['Target','Train CPUs','Newer test CPUs','MAE','Test R²'],rows)
fig('14_cv_vs_future_r2.png','Grouped validation versus an unseen 2024–2026 generation test.','The gap is the main lesson: strong within-dataset scores did not guarantee reliable next-generation prediction.')
fig('17_new_cpu_scatter_passmark.png','Actual-versus-predicted PassMark multi-core on the newer-generation test.','Large deviations should be investigated against CPU architecture changes and source quality.')
fig('18_new_cpu_scatter_geekbench.png','Actual-versus-predicted GB7 single-core on the newer-generation test.','The GB7 single-core Random Forest had negative R² on the newer cohort, even though grouped validation was strong.')
sub('5.3 Manufacturer transfer')
rows=[]
for vendor in ['Intel','AMD','Apple','Qualcomm']:
 a=lomo[(lomo.target=='geekbench7_single_core')&(lomo.held_out_manufacturer==vendor)&(lomo.model=='rf')].iloc[0]
 rows.append([vendor,int(a.n_test),f'{a.MAE:,.0f}',f'{a.R2:.2f}'])
table(['Held-out manufacturer','Test CPUs','GB7 single MAE','R²'],rows)
fig('16_cross_architecture_transfer.png','Leave-one-manufacturer-out prediction results.','Apple and Qualcomm test samples are small; negative R² is a warning about both distribution shift and data coverage.')
sub('5.4 Uncertainty, residuals and importance')
fig('19_forecast_backtest_comparison.png','One-year rolling-origin forecasting errors for two simple approaches.','A simple persistence forecast sometimes beats extrapolating a trend. We keep it as a serious baseline.')
fig('20_bootstrap_intervals.png','Paired MAE improvements with 2,000 bootstrap resamples on the prior Phase 4 split.','Intervals summarize sampling variability conditional on that reused holdout; they do not verify scores or replace prospective tests.')
fig('21_permutation_importance.png','Post-hoc predictive feature importance for PassMark multi-core.','Shuffling a variable may increase model error; this does not prove causal hardware impact.')
# EVOLUTION
title('6. Processor evolution: what can we learn from 2005–2026?')
p('Our earliest recorded launch year is 2005, so we do not claim to have measured the whole early 2000s. The first graph gives broad historical context; later we narrow the comparison to Intel/AMD 4–16-core desktop processors with sufficient data. Every year samples different models. We therefore describe changes in the observed *cohort*, not a fixed processor becoming faster after release.')
fig('09_early_to_current.png','Median benchmark scores in broad release-year bins, 2005–2026.','The rise is descriptive; product-mix and coverage changes mean it is not a causal estimate of transistor scaling.')
fig('06_single_core_evolution.png','Single-thread annual 75th-percentile scores in a constrained desktop cohort.','Single-thread performance generally rises, with variations across years and vendors.')
fig('07_multi_core_evolution.png','Multi-core annual 75th-percentile scores in that same type of cohort.','The multi-core outcome is influenced by changes in core counts as well as per-core technology.')
sub('2019 to 2025 observed cohort differences')
rows=[]
for _,r in growth.iterrows():
 rows.append([r.manufacturer,'Single' if 'single' in r.target else 'Multi',f'{r.change_2019_2025_pct:+.1f}%',f'{r.observed_CAGR_pct:.1f}%',f'{int(r.cpu_models_2019)} / {int(r.cpu_models_2025)}'])
table(['Maker','Benchmark','Observed P75 change','Equivalent CAGR','2019 / 2025 sample size'],rows)
p('The CAGR column is only a mathematical equivalent of the observed six-year cohort change. It is not a measured annual improvement rate for all CPUs in the market.')
fig('08_2019_2025_cohort_gain.png','Changes between two sampled release-year cohorts.','The 2025 samples are comparatively small, which makes extrapolation uncertain.')
sub('A useful but limited multicore scaling proxy')
fig('12_scaling_proxy.png','PassMark multi-core/single-thread ratio versus core count.','This is not energy efficiency, Amdahl-law speedup or speedup under controlled identical workloads.')
# FUTURE
title('7. Forward-looking analysis: the line between a forecast and a guess')
sub('7.1 Apple M1–M6 and an illustrative M7')
p('Our compiled base Apple M-series Geekbench 7 single-core values are M1: 2,191; M2: 2,402; M3: 2,752; M4: 3,278; M5: 3,580; M6: 4,005. For a simple M7 classroom scenario, we use the median of the M3→M4, M4→M5 and M5→M6 relative gains (11.87%), applied once to M6. The resulting value is about 4,480 points. The smallest and largest of those recent gains would give about 4,374–4,770 points. This is a sensitivity range, not a confidence interval or an official M7 forecast. The source scores need CPU-specific verification.')
p('Apple publicly announced M5 in October 2025 and M6 in August 2026. We have not treated any rumored M7 feature, benchmark or launch date as verified. The scenario uses 2027 solely as a convenient future label, not a confirmed release schedule.')
fig('22_apple_m1_m7.png','Base Apple M-series compiled single-core scores and a hypothetical M7 scenario.','The M7 marker is a deliberately simple what-if, not a measured future CPU.')
sub('7.2 Why a 10–20 year projection is very uncertain')
p('For 2036, 2041 and 2046, we show what happens if a 2026 baseline grows at an assumed constant rate of 2%, 5% or 8% every year. This is a teaching exercise about compound growth and sensitivity to assumptions. We do not claim those rates were measured, nor that benchmark scales, manufacturing processes, architectures or workloads will stay unchanged.')
fig('24_long_horizon_what_if.png','Conditional 2%, 5% and 8% annual growth scenarios from the 2026 baseline.','The spread increases rapidly at longer horizons: that is why a 20-year number should not be presented as a reliable processor prediction.')
sub('7.3 What the rolling backtest taught us')
rows=[]
for _,r in bt.iterrows():
 rows.append([r.manufacturer,'Single' if 'single' in r.target else 'Multi',r.chosen_method,f'{r.persistence_median_APE_pct:.1f}%',f'{r.theil_sen_median_APE_pct:.1f}%'])
table(['Maker','Benchmark','Selected one-year method','Persistence median error','Trend median error'],rows)
p('The backtesting sample has only a few recent one-year origins. Even the method with the lower median historical error cannot establish a trustworthy 15- or 20-year estimate. This negative result is itself useful research evidence.')
# CONCLUSION
title('8. Analysis, limitations and conclusion')
sub('What worked')
for item in ['The combined dataset let us study seven independent benchmark targets, hardware relationships, and a broad historical period.',
 'Model comparison and feature ablation made the methodology defensible rather than choosing Random Forest without evidence.',
 'CPU-grouped and chronological splits revealed a meaningful difference between ordinary fit and predicting newer generations.',
 'Manufacturer holdouts exposed cross-architecture generalization weaknesses that would disappear if we looked only at Intel/AMD.',
 'Rolling-origin backtesting showed when a simple baseline was more honest than a trend extrapolation.']:bullet(item)
sub('What did not work and why that matters')
for item in ['Benchmark provenance is incomplete: many scores trace to generic charts, not an individually saved CPU result with verification date.',
 'The 120 specification comparisons were against a second supplied AMD file; they are not proof that 120 benchmark entries were independently checked online.',
 'Some architecture metadata are inconsistent: for example six Apple CPU rows have core counts conflicting with their model names. These are queued for manual review.',
 'The dataset has far fewer Apple and Qualcomm CPUs, and all 15 Qualcomm release years are missing in this dataset version. We avoid Qualcomm-specific chronology claims.',
 'Historical performance differences are affected by sampling, core count, benchmark versions and changing product mix. We do not claim transistor-level or energy-efficiency causation.',
 'The project compares already published benchmark numbers; it cannot show whether a genuinely unreleased processor will perform as a scenario suggests.']:bullet(item)
sub('Conclusion')
p('The project started with the idea that hardware specifications might predict benchmark scores. The first modelling results looked very strong. After harder tests, we found that “works on similar known CPUs” is not the same as “predicts a future generation.” The grouped/chronological difference, especially on Geekbench 7 single-core, is our main result. Our historical figures also show strong performance growth across the CPUs represented in the files, but the value comes from the carefully explained cohort comparisons, not from promising a precise 2046 chip score. If we continued this research, we would first finish an independent, CPU-specific benchmark audit, then retrain using only those verified records and repeat all splits.')
title('9. References and source register')
references=[
 '[1] Wang, Y., Lee, V., Wei, G.-Y., and Brooks, D. (2019). Predicting New Workload or CPU Performance by Analyzing Public Datasets. ACM TACO 15(4). DOI: https://doi.org/10.1145/3284127',
 '[2] Course instructor. Essentials of Data Science, Lecture 6: Project Guidelines. Mahindra University, October 31, 2026 (uploaded course PDF, pp. 9, 13–15, 17, 19–23).',
 '[3] Intel processor archive used by the team: https://github.com/toUpperCase78/intel-processors',
 '[4] Historical CPU specifications source considered by the team: https://www.kaggle.com/datasets/lincolnzh/cpu-specifications-dataset/data',
 '[5] AMD processor catalog: https://www.amd.com/en/products/specifications/processors.html',
 '[6] Geekbench processor benchmark chart: https://browser.geekbench.com/processor-benchmarks',
 '[7] Geekbench Mac charts and M6 reference: https://browser.geekbench.com/mac-benchmarks/',
 '[8] PassMark CPU database: https://www.cpubenchmark.net/',
 '[9] Apple Newsroom, “Apple unleashes M5,” October 15, 2025: https://www.apple.com/newsroom/2025/10/apple-unleashes-m5-the-next-big-leap-in-ai-performance-for-apple-silicon/',
 '[10] Apple Newsroom, “Apple introduces M6 and M5 Ultra,” August 25, 2026: https://www.apple.com/newsroom/2026/08/apple-introduces-m6-and-m5-ultra-for-a-big-leap-in-performance-and-ai-compute/',
 '[11] Additional public-chart spot checks: https://browser.geekbench.com/mac-benchmarks (8 model-level benchmark values read 30 Nov 2026; dynamic aggregates).',
 '[12] Further benchmark-source families and CPU-record provenance are preserved in Benchmark_Source_Log.csv (including Cinebench data resources). Generic links must not be misrepresented as individual score evidence.'
]
for r in references:p(r)
title('10. Team contributions')
p('All four team members contributed equally (25% each). We divided the tasks across data work, research, coding and evaluation, and discussed the main decisions and results together.')
table(['Student ID','Contribution (25% each)'],[
 ['SE24UMCS058','Collected and cross-checked specifications and benchmark sources; handled model-name matching, source records and verification checks.'],
 ['SE24UMCS003','Combined datasets, cleaned CPU fields and release years; completed EDA, descriptive statistics, charts and preprocessing.'],
 ['SE24UMCS047','Studied the reference paper, developed the research questions and proposal; helped interpret findings and write the report.'],
 ['SE24UMCS098','Built and compared regression models; performed ablation, chronological and manufacturer tests, plus error analysis and result plots.']])
p('We also worked together on the final discussion, visualizations and presentation. The public datasets and research references used in the project are listed in Section 9 and the source register.')
# saves
path=OUT/'01_Research_Paper.docx';doc.save(path)
print('saved',path,'figures',fig_n,'size',path.stat().st_size)

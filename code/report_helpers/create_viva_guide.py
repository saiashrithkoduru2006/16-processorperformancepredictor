from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
R=Path(__file__).resolve().parents[2];OUT=R/'presentation'
qa=[
('What is the project in one sentence?','We predict CPU benchmark scores from hardware specifications, then check if those predictions still work for newer generations and unfamiliar manufacturers.'),
('Why is this data science and not just a hardware comparison?','We integrated messy data from multiple files, standardized it, explored distributions, trained regressors, designed holdouts and checked statistical errors. The method is the contribution, not just comparing two chips.'),
('What was the original paper?','Yu Wang and coauthors (2019), Predicting New Workload or CPU Performance by Analyzing Public Datasets. It inspired the CPU performance prediction idea. Our benchmark versions, data and evaluation experiments are different.'),
('Why did you include Intel, AMD, Apple and Qualcomm?','We wanted to ask whether a model learns general hardware relationships or patterns specific to a manufacturer. Apple and Qualcomm are smaller groups, which we acknowledge.'),
('Did you really collect every CPU from the web?','No. We combined supplied/public specifications and benchmark files and logged source families and additions. We distinguish that from live scraping or complete CPU-specific source verification.'),
('How many rows and scores?','The full master has 4,717 CPUs. Our enriched benchmark file has 1,340 CPU rows and 4,380 positive score values in seven separate columns; 18 zero-valued Cinebench R23 entries were not counted as real scores.'),
('What is wrong with the 120 annotation claim?','We prepared 120 AMD second-file specification checks, mainly cores and threads. That is not 120 independently verified online benchmark scores. We provide a manual source-review sheet for genuine human confirmation.'),
('What data-quality issue did you actually discover?','Six Apple records have a named core count that does not match the numeric `cores` field, such as an M1 Ultra labelled 20 Core but stored as 16. These remain flagged, not silently rewritten.'),
('Why are benchmark columns not combined?','PassMark, Cinebench and Geekbench have different scoring systems and workloads. We train separate target models so one scale is not mistaken for another.'),
('What is the difference between a single and a multi-core benchmark?','Single-core emphasizes performance when one core works. Multi-core stresses work spread across multiple cores, affected by core count, workload scaling and system limits.'),
('Is TDP the actual energy use of a CPU?','No. TDP/base power is a manufacturer-rated design figure, not measured watts under the benchmark. We did not calculate true performance-per-watt.'),
('What is the baseline model?','A mean predictor always outputs the mean training score. If our machine-learning models do not beat that, the features have not demonstrated value.'),
('Why Ridge Regression and Random Forest?','Ridge is a simple regularized linear reference; Random Forest learns nonlinear interactions. Comparing both makes the experimental choice explainable.'),
('What is an ablation study?','We add groups of hardware features one at a time, then compare errors using the same evaluation procedure. This checks whether more complicated inputs truly help.'),
('How did you avoid data leakage?','We never use other benchmark scores to predict a target. Preprocessing is fitted on the training fold. Grouped folds keep identical normalized CPU identities out of both train and test.'),
('What does R² = 0.957 mean?','It describes explanatory performance relative to a constant baseline on the grouped validation distribution. It does NOT mean the model is 95.7% accurate or predicts future chips with 95.7% accuracy.'),
('Why can R² be negative?','R² compares a model against predicting the average of the held-out outcomes. If the model has larger squared error, R² becomes negative.'),
('What is the main discovery?','Geekbench 7 single-core Random Forest grouped validation R² was about 0.957, but it was −0.160 on a 2024–2026 holdout. A good in-distribution fit did not transfer reliably to newer CPUs.'),
('What is cross-generation testing?','We trained on processors released through 2023 and evaluated CPUs released in 2024–2026, instead of randomly mixing all generations into both sets.'),
('What is leave-one-manufacturer-out testing?','We train using three manufacturers and test only the fourth. This checks cross-vendor generalization, though the Apple/Qualcomm groups are small.'),
('Why do you show bootstrap intervals?','We resampled paired errors 2,000 times from the prior Phase 4 holdout to describe conditional uncertainty in a measured improvement. It is post-hoc and not independent validation.'),
('Can you say which hardware feature causes performance to increase?','Not from permutation importance alone. It tells us which feature the model relies on to predict the supplied data. Causal hardware experiments would need controlled measurements.'),
('How do you describe 2005–2026 processor improvement?','We compare the medians of sampled processors in release-period bins. They increase, but the model mix changes. For closer comparisons we use 2019–2025 4–16 core Intel/AMD desktop cohorts and their 75th percentile scores.'),
('How did you calculate annual increment?','We measure year-to-year changes in the 75th-percentile score of sampled CPU cohorts. We report the cohort sample size and avoid claiming every processor improved by exactly that rate.'),
('What are the Apple M6 and M7 results?','M6 is an actual 2026 processor. Our compiled M6 GB7 single-core value is about 4,005. Using the median of the latest three base-chip gains once gives an illustrative M7 score around 4,480. M7 is not a measured chip in our files.'),
('How should we explain the 10–20-year forecast chart?','It is arithmetic sensitivity: suppose the 2026 baseline grew at 2%, 5%, or 8% annually. The huge spread illustrates uncertainty; it does not forecast specific 2036–2046 chips.'),
('What are the biggest weaknesses?','Generic benchmark source links, some contradictory specs, incomplete release years for Qualcomm, uneven vendor coverage, small future cohorts and shifting hardware generations.'),
('What would you improve first if you had another week?','We would independently verify exact score pages for a representative sample, manually annotate 100–500 records, resolve Apple core-count mismatches, freeze the verified dataset and rerun identical experiments.'),
('Does the paper satisfy the instructor’s template?','Yes: abstract, introduction, related work, dataset, methodology/model, experiments, results, analysis and conclusion, plus an optional demo. It also documents baselines, ablation and each member’s contribution.'),
]
d=Document();sec=d.sections[0];sec.top_margin=Inches(.75);sec.bottom_margin=Inches(.7)
d.styles['Normal'].font.name='Calibri';d.styles['Normal'].font.size=Pt(10.2)
for k in ['Heading 1','Heading 2']:d.styles[k].font.color.rgb=RGBColor(29,64,100)
d.add_heading('Viva questions — CPU Performance Research',0)
d.add_paragraph('Student-friendly answers based on our executed project, not invented results. CS5113 | November 2026',style='Subtitle')
d.add_heading('How to explain the project in 45 seconds',1)
d.add_paragraph('We wanted to predict CPU benchmark performance using processor specifications. We collected and merged a large existing CPU catalog and benchmark records, checked the missing data, and trained a mean baseline, Ridge Regression and Random Forest. At first, the results looked strong, but when we tested on newer CPUs and different manufacturers, performance dropped. So our main finding is that random-split accuracy can make hardware models look more reliable than they really are. We also plotted observed CPU performance trends and showed that predictions for Apple M7 and 10–20 years ahead must be treated only as scenarios.')
d.add_heading('Team speaking flow — equal contributions',1)
for line in ['SE24UMCS058 (25%) — Start with the data collection journey, source URLs, source access problem, missing fields and 120-row verification queue.','SE24UMCS003 (25%) — Explain the 2005–2026 data coverage, EDA charts, missing-value preprocessing and target-specific datasets.','SE24UMCS047 (25%) — Discuss the reference paper, research gap, ablation questions, why we expanded to four manufacturers and why future claims need caution.','SE24UMCS098 (25%) — Explain the baselines, R²/MAE, chronological and manufacturer holdouts, errors and final findings.']:
 d.add_paragraph(line,style='List Bullet')

d.add_heading('Examiner questions and answers',1)
for i,(q,a) in enumerate(qa,1):
 d.add_heading(f'{i}. {q}',level=2)
 d.add_paragraph(a)
d.add_heading('Five things not to claim',1)
for x in ['We independently scraped all 1,340 benchmark CPUs.','All 4,380 positive benchmark scores are verified on original result pages.','R² of 0.957 means 95.7% prediction accuracy for future chips.','Our multi/single score ratio proves power efficiency.','Our M7, 2036 or 2046 scenario is a confirmed future product benchmark.']:d.add_paragraph(x,style='List Bullet')
d.add_paragraph('All four members worked together on reviewing the main findings and preparing the final presentation.')
p=OUT/'Viva_Guide_29_Questions.docx';d.save(p);print(p,len(qa))

from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
R=Path(__file__).resolve().parents[2];D=Document();D.sections[0].top_margin=Inches(.75);D.sections[0].bottom_margin=Inches(.75)
D.styles['Normal'].font.name='Calibri';D.styles['Normal'].font.size=Pt(10.4)
for k in ['Heading 1','Heading 2']:D.styles[k].font.color.rgb=RGBColor(29,64,100)
D.add_heading('Project proposal — refined after dataset and pilot experiments',0)
D.add_paragraph('CS5113 | CPU performance prediction | Team: 003, 047, 058, 098',style='Subtitle')
D.add_heading('1. Refined project problem',1)
D.add_paragraph('Beyond Random Splits: How Reliable Is CPU Benchmark Prediction Across Generations and Architectures? Our goal is to predict benchmark scores using processor specifications and, more importantly, to test when these predictions fail on newer CPUs and different manufacturers.')
D.add_heading('2. Why we changed the initial plan',1)
rows=[('Original plan','Refined decision'),('Intel and AMD desktop processors only','Include Apple and Qualcomm in cross-manufacturer stress tests; retain a comparable desktop Intel/AMD subgroup for historical trends.'),('Predict “power” of processors','Predict published benchmark performance; do not confuse TDP with energy use.'),('200–250 CPU pilot','Analyze 1,340 benchmark records with 4,380 usable positive scores; document that most scores came from compiled sources.'),('One strong random-split score','Use grouped CV, feature ablation, 2024–2026 chronological tests, and manufacturer holdouts.'),('Future predictions','Keep forecast backtests and clearly identified M7/2036–2046 conditional scenarios separate from measured results.')]
t=D.add_table(rows=1,cols=2);t.style='Light Shading Accent 1'
for i,h in enumerate(rows[0]):t.rows[0].cells[i].text=h
for row in rows[1:]:
 z=t.add_row().cells
 for i,v in enumerate(row):z[i].text=v
D.add_heading('3. Research basis and gap',1)
D.add_paragraph('Wang, Lee, Wei and Brooks (2019), “Predicting New Workload or CPU Performance by Analyzing Public Datasets,” ACM TACO, DOI 10.1145/3284127, established a benchmark-driven CPU prediction direction. Our project adds a modern compiled CPU dataset and tests cross-time and cross-manufacturer generalization using understandable baseline models. This is an evaluation extension, not an identical reproduction or a new ML algorithm.')
D.add_heading('4. Dataset and acquisition method',1)
D.add_paragraph('Source families: CPU specifications from the linked Kaggle dataset, AMD data and Intel GitHub archive; benchmark scores from the uploaded PassMark/Geekbench/Cinebench compilation and enrichment source log. We preserved 3,746 log entries and marked missing/unverified values. The instructor’s original-data guideline also requires a defensible collection and manual annotation record; we provide the collection journey and a 120-row human verification worksheet but do not claim it is already completed.')
D.add_heading('5. Hypotheses and planned/implemented evaluation',1)
for item in ['H1: Adding common hardware features reduces benchmark prediction error versus year/manufacturer alone.','H2: Predictive performance worsens when a model is tested on newer processor generations.','H3: Training on other manufacturers gives weaker results than training on closely related CPUs.','H4: Simple short-horizon baselines can outperform extrapolated trends; long-horizon numbers should be scenario exercises.']:
 D.add_paragraph(item,style='List Bullet')
D.add_paragraph('Models: mean predictor, Ridge, Random Forest. Metrics: MAE, RMSE, R²; paired bootstrap in a previously reused holdout; error examples. No benchmark score or price is a predictive input to another benchmark score.')
D.add_heading('6. Milestone evidence',1)
D.add_paragraph('Phase 1: paper review and proposal. Phase 2: source integration and logging. Phase 3: revised cleaning, 120 specification crosschecks, 157 year decisions and 24 visualizations. Phase 4: executed baseline model comparisons. Phase 5: grouped CV, ablation, 2024–2026 holdouts and manufacturer transfer. Phase 6: report, viva deck and reproducibility package. The next check is independent CPU-specific benchmark source verification and contribution sign-off.')
D.add_heading('7. What we learned from the first results',1)
D.add_paragraph('Random Forest scored grouped-validation R² around 0.957 for Geekbench 7 single-core, but its 2024–2026 test R² was −0.160. This changes our emphasis from demonstrating a high fit to asking when that fit can be trusted. This is why the final report does not hide negative results.')
D.add_paragraph('Important: no undocumented instructor feedback is claimed. These revisions are based on dataset and experimental findings, and should be updated if the instructor provides further comments.')
D.add_heading('References',1)
for line in ['Course guideline (uploaded): Lecture 6 Project Guidelines, pp. 9, 14, 19–23.','Wang et al. (2019): https://doi.org/10.1145/3284127','Dataset source URLs appear in the final report and source log.']:D.add_paragraph(line,style='List Bullet')
p=R/'report/Revised_Project_Proposal_And_Refinement.docx';D.save(p);print(p)

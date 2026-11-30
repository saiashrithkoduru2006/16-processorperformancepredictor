from pathlib import Path
import pandas as pd,json
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
R=Path(__file__).resolve().parents[2]
a=pd.read_csv(R/'audit/22_120_Record_Specification_Annotations.csv',low_memory=False)
cols=['benchmark_row','cpu_name','manufacturer','secondary_source_file','cores_merged','cores_amd_file','threads_merged','threads_amd_file','master_release_year','manufacturer_source_launch_date','spec_file_check_status']
a=a[cols].copy()
for col in ['actual_human_reviewer','human_review_date','original_CPU_URL_checked','human_decision_PASS_OR_REVIEW','manual_notes','benchmark_score_URL_checked','numeric_benchmark_value_verified']:
 a[col]=''
a['status']='PENDING_HUMAN_REVIEW (computer-aided comparison only)'
a.to_csv(R/'audit/02_CPU_Specification_Crosschecks_120.csv',index=False)

doc=Document();doc.sections[0].top_margin=Inches(.8);doc.sections[0].bottom_margin=Inches(.75)
st=doc.styles['Normal'];st.font.name='Calibri';st.font.size=Pt(10)
for n in ['Heading 1','Heading 2']:doc.styles[n].font.color.rgb=RGBColor(29,64,100)
doc.add_heading('How we collected, cleaned and changed direction',0)
doc.add_paragraph('CS5113 group project • dataset journey • evidence-based version',style='Subtitle')
doc.add_heading('1. Where we started',1)
doc.add_paragraph('Our first idea was to use old desktop processor data to examine semiconductor performance trends, power specifications and what newer CPUs might look like. The group chat export from 28 November 2026 records the initial desktop-only plan. We later narrowed the target to benchmark performance: published watts or TDP do not tell us actual electricity consumption during a controlled test.')
doc.add_heading('2. How the dataset was found',1)
for i,t in enumerate([
 'We first checked official manufacturer data. AMD specifications were available as a separate CSV. Intel’s official website was not used for unrestricted automated scraping; the team instead identified a public GitHub processor archive.',
 'The initial historical CPU list came from the linked Kaggle specifications dataset. The WhatsApp notes described it as covering June 2006 through December 2022, so we needed newer sources.',
 'To fill the 2022–2026 gap, we combined the AMD file, the Intel archive and other manufacturer/benchmark information, then created a CPU master table.',
 'We later added a benchmark file and a source log. The benchmark-enriched file has 1,340 CPU rows and seven separate performance columns. The source log records 3,746 field additions.',
 'We used the files rather than assuming all websites could be crawled. This is a multi-source compilation and enrichment project. We should not describe it as 1,340 CPUs independently scraped from live websites.'
 ],1):doc.add_paragraph(f'{i}. {t}')
doc.add_heading('3. Challenges, what we did, and what changed',1)
rows=[
 ('Intel official access restrictions','Used the supplied GitHub archive; retained the original source URL','From planned direct collection to permitted source integration'),
 ('Different names / duplicate listings','Controlled CPU model matching and review queues','Avoid automatic matching for FX bundle variants'),
 ('Release dates conflict','Recorded 157 decisions and evidence levels','Use supported launch-year decisions; keep disputed ones visible'),
 ('Missing caches / cores / clocks','Did not invent numbers; applied training-only imputation for ML','Use separate feature sets to test sensitivity'),
 ('Uneven benchmark coverage','Made seven target-specific datasets','No mixing PassMark, Geekbench and Cinebench scales'),
 ('Cross-architecture question','Included Apple and Qualcomm in transfer tests','Keep narrower desktop cohort for year-on-year trend views'),
 ('Too-good ordinary model metrics','Added chronological and manufacturer holdouts','Main research question became out-of-distribution reliability'),
 ('Unreleased CPU forecasts uncertain','Used backtests and clearly labelled conditional scenarios','Do not call M7/2046 figures measured or leaked')]
t=doc.add_table(rows=1,cols=3);t.style='Light Shading Accent 1'
for i,k in enumerate(['Challenge','Action taken','Pivot / learning']):t.rows[0].cells[i].text=k
for row in rows:
 z=t.add_row().cells
 for i,x in enumerate(row):z[i].text=x
for row in t.rows:
 for c in row.cells:
  for p in c.paragraphs:
   for rr in p.runs:rr.font.size=Pt(8.5)
doc.add_heading('4. What we verified and what is still pending',1)
doc.add_paragraph('We prepared 120 AMD second-file specification comparisons, a 157-row release-year decision table, a three-identity resolution table, and a list of six Apple records with name/core mismatches. These are valuable computer-assisted audits, but they are not the same as independently checking 100–500 source pages by hand. The attached manual sheet intentionally leaves reviewer/date/source-result cells blank for the team.')
doc.add_paragraph('In the final report, our figures are called provisional wherever CPU-specific benchmark values are not verified. This is more accurate than calling every number confirmed. The remaining work is to check a meaningful sample with individual source URLs and document what was corrected.')
doc.add_heading('5. Main source URLs',1)
for x in ['https://www.kaggle.com/datasets/lincolnzh/cpu-specifications-dataset/data','https://github.com/toUpperCase78/intel-processors','https://www.amd.com/en/products/specifications/processors.html','https://www.cpubenchmark.net/','https://browser.geekbench.com/processor-benchmarks','https://browser.geekbench.com/mac-benchmarks/','https://doi.org/10.1145/3284127']:
 doc.add_paragraph(x,style='List Bullet')
doc.add_heading('6. Equal team contributions',1)
doc.add_paragraph('The four members shared the project work equally (25% each). The WhatsApp group was used as a common record of progress, while responsibilities were divided across the workstreams below.')
for sid,work in [
 ('058','Collected and cross-checked specifications and benchmark sources; handled model-name matching, source records and verification checks.'),
 ('003','Combined datasets, cleaned CPU fields and release years; completed EDA, descriptive statistics, charts and preprocessing.'),
 ('047','Studied the reference paper, developed the research questions and proposal; helped interpret findings and write the report.'),
 ('098','Built and compared regression models; performed ablation, chronological and manufacturer tests, plus error analysis and result plots.')]:
 doc.add_paragraph(f'SE24UMCS{sid} (25%): {work}',style='List Bullet')
doc.save(R/'report/Data_Collection_Journey_Challenges_Pivots.docx')
print('annotation rows',len(a),'doc ready')

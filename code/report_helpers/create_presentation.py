from pathlib import Path
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN,MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'presentation';OUT.mkdir(exist_ok=True)
prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
BLUE=RGBColor(25,69,108);MUTED=RGBColor(84,100,110);ORANGE=RGBColor(192,110,42);LIGHT=RGBColor(241,245,248)
def text(s,text,x,y,w,h,size=18,color=BLUE,bold=False,align=None):
 box=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=box.text_frame;tf.word_wrap=True
 for j,line in enumerate(str(text).split('\n')):
  q=tf.paragraphs[0] if j==0 else tf.add_paragraph();q.text=line;q.font.size=Pt(size);q.font.bold=bold;q.font.color.rgb=color
  if align:q.alignment=align
 return box
def base(title,sub=None):
 sl=prs.slides.add_slide(prs.slide_layouts[6]);bg=sl.background.fill;bg.solid();bg.fore_color.rgb=RGBColor(255,255,255)
 text(sl,title,.5,.22,12.4,.72,27,BLUE,True)
 line=sl.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(.5),Inches(1.01),Inches(12.25),Inches(.025));line.fill.solid();line.fill.fore_color.rgb=RGBColor(197,214,226);line.line.fill.background()
 if sub:text(sl,sub,.62,1.07,11.8,.45,12,MUTED)
 n=len(prs.slides);text(sl,f'CS5113 • Semiconductor CPU research   |   {n}',.57,7.08,11.8,.19,9,MUTED)
 return sl
def chart_slide(title,file,points,sub=None):
 s=base(title,sub)
 fig=ROOT/'figures'/file
 with Image.open(fig) as im:w,h=im.size
 maxw,maxh=8.5,5.35;fac=min(maxw/w,maxh/h);dw=w*fac;dh=h*fac
 s.shapes.add_picture(str(fig),Inches(.6+(maxw-dw)/2),Inches(1.55+(maxh-dh)/2),width=Inches(dw),height=Inches(dh))
 sh=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(9.25),Inches(1.53),Inches(3.48),Inches(5.4));sh.fill.solid();sh.fill.fore_color.rgb=LIGHT;sh.line.fill.background()
 y=1.74
 for ix,pt in enumerate(points):
  text(s,('• '+pt),9.49,y,3.0,1.42,16,BLUE if ix==0 else MUTED,ix==0)
  y+=max(.85,len(pt)//30*.27+.65)
 return s
# 1
s=base('CPU performance: when should we trust an ML prediction?')
text(s,'Beyond Random Splits',.8,1.55,11.7,.7,38,BLUE,True)
text(s,'2005–2026 data • four CPU manufacturers • real benchmarks and carefully marked future scenarios',.82,2.55,11.4,1.3,23,MUTED)
text(s,'Essentials of Data Science (CS5113)\nSE24UMCS003 · SE24UMCS047 · SE24UMCS058 · SE24UMCS098',.85,4.8,11.0,1.0,20,BLUE)
# 2
s=base('1. The research question')
text(s,'Can hardware specs predict CPU benchmark scores?',.8,1.5,11.8,.7,30,BLUE,True)
for i,(a,b) in enumerate([('Basic idea','Cores, threads, clocks, cache, release year and architecture → benchmark score.'),('What usually happens','An ML model looks accurate when train and test CPUs are similar.'),('Our actual question','Will it still work on 2024–2026 CPUs and on a completely different manufacturer?')]):
 y=2.55+i*1.24;text(s,a,.9,y,2.7,.5,19,ORANGE,True);text(s,b,3.5,y,8.8,.8,18,MUTED)
# 3
s=base('2. How we followed the instructor’s guidelines')
for i,(a,b) in enumerate([('Collect and structure','4,717-row CPU master; 1,340 benchmark-linked rows; recorded source log.'),('Examine data','24 charts: years, vendors, missing data, cores/clocks and performance.'),('Model with baselines','Mean predictor, Ridge and Random Forest; four feature sets.'),('Run real experiments','Grouped CV, future-cohort split, vendor holdout, bootstrap, error analysis.'),('Report limitations','Partial score provenance, Apple core-count conflicts, uncertain long-run forecasts.')]):
 y=1.55+i*1.04;text(s,f'{i+1}. {a}',.8,y,4.1,.55,19,BLUE,True);text(s,b,4.75,y,7.8,.67,17,MUTED)
# 4
s=base('3. Our data journey')
for i,(a,b) in enumerate([('Historical CPU specs','Kaggle source and earlier processor files'),('Updates through 2026','AMD catalog and Intel GitHub archive'),('Benchmarks','PassMark, Geekbench and Cinebench sources'),('Integration','Name matching, release dates and missing-value audit'),('Pivot','Four manufacturers for transfer tests; narrower desktop cohort for trends')]):
 y=1.45+i*1.05;text(s,a,.8,y,4.0,.45,19,BLUE,True);text(s,b,4.8,y,7.6,.55,18,MUTED)
# 5-6
chart_slide('4. What years does our dataset actually cover?','01_year_coverage.png',['Coverage starts in 2005, not 2000.','Yearly sample counts vary a lot.','Do not infer a market-wide annual gain from tiny samples.'])
chart_slide('5. Our data is not equally complete','04_missing_hardware_heatmap.png',['Different manufacturers have different missing fields.','We use training-only imputation.','Source verification remains incomplete.'])
# 7-9
chart_slide('6. CPU performance from 2005 to 2026','09_early_to_current.png',['Strong growth across sampled CPU cohorts.','Not the same processor becoming faster.','Hardware/software/product mix all change.'])
chart_slide('7. Single-thread evolution in a comparable subset','06_single_core_evolution.png',['4–16 core Intel/AMD desktop cohort.','P75 is an upper-quartile cohort score.','2019 and 2025 sample sizes are shown.'])
chart_slide('8. Multi-core evolution','07_multi_core_evolution.png',['Multi-core improvement also reflects core-count changes.','Compare PassMark within its own scale.','Do not call this watts per CPU or energy efficiency.'])
# 10-14
chart_slide('9. What does hardware tell us?','10_cores_vs_multicore.png',['Core count is useful for multi-core performance.','Architecture and clocks still matter.','Correlation does not equal causation.'])
s=base('10. Models and the five main experiments')
for i,t in enumerate(['Baseline: mean score versus Ridge / Random Forest','Feature ablation: add cores, clocks, cache and architecture','Chronological: train ≤2023, test 2024–2026','Leave one manufacturer out: Intel, AMD, Apple, Qualcomm','Error analysis, permutation importance, paired bootstrap']):
 text(s,str(i+1)+'.',.85,1.7+i*.91,.55,.4,21,ORANGE,True);text(s,t,1.55,1.66+i*.91,10.5,.68,20,BLUE)
chart_slide('11. Hardware features improve grouped validation','13_feature_set_r2.png',['Same CPU identities never cross CV folds.','Adding real specs improves prediction.','Not yet proof of out-of-time generalization.'])
chart_slide('12. Our biggest result: the generalization gap','14_cv_vs_future_r2.png',['GB7 single: grouped R² ~0.957.','2024–26 test: R² ~−0.160.','Same models, different test populations.'])
chart_slide('13. Actual vs predicted newer CPU scores','18_new_cpu_scatter_geekbench.png',['Off-diagonal points are errors.','Overconfident newer-chip estimates can mislead.','The trend is more useful than one accuracy headline.'])
# 15-16
chart_slide('14. Do the rules transfer to new manufacturers?','16_cross_architecture_transfer.png',['Apple and Qualcomm holdouts can be difficult.','Small N means unstable estimates.','Cross-ISA transfer needs more carefully verified data.'])
chart_slide('15. Our forecasting methods must beat a simple baseline','19_forecast_backtest_comparison.png',['Rolling one-year backtests.','Persistence often beats a trend fit.','No evidence for calibrated 20-year forecasts.'])
# 17-18
chart_slide('16. Apple M1–M6: one clearly labelled M7 what-if','22_apple_m1_m7.png',['Base M6 is a real 2026 chip.','Illustrative M7: ~4,480 GB7 single.','NOT a confirmed product or a measured score.'])
chart_slide('17. What if growth continued for 10–20 years?','24_long_horizon_what_if.png',['Assumed 2%, 5%, or 8% growth.','Sensitivity analysis only.','We cannot forecast unknown future architecture and workloads.'])
# 19
s=base('18. What we found—and what we cannot claim')
text(s,'What we found',.7,1.5,5.4,.48,22,BLUE,True)
for i,v in enumerate(['Our dataset shows historical cohort performance changes.','Hardware features are useful within similar generations.','Future-generation and vendor transfer are harder.','Simple baselines prevent exaggerated forecast claims.']):text(s,'• '+v,.75,2.1+i*.79,5.55,.69,17,MUTED)
text(s,'What we cannot claim',6.8,1.5,5.55,.48,22,ORANGE,True)
for i,v in enumerate(['All 4,380 scores are independently verified.','Forecasts are official Apple M7 or Intel/AMD data.','R² = 95% “accuracy”.','Core count proves power efficiency or transistor-level scaling.']):text(s,'• '+v,6.86,2.1+i*.79,5.55,.69,17,MUTED)
# 20
s=base('19. Equal team contributions — 25% each')
for i,(sid,role) in enumerate([('SE24UMCS058','Specifications, benchmark sources and data verification'),('SE24UMCS003','Dataset merging, cleaning, EDA and visualizations'),('SE24UMCS047','Research paper, questions, interpretation and report'),('SE24UMCS098','Model comparisons, stress tests and error analysis')]):
 y=1.43+i*.95;text(s,sid,.82,y,2.9,.5,20,BLUE,True);text(s,role,4.1,y,8.2,.65,18,MUTED)
text(s,'All four members also worked together on reviewing the findings and preparing the final presentation.',.79,5.58,11.8,.95,17,ORANGE,True)
# save pptx
out=OUT/'01_Project_Presentation.pptx';prs.save(out);print('slides',len(prs.slides),'path',out,'bytes',out.stat().st_size)

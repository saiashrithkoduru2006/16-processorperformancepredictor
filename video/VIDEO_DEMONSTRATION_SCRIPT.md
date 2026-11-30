# Project demonstration — team narration and screen order

**Total target duration: 10–12 minutes.** Record your real project on screen and have the assigned member speak for each section.

## 0:00–2:30 | SE24UMCS047 — problem and reference paper (25%)

**Show:** GitHub README, `report/Final_CPU_Research_Paper_CS5113.pdf` pages 1–3, presentation slides 1–5.

**Say:** “Our project asks whether CPU benchmark performance can be predicted from hardware specifications, and whether that prediction still works for processors that are newer or come from a manufacturer the model has not seen. We based the research question on Wang et al. (2019) but extended it to an updated multi-manufacturer dataset. We moved away from claiming power efficiency because a benchmark score is not measured electrical power. Our main contribution is checking whether high validation scores remain reliable across time and architecture.”

**Show:** research questions and prior work; explain that the dataset began with existing specification sources and was expanded and cleaned.

## 2:30–5:00 | SE24UMCS058 — collection and data quality (25%)

**Show:** `data/CPU_Master_Dataset_2026_All.csv`, `data/CPU_Benchmarks_Enriched.csv`, `data/Added_Values_Source_Log.csv`, `audit/` and two data-coverage plots `figures/02_scores_by_benchmark.png`, `figures/05_source_verification_gap.png`.

**Say:** “We used historical CPU specification data, AMD and Intel technical sources and public benchmark references. We assembled a large CPU catalog and a smaller scored analysis cohort. The source log records additions, and we checked processor aliases and dates. Some benchmark entries point to general charts, so we describe those as provisional rather than claiming every score was independently verified. We also did not fill a missing score with a guess.”

**Show:** original links under README's references, source log columns and a specific model-name check.

## 5:00–7:30 | SE24UMCS003 — cleaning and visual understanding (25%)

**Show:** `notebooks/01_Final_Data_Story_Executed.ipynb` first cells and the charts `figures/01_year_coverage.png`, `figures/03_vendor_coverage_heatmap.png`, `figures/10_cores_vs_multicore.png`, `figures/14_cv_vs_future_r2.png`.

**Say:** “After merging the specifications with benchmark results, we converted numeric fields, checked missing values and separated the prediction targets. We explored which manufacturers and years had enough scores. More physical cores tend to be associated with stronger multi-core benchmarks, but other variables such as architecture and clocks matter too. These are correlations, not proof of causation. We used the EDA findings to choose feature sets and meaningful evaluation tests.”

**Show:** a before/after example of a missing field, then scroll to the chart explanations.

## 7:30–10:00 | SE24UMCS098 — models, results and live app (25%)

**Show:** `notebooks/02_Phase5_Experiments_Executed.ipynb`, `results/02_Grouped_CV_Ablation_Summary.csv`, `results/03_Chronological_Holdout_2024_to_2026.csv`, `figures/13_feature_set_r2.png`, `figures/14_cv_vs_future_r2.png`; finally run `streamlit run demo_streamlit.py`.

**Say:** “We compared a mean baseline with Ridge and Random Forest models. We evaluated them with MAE, RMSE and R². We repeated the tests with different hardware feature sets, and held out newer CPU generations and separate manufacturers. The results were strong in grouped cross-validation, but Geekbench single-core performance dropped to a negative R² for 2024–2026 CPUs. That tells us the new-generation distribution is difficult, which is the main research finding. The app gives an illustrative prediction from entered specifications, not a benchmark measurement.”

**Live demo:** choose AMD, 2024, 8 cores, 16 threads, base 3.5 GHz, boost 5.0 GHz, L2 8 MB, L3 32 MB, x86-64, click **Estimate benchmark scores**. Read the values shown on screen (do not memorize unverified numbers).

## 10:00–11:00 | Shared conclusion

**Show:** `figures/22_apple_m1_m7.png`, `figures/24_long_horizon_what_if.png`, report Conclusion slide.

Each member states one sentence: data provenance matters; careful EDA matters; the paper's question matters; and future-generation testing matters. Clearly state M7 and 10–20-year figures are scenarios, not released product facts.

## Recording checklist

1. Record desktop at 1080p; increase browser/editor zoom so CSV cells and chart labels are readable.
2. Use the actual notebook outputs; do not fake an execution or claim a new experiment was run.
3. Keep each member's voice identifiable. Use 1–2 short takes if necessary and join them.
4. Show GitHub's repository page at the beginning and the final report at the end.
5. Upload the final MP4 to a public, accessible host (unlisted YouTube with public link, or a publicly shareable cloud video), then add the actual video URL to GitHub README and the submission form.
6. Check the video opens in a signed-out browser before sharing.

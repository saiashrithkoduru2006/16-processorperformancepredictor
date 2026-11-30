# CPU Performance Prediction Across Generations and Architectures

**Essentials of Data Science (CS5113) | Mahindra University | 2026**

We studied whether CPU benchmark scores can be estimated from published hardware specifications, and whether models that work on familiar processors also work on newer generations or different manufacturers.

**Team:** SE24UMCS058, SE24UMCS003, SE24UMCS047, SE24UMCS098 (25% contribution each)

## What this repository contains

| Folder | Contents |
| --- | --- |
| [code/](code/) | Python scripts for dataset checks, experiments, graphs and reproducibility |
| [notebooks/](notebooks/) | Executed Jupyter notebooks for data exploration, model development and forecasting |
| [data/](data/) | Collected CPU specifications, enriched benchmark CSVs, cleaned modelling data and source log |
| [results/](results/) | Saved evaluation metrics, split experiments, forecast backtests and result tables |
| [figures/](figures/) | Benchmark coverage plots, feature relationships, model comparisons and evolution charts |
| [report/](report/) | Final research paper (PDF and Word), collection journey, proposal and visual appendix |
| [presentation/](presentation/) | Presentation slides, slide PDF and viva preparation |
| [demo/](demo/) | Saved illustrative prediction models |
| [audit/](audit/) | Source checks, processor identity corrections and review evidence |
| [video/](video/) | Four-person video narration script and precise screen-recording instructions |

## Main finding

High grouped-validation scores do not guarantee performance on later generations. For example, our grouped-validation Geekbench 7 single-core R² was approximately **0.957**, whereas its separate test on processors released in 2024–2026 yielded **R² ≈ −0.160**. These are different test populations, not paired measurements.

## Dataset in brief

- 4,717 CPU specifications in the broad master catalog
- 1,340 benchmark-linked records in the analysis cohort
- 4,380 valid positive scores across seven benchmark fields
- Intel, AMD, Apple and Qualcomm appear in source data
- Many benchmark scores are compiled from publicly accessible sources and are **not individually independently verified**.

This dataset is used for academic analysis only; original source links and limitations are listed in the report and the source log. No missing scores were fabricated.

## Reproduce the results

From the repository root, with Python 3.10+:

```bash
python -m pip install -r requirements.txt
python code/run_phase5.py
python code/run_future_evolution.py
python code/data_story.py
jupyter lab
```

Open the notebooks in `notebooks/`. The relevant CSV inputs are in `data/` and recorded results in `results/`.

## Run the working demo

```bash
streamlit run demo_streamlit.py
```

Choose a manufacturer, cores, threads, release year and available clock/cache specifications, then press **Estimate benchmark scores**. The app illustrates the trained model; it is *not* a measured CPU benchmark or an independently evaluated performance claim.

## Research outcomes

1. Data coverage and source quality for four processor vendors
2. Links between core counts, clock speeds and benchmark measurements
3. Mean baseline, Ridge regression and Random Forest comparisons
4. Feature ablations, CPU-grouped validation and chronological holdouts
5. Leave-one-manufacturer-out transfer tests and error analysis
6. Observed historical trends and **conditional** future scenarios (not leaked/official results)

## Team work (25% each)

- **SE24UMCS058:** data collection, manufacturer and benchmark sources, model-name matching and cross-checks.
- **SE24UMCS003:** merged tables, cleaning, descriptive statistics, EDA, visualizations and methodology.
- **SE24UMCS047:** reference-paper study, research questions, problem framing, report and interpretations.
- **SE24UMCS098:** regression model experiments, ablation, chronological and manufacturer tests, error plots.

## Research paper and demonstration video

The final paper is in `report/Final_CPU_Research_Paper_CS5113.pdf`. The full narration with exact screen sequence is in [video/VIDEO_DEMONSTRATION_SCRIPT.md](video/VIDEO_DEMONSTRATION_SCRIPT.md). A team-recorded video must be added to the repository or linked here after it is recorded and published. No public video URL has been claimed yet.

## Main reference and original data sources

- Wang et al. (2019), *Predicting New Workload or CPU Performance by Analyzing Public Datasets*: https://doi.org/10.1145/3284127
- Historical specifications: https://www.kaggle.com/datasets/lincolnzh/cpu-specifications-dataset/data
- Intel processor repository: https://github.com/toUpperCase78/intel-processors
- AMD processor specifications: https://www.amd.com/en/products/specifications/processors.html
- Geekbench: https://browser.geekbench.com/processor-benchmarks
- PassMark: https://www.cpubenchmark.net/

The complete data-source register and per-value enrichment log are in `audit/` and `data/`.

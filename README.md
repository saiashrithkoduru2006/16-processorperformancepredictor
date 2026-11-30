# CPU Performance Prediction Across Generations and Architectures

**Neural Nexus — Team 16**  
Essentials of Data Science (CS5113) | Mahindra University | 2026

**Members:**

SE24UMCS058 - aadan

SE24UMCS003 - Sai Ashrith Koduru

SE24UMCS047 - Kotakonda Sreemanya 

SE24UMCS098 - Tanya Ravulapalli

(equal 25% contributions)

We studied whether processor benchmark scores can be estimated using hardware specifications and whether prediction reliability changes for newer generations and unseen manufacturers. Our study combines Intel, AMD, Apple and Qualcomm records with historical trend analysis, model comparisons, ablation tests, chronological evaluations and cross-manufacturer tests.

## Start with these files

| Order | File | What it explains |
|---|---|---|
| 1 | [Research Paper](report/01_Research_Paper.pdf) | Study, research basis, methodology, results and limitations |
| 2 | [Dataset Exploration](notebooks/01_Data_Exploration_and_Visualizations.ipynb) | Descriptive analysis and useful graphics |
| 3 | [Model Experiments](notebooks/02_Model_Comparison_and_Experiments.ipynb) | Baselines, features, ablation, evaluation |
| 4 | [CPU Evolution and Forecasting](notebooks/03_Processor_Evolution_and_Forecasts.ipynb) | Historical growth, tests and projections |
| 5 | [Presentation](presentation/01_Project_Presentation.pdf) | Visual walkthrough and main findings |


## Folders

- **data/** — master CPU catalog, enriched benchmark observations, clean modelling data, benchmark source log
- **code/** — Python data analysis and experiment scripts
- **notebooks/** — five executed Python notebooks
- **results/** — metrics, held-out tests, model comparisons, error analyses and forecast CSVs
- **figures/** — actual plots from the analyses
- **report/** — final paper, visualization appendix, proposal and dataset-collection narrative
- **presentation/** — slides and viva guide
- **demo/** — model artifacts for the Streamlit predictor
- **audit/** — source references, CPU matching decisions and specification comparisons
- **references/** — project guidelines
- **video/** — team recording script and instructions

## Data and research findings

We examined 4,717 catalog entries and a 1,340-CPU scored cohort. After excluding 18 nonpositive Cinebench R23 placeholders, the dataset contains 4,380 positive observations over seven separate benchmark fields. These benchmark scales are not combined into a single target. Source data are compiled and partially verified, not presented as wholly independently scraped.

We compared a mean predictor, Ridge Regression and Random Forest. Our grouped-validation Geekbench 7 single-core score was approximately R²=0.957, but the separate evaluation on 2024–2026 CPUs returned R²=-0.160. The generalization difference, not just high accuracy, is the key result. Apple M7 and long-horizon projections are explicitly conditional scenarios, not official chip specifications.

## How to run

Use Python 3.11 or newer and execute commands from the repository root:

```bash
python -m pip install -r requirements.txt
python code/evaluate_prediction_models.py
python code/analyze_processor_evolution.py
python code/create_data_visualizations.py
python code/check_project_files.py
jupyter lab
```

The five Jupyter notebooks are in `notebooks/` and can also be opened without retraining because their executed outputs are included.

### Live prediction demonstration

```bash
streamlit run demo_streamlit.py
```

Alternatively, run `python demo_cpu_predictor.py` for a command-line demonstration if Streamlit is unavailable.

The demo estimates benchmark scores using trained in-sample illustrative models. It is not a measured CPU benchmark or an independent test result.

## Roles

| Student | Contribution | Share |
|---|---|---|
| SE24UMCS058 | Dataset sources, benchmarks, CPU identity cross-checks, evidence | 25% |
| SE24UMCS003 | Merge, preprocessing, exploratory statistics, charts and methodology | 25% |
| SE24UMCS047 | Research paper review, problem formulation, study design, report | 25% |
| SE24UMCS098 | Regression models, feature ablations, cross-generation tests and analysis | 25% |

## Source references

- Wang et al. (2019), *Predicting New Workload or CPU Performance by Analyzing Public Datasets*, https://doi.org/10.1145/3284127
- Historical specifications: https://www.kaggle.com/datasets/lincolnzh/cpu-specifications-dataset/data
- Intel: https://github.com/toUpperCase78/intel-processors
- AMD: https://www.amd.com/en/products/specifications/processors.html
- Geekbench: https://browser.geekbench.com/processor-benchmarks
- PassMark: https://www.cpubenchmark.net/

See `data/Benchmark_Source_Log.csv` and `audit/06_Data_Source_Register.csv` for source references and checks.

## Demonstration video

The full four-person narration and screen-recording guide are in [video/](video/). The mandatory final team recording is not yet published. A video link will be included only when the actual recording exists; the script is not presented as a recording.





fvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvgggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggrwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww

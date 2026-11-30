# Upload Neural Nexus Team 16's complete project

**Repository:** https://github.com/saiashrithkoduru2006/16-processorperformancepredictor

1. Download **Neural_Nexus_Team_16_GitHub_Complete.zip** from the ChatGPT response and choose **Extract All**.
2. Open **GitHub Desktop** → **File** → **Clone repository** → **URL**; paste the repository address above.
3. In GitHub Desktop choose **Repository** → **Show in Explorer**.
4. Open the extracted `Neural_Nexus_Team_16_GitHub_Complete` folder. Select **everything inside** it: `README.md`, `code/`, `data/`, `notebooks/`, `figures/`, `results/`, `report/`, `presentation/`, `demo/`, `audit/`, `video/`, `references/` and the other top-level files.
5. **Copy those contents into the cloned repository's root folder**, merging folders. Do **not** upload only the ZIP or place the whole extracted directory inside the repository.
6. In GitHub Desktop enter commit summary `Upload Neural Nexus Team 16 complete CPU research project`, choose **Commit to main**, then **Push origin**.
7. Refresh GitHub. Verify `report/01_Research_Paper.pdf`, `data/CPU_Benchmark_Observations.csv`, `notebooks/02_Model_Comparison_and_Experiments.ipynb`, `presentation/01_Project_Presentation.pptx`, and `video/01_Video_Demonstration_Script.pdf` appear.
8. The **Actions** check validates the source files after the upload.

To test locally with Python 3.11+:
```bash
python -m pip install -r requirements.txt
python code/check_project_files.py
python demo_cpu_predictor.py
streamlit run demo_streamlit.py
```

**Mandatory video:** `video/01_Video_Demonstration_Script.pdf` provides the complete four-person script, but the actual recording must be made and published by the team. Put its real public URL in the README and final submission once uploaded. Do not use a fictitious link.

The source-audit files contain documented evidence and known limits. They do not pretend that every published benchmark value was independently checked.

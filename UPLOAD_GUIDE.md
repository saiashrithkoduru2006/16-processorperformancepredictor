# Upload the full project to GitHub

**Neural Nexus — Team 16**

The complete set of files is in the downloadable `Neural_Nexus_Team_16_GitHub_Complete.zip` package shared in ChatGPT. Its top level already contains the correct GitHub folders and filenames.

1. Download and extract the ZIP on your computer.
2. Open GitHub Desktop and clone `saiashrithkoduru2006/16-processorperformancepredictor`.
3. Open the clone folder through **Repository → Show in Explorer**.
4. Copy the **contents** of the extracted `Neural_Nexus_Team_16_GitHub_Complete` folder into the clone folder. Do not copy the outer folder itself.
5. Windows may ask you to merge folders and replace README/requirements files; choose Replace for the packaged versions.
6. In GitHub Desktop, review the changes. Enter `Upload Neural Nexus Team 16 CPU research project` as the summary.
7. Select **Commit to main**, then **Push origin**. Wait for synchronization.
8. Refresh the GitHub repository website and confirm: `report/01_Research_Paper.pdf`, `notebooks/02_Model_Comparison_and_Experiments.ipynb`, `data/CPU_Benchmark_Observations.csv`, `results/`, and `figures/` appear.
9. The full, real demonstration video must be recorded and published. Follow `video/01_Video_Demonstration_Script.pdf`. Put its actual public URL in the README after recording, not a placeholder URL.

**Do not upload the ZIP as a single GitHub file.** GitHub's file browser must show the actual individual project files.

Run locally with:

```bash
python -m pip install -r requirements.txt
python code/check_project_files.py
streamlit run demo_streamlit.py
```

Some results use compiled benchmark scores with incomplete source-level verification. That is documented in the paper, not hidden.

# Upload the complete research project

The project data, notebooks, plots, results and report are packaged in `CPU_Performance_Complete_GitHub_Files.zip`, supplied in the ChatGPT conversation.

**Do not upload just the ZIP.** Extract it and copy the folders into this repository using GitHub Desktop:

1. Clone `saiashrithkoduru2006/16-processorperformancepredictor` in GitHub Desktop.
2. Extract the supplied ZIP and open the `CPU_Performance_GitHub_Ready` folder.
3. Copy its contents (not the outer folder) into the cloned repository folder.
4. Review the files, Commit to main, and Push origin.

| Folder | Files |
|---|---|
| `code/` | Python experiments, visualizations, reproducibility scripts |
| `notebooks/` | Executed Jupyter notebooks |
| `data/` | Master catalog, enriched benchmarks, audit log, cleaned CSVs |
| `results/` | Saved metrics, holdouts, backtests, uncertainty analyses |
| `figures/` | All charts and plots |
| `report/` | Final research paper (PDF/Word), proposal, references and charts appendix |
| `presentation/` | PPTX, PDF, viva question bank |
| `demo/` | Model files for Streamlit demo |
| `audit/` | Source references and verification checks |
| `video/` | Complete four-person spoken script, scene checklist and recording guide |

Run from repository root:

```bash
python -m pip install -r requirements.txt
python code/run_phase5.py
python code/run_future_evolution.py
python code/data_story.py
streamlit run demo_streamlit.py
```

The mandatory demonstration video is not prerecorded. The team must record the real working system and place an accessible URL in the README, not a fabricated link.

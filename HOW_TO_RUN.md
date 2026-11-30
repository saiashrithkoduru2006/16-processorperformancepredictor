# Running Neural Nexus Team 16's CPU project

Use Python **3.11 or newer** and work from the repository root.

1. Install dependencies: `python -m pip install -r requirements.txt`
2. Recreate model experiments: `python code/evaluate_prediction_models.py`
3. Recreate trend and forecast analyses: `python code/analyze_processor_evolution.py`
4. Recreate data figures: `python code/create_data_visualizations.py`
5. Validate the project: `python code/check_project_files.py`
6. Examine saved notebooks: `jupyter lab`
7. Run Streamlit: `streamlit run demo_streamlit.py`
8. Or run a terminal demonstration: `python demo_cpu_predictor.py`

The files, data, plots and paper are supplied in the complete repository-ready ZIP and must be copied into their directories. No API key is needed to reproduce local saved experiments. Most compiled benchmark values remain provisional source data.

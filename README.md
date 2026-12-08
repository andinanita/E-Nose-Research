# E-Nose Research: Data Processing, Signal Analysis, and Visualization

## 1. Project Overview

This repository contains the computational workflow for an Electronic Nose (E-Nose) research project. The project focuses on organizing, inspecting, preprocessing, analyzing, and visualizing sensor signal data obtained from multiple datasets.

The workflow combines Python and R programming to support systematic data exploration, signal characterization, feature extraction, dimensionality reduction, unsupervised learning, and interactive visualization.

## 2. Research Objectives

The main objectives of this project are:

- To organize and investigate multiple E-Nose datasets.
- To evaluate the structural characteristics and quality of sensor signals.
- To perform signal preprocessing and validation.
- To extract statistical and signal-based features.
- To investigate patterns and relationships within sensor measurements.
- To apply Principal Component Analysis (PCA) and clustering techniques.
- To develop an interactive dashboard for exploring research results.

## 3. Dataset Information

The project involves eight E-Nose datasets (DS01–DS08).

The original datasets are maintained separately from this repository to avoid uploading large raw data files.

| Dataset | Feature processing status |
|---|---|
| DS01 | Available |
| DS02 | Available |
| DS03 | Available |
| DS04 | Available |
| DS05 | Requires additional processing |
| DS06 | Available |
| DS07 | Available |
| DS08 | Available |

*Note: Availability refers to the output status reported during the dashboard preparation stage, not a final validation of all research results.*

## 4. Project Structure

```text
E-Nose-Research/
│
├── Python/
│   ├── Data inspection
│   ├── Data validation
│   ├── Signal preprocessing
│   ├── Feature extraction
│   ├── Frequency domain analysis
│   ├── PCA and clustering
│   └── Dashboard application
│
├── R/
│   ├── Dataset inventory
│   ├── Signal audit
│   ├── Signal quality assessment
│   ├── Temporal analysis
│   └── Dataset comparative analysis
│
├── Report/
│   └── Research documentation
│
├── .gitignore
└── README.md
```

Generated outputs and original datasets are maintained separately and are not included in the initial source-code upload.

## 5. Computational Workflow

The current workflow includes:

1. Dataset inventory and structural inspection.
2. Dataset grouping and metadata investigation.
3. Data quality assessment and anomaly investigation.
4. Signal characterization and preprocessing.
5. Feature extraction.
6. Frequency-domain analysis.
7. Principal Component Analysis (PCA).
8. Unsupervised machine learning and clustering.
9. Dashboard preparation and interactive visualization.

## 6. Programming Languages and Tools

- Python
- R
- Visual Studio Code
- Git and GitHub
- Streamlit
- Plotly

Additional Python and R packages will be documented in their respective dependency files.

## 7. Dashboard

An interactive dashboard is being developed using Streamlit.

The dashboard is intended to provide:

- Research overview
- Dataset exploration
- Feature analysis
- PCA visualization
- Clustering analysis

The dashboard is currently under development and requires further validation before deployment.

## 8. How to Run the Dashboard

After installing the required Python dependencies and configuring the dataset paths, run:

```bash
streamlit run Python/37_dashboard_app.py
```

The dashboard will normally be accessible through:

```text
http://localhost:8501
```

## 9. Data Availability

The raw datasets are stored separately from this repository. Users must configure the appropriate local dataset paths before running the complete analysis workflow.

## 10. Project Status

**Current status:** Research data processing and dashboard development.

The repository will be updated as preprocessing, feature analysis, model evaluation, documentation, and dashboard validation progress.

## 11. Author and Repository

**Repository:** E-Nose-Research  
**GitHub:** https://github.com/andinanita/E-Nose-Research
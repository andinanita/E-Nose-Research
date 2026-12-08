
# ============================================================
# SCRIPT 36: VISUALIZATION & DASHBOARD DATA PREPARATION
# E-NOSE RESEARCH PROJECT
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings

warnings.filterwarnings("ignore")

# ------------------------------------------------------------
# PATH CONFIGURATION
# ------------------------------------------------------------

BASE = Path("D:/R_Research/Project/outputs")

FEATURE_DIR = BASE / "32_feature_extraction"
PCA_DIR = BASE / "34_pca_analysis"
ML_DIR = BASE / "35_machine_learning"
OUT = BASE / "36_visualization_dashboard"

FIG = OUT / "figures"
DATA = OUT / "dashboard_data"

OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(exist_ok=True)
DATA.mkdir(exist_ok=True)

# ------------------------------------------------------------
# HELPER
# ------------------------------------------------------------

def load_csv(path):
    if path.exists():
        return pd.read_csv(path)
    print("Not available:", path.name)
    return pd.DataFrame()

# ------------------------------------------------------------
# 1. LOAD FEATURE DATA
# ------------------------------------------------------------

features = load_csv(
    FEATURE_DIR / "32A_extracted_features.csv"
)

correction = load_csv(
    FEATURE_DIR / "32E_corrected_DS05_DS06_features.csv"
)

if not correction.empty:
    features = features[
        ~features["Dataset"].isin(["DS05", "DS06"])
    ]

    features = pd.concat(
        [features, correction],
        ignore_index=True
    )

# ------------------------------------------------------------
# 2. LOAD PCA DATA
# ------------------------------------------------------------

pca_scores = load_csv(
    PCA_DIR / "34A_pca_scores.csv"
)

pca_variance = load_csv(
    PCA_DIR / "34C_explained_variance.csv"
)

pca_summary = load_csv(
    PCA_DIR / "34D_pca_summary.csv"
)

# ------------------------------------------------------------
# 3. LOAD CLUSTERING DATA
# ------------------------------------------------------------

clusters = load_csv(
    ML_DIR / "35A_cluster_assignments.csv"
)

cluster_eval = load_csv(
    ML_DIR / "35B_clustering_evaluation.csv"
)

cluster_summary = load_csv(
    ML_DIR / "35D_best_clustering_summary.csv"
)

# ------------------------------------------------------------
# 4. DATASET FEATURE SUMMARY
# ------------------------------------------------------------

if not features.empty:

    feature_summary = (
        features.groupby("Dataset")
        .agg(
            Feature_Profiles=("Channel", "count"),
            Unique_Samples=("Sample_ID", "nunique"),
            Unique_Channels=("Channel", "nunique"),
            Mean_Signal=("Mean", "mean"),
            Mean_SD=("SD", "mean"),
            Mean_RMS=("RMS", "mean")
        )
        .reset_index()
    )

else:
    feature_summary = pd.DataFrame()

# ------------------------------------------------------------
# 5. MERGE PCA AND CLUSTER SUMMARY
# ------------------------------------------------------------

dashboard_summary = feature_summary.copy()

if not pca_summary.empty:

    dashboard_summary = dashboard_summary.merge(
        pca_summary,
        on="Dataset",
        how="outer",
        suffixes=("", "_PCA")
    )

if not cluster_summary.empty:

    dashboard_summary = dashboard_summary.merge(
        cluster_summary[
            [
                "Dataset",
                "K",
                "Silhouette_Score",
                "Davies_Bouldin_Index"
            ]
        ],
        on="Dataset",
        how="outer"
    )

# ------------------------------------------------------------
# 6. EXPORT DASHBOARD TABLES
# ------------------------------------------------------------

feature_summary.to_csv(
    DATA / "36A_feature_summary.csv",
    index=False
)

dashboard_summary.to_csv(
    DATA / "36B_dashboard_summary.csv",
    index=False
)

pca_scores.to_csv(
    DATA / "36C_pca_scores.csv",
    index=False
)

pca_variance.to_csv(
    DATA / "36D_pca_variance.csv",
    index=False
)

clusters.to_csv(
    DATA / "36E_cluster_assignments.csv",
    index=False
)

cluster_eval.to_csv(
    DATA / "36F_cluster_evaluation.csv",
    index=False
)

# ------------------------------------------------------------
# 7. FEATURE DISTRIBUTION VISUALIZATION
# ------------------------------------------------------------

if not features.empty:

    for dataset in features["Dataset"].dropna().unique():

        subset = features[
            features["Dataset"] == dataset
        ]

        fig, ax = plt.subplots(figsize=(10, 5))

        ax.hist(
            subset["Mean"].dropna(),
            bins=30
        )

        ax.set_title(
            f"{dataset} - Mean Feature Distribution"
        )

        ax.set_xlabel("Mean")
        ax.set_ylabel("Frequency")
        ax.grid(alpha=0.3)

        fig.tight_layout()

        fig.savefig(
            FIG / f"{dataset}_feature_distribution.png",
            dpi=150
        )

        plt.close(fig)

# ------------------------------------------------------------
# 8. PCA VARIANCE VISUALIZATION
# ------------------------------------------------------------

if not pca_variance.empty:

    for dataset in pca_variance["Dataset"].unique():

        subset = pca_variance[
            pca_variance["Dataset"] == dataset
        ]

        fig, ax = plt.subplots(figsize=(9, 5))

        ax.bar(
            subset["Principal_Component"],
            subset["Explained_Variance_Percent"]
        )

        ax.set_title(
            f"{dataset} - PCA Explained Variance"
        )

        ax.set_xlabel("Principal Component")
        ax.set_ylabel("Explained Variance (%)")
        ax.grid(axis="y", alpha=0.3)

        fig.tight_layout()

        fig.savefig(
            FIG / f"{dataset}_pca_variance.png",
            dpi=150
        )

        plt.close(fig)

# ------------------------------------------------------------
# 9. CLUSTERING EVALUATION VISUALIZATION
# ------------------------------------------------------------

if not cluster_eval.empty:

    for dataset in cluster_eval["Dataset"].unique():

        subset = cluster_eval[
            cluster_eval["Dataset"] == dataset
        ]

        fig, ax = plt.subplots(figsize=(9, 5))

        ax.plot(
            subset["K"],
            subset["Silhouette_Score"],
            marker="o"
        )

        ax.set_title(
            f"{dataset} - Clustering Evaluation"
        )

        ax.set_xlabel("Number of Clusters (K)")
        ax.set_ylabel("Silhouette Score")
        ax.grid(alpha=0.3)

        fig.tight_layout()

        fig.savefig(
            FIG / f"{dataset}_clustering_evaluation.png",
            dpi=150
        )

        plt.close(fig)

# ------------------------------------------------------------
# 10. DATA AVAILABILITY REPORT
# ------------------------------------------------------------

availability = []

for dataset in [
    "DS01", "DS02", "DS03", "DS04",
    "DS05", "DS06", "DS07", "DS08"
]:

    availability.append({
        "Dataset": dataset,
        "Feature_Available": (
            not features.empty and
            dataset in features["Dataset"].values
        ),
        "PCA_Available": (
            not pca_scores.empty and
            dataset in pca_scores["Dataset"].values
        ),
        "Clustering_Available": (
            not clusters.empty and
            dataset in clusters["Dataset"].values
        )
    })

availability_df = pd.DataFrame(availability)

availability_df.to_csv(
    DATA / "36G_dataset_availability.csv",
    index=False
)

# ------------------------------------------------------------
# 11. FINAL REPORT
# ------------------------------------------------------------

print("\n============================================")
print("SCRIPT 36 COMPLETED")
print("============================================")

print("Feature profiles:", len(features))
print("PCA profiles:", len(pca_scores))
print("Cluster profiles:", len(clusters))

print("\nDATA AVAILABILITY")
print(availability_df.to_string(index=False))

print("\nOutput directory:")
print(OUT)

print("============================================")

# ============================================================
# SCRIPT 35: UNSUPERVISED MACHINE LEARNING
# K-MEANS CLUSTERING AND SILHOUETTE EVALUATION
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np

from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score

import warnings
warnings.filterwarnings("ignore")

# ------------------------------------------------------------
# PATHS
# ------------------------------------------------------------

ROOT = Path(
    "D:/R_Research/Project/outputs/32_feature_extraction"
)

OUT = Path(
    "D:/R_Research/Project/outputs/35_machine_learning"
)

OUT.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------
# LOAD FEATURES
# ------------------------------------------------------------

feature_file = ROOT / "32A_extracted_features.csv"

if not feature_file.exists():
    raise FileNotFoundError(feature_file)

df = pd.read_csv(feature_file)

# Replace corrected DS05 and DS06 if available
correction_file = (
    ROOT / "32E_corrected_DS05_DS06_features.csv"
)

if correction_file.exists():

    corrected = pd.read_csv(correction_file)

    df = df[
        ~df["Dataset"].isin(["DS05", "DS06"])
    ]

    df = pd.concat(
        [df, corrected],
        ignore_index=True
    )

    print("Corrected DS05/DS06 loaded.")

# ------------------------------------------------------------
# FEATURE CONFIGURATION
# ------------------------------------------------------------

FEATURES = [
    "Mean",
    "Median",
    "SD",
    "Variance",
    "Minimum",
    "Maximum",
    "Range",
    "RMS",
    "Mean_Absolute",
    "Skewness",
    "Kurtosis"
]

cluster_results = []
evaluation_results = []
errors = []

# ------------------------------------------------------------
# PROCESS EACH DATASET
# ------------------------------------------------------------

for dataset in sorted(df["Dataset"].dropna().unique()):

    print("\nPROCESSING:", dataset)

    try:

        subset = df[
            df["Dataset"] == dataset
        ].copy()

        available = [
            col for col in FEATURES
            if col in subset.columns
        ]

        X = subset[available].apply(
            pd.to_numeric,
            errors="coerce"
        )

        X = X.replace(
            [np.inf, -np.inf],
            np.nan
        )

        X = X.dropna(axis=1, how="all")

        if X.shape[1] < 2:
            raise ValueError("Insufficient features")

        # Imputation
        imputer = SimpleImputer(
            strategy="median"
        )

        X = imputer.fit_transform(X)

        # Remove constant columns
        variable = np.std(X, axis=0) > 0
        X = X[:, variable]

        if X.shape[1] < 2:
            raise ValueError("Insufficient variable features")

        if len(X) < 4:
            raise ValueError("Insufficient observations")

        # Standardization
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # ----------------------------------------------------
        # EVALUATE DIFFERENT K VALUES
        # ----------------------------------------------------

        best_score = -1
        best_k = None
        best_model = None

        max_k = min(6, len(X) - 1)

        for k in range(2, max_k + 1):

            model = KMeans(
                n_clusters=k,
                random_state=42,
                n_init=20
            )

            labels = model.fit_predict(X_scaled)

            if len(np.unique(labels)) < 2:
                continue

            score = silhouette_score(
                X_scaled,
                labels
            )

            dbi = davies_bouldin_score(
                X_scaled,
                labels
            )

            evaluation_results.append({
                "Dataset": dataset,
                "K": k,
                "Silhouette_Score": score,
                "Davies_Bouldin_Index": dbi,
                "Inertia": model.inertia_
            })

            if score > best_score:
                best_score = score
                best_k = k
                best_model = model

        if best_model is None:
            raise ValueError("No valid clustering model")

        # ----------------------------------------------------
        # SAVE BEST CLUSTER ASSIGNMENT
        # ----------------------------------------------------

        labels = best_model.labels_

        for i, (_, row) in enumerate(
            subset.iterrows()
        ):

            cluster_results.append({
                "Dataset": dataset,
                "File": row["File"],
                "Sample_ID": row["Sample_ID"],
                "Channel": row["Channel"],
                "Cluster": int(labels[i]),
                "Selected_K": best_k,
                "Silhouette_Score": best_score
            })

        print(
            "Best K:", best_k,
            "| Silhouette:", round(best_score, 4)
        )

    except Exception as e:

        errors.append({
            "Dataset": dataset,
            "Error": str(e)
        })

# ------------------------------------------------------------
# EXPORT
# ------------------------------------------------------------

pd.DataFrame(cluster_results).to_csv(
    OUT / "35A_cluster_assignments.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(evaluation_results).to_csv(
    OUT / "35B_clustering_evaluation.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(
    errors,
    columns=["Dataset", "Error"]
).to_csv(
    OUT / "35C_machine_learning_errors.csv",
    index=False,
    encoding="utf-8-sig"
)

# ------------------------------------------------------------
# SUMMARY
# ------------------------------------------------------------

if evaluation_results:

    eval_df = pd.DataFrame(evaluation_results)

    best_summary = (
        eval_df.loc[
            eval_df.groupby("Dataset")[
                "Silhouette_Score"
            ].idxmax()
        ]
        .sort_values("Dataset")
    )

    best_summary.to_csv(
        OUT / "35D_best_clustering_summary.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nBEST CLUSTERING SUMMARY")
    print(best_summary.to_string(index=False))

print("\n============================================")
print("SCRIPT 35 COMPLETED")
print("Cluster profiles:", len(cluster_results))
print("Errors:", len(errors))
print("Output:", OUT)
print("============================================")
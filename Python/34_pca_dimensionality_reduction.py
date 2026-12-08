
# ============================================================
# SCRIPT 34: PCA & DIMENSIONALITY REDUCTION
# E-NOSE RESEARCH PROJECT | DS01 - DS08
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.decomposition import PCA

import warnings
warnings.filterwarnings("ignore")

# ------------------------------------------------------------
# 1. PATH CONFIGURATION
# ------------------------------------------------------------

ROOT = Path(
    "D:/R_Research/Project/outputs/32_feature_extraction"
)

OUT = Path(
    "D:/R_Research/Project/outputs/34_pca_analysis"
)

FIG = OUT / "figures"

OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

# Feature columns from Script 32
FEATURE_COLUMNS = [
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

# Energy and N_Observations are excluded because
# they are strongly influenced by signal length
# and total accumulated magnitude.

# ------------------------------------------------------------
# 2. LOAD FEATURE DATA
# ------------------------------------------------------------

main_file = ROOT / "32A_extracted_features.csv"

if not main_file.exists():
    raise FileNotFoundError(main_file)

main_df = pd.read_csv(main_file)

# Load corrected DS05 and DS06 if available.
# These replace their original incomplete profiles.

correction_file = ROOT / "32E_corrected_DS05_DS06_features.csv"

if correction_file.exists():

    corrected = pd.read_csv(correction_file)

    main_df = main_df[
        ~main_df["Dataset"].isin(["DS05", "DS06"])
    ]

    main_df = pd.concat(
        [main_df, corrected],
        ignore_index=True
    )

    print("Corrected DS05/DS06 features loaded.")

else:
    print(
        "Correction file not found. "
        "DS05/DS06 use available original features."
    )

# ------------------------------------------------------------
# 3. PREPARE FEATURE MATRIX
# ------------------------------------------------------------

all_scores = []
all_loadings = []
all_variance = []
summaries = []
errors = []

for dataset in sorted(main_df["Dataset"].dropna().unique()):

    print("\nPROCESSING:", dataset)

    try:

        df = main_df[
            main_df["Dataset"] == dataset
        ].copy()

        available = [
            c for c in FEATURE_COLUMNS
            if c in df.columns
        ]

        if len(available) < 2:
            raise ValueError(
                "Insufficient numerical features"
            )

        X = df[available].apply(
            pd.to_numeric,
            errors="coerce"
        )

        # Replace infinite values with missing
        X = X.replace(
            [np.inf, -np.inf],
            np.nan
        )

        # Remove entirely empty features
        X = X.dropna(
            axis=1,
            how="all"
        )

        if X.shape[1] < 2:
            raise ValueError(
                "Insufficient valid features"
            )

        # Median imputation
        imputer = SimpleImputer(
            strategy="median"
        )

        X_imputed = imputer.fit_transform(X)

        # Remove constant features
        variable_mask = (
            np.std(X_imputed, axis=0) > 0
        )

        X_imputed = X_imputed[:, variable_mask]

        feature_names = np.array(
            X.columns
        )[variable_mask].tolist()

        if len(feature_names) < 2:
            raise ValueError(
                "Fewer than two variable features"
            )

        if len(X_imputed) < 3:
            raise ValueError(
                "Insufficient observations for PCA"
            )

        # Standardization
        scaler = StandardScaler()

        X_scaled = scaler.fit_transform(
            X_imputed
        )

        # PCA
        n_components = min(
            X_scaled.shape[0],
            X_scaled.shape[1]
        )

        pca = PCA(
            n_components=n_components
        )

        transformed = pca.fit_transform(
            X_scaled
        )

        # ----------------------------------------------------
        # PCA SCORES
        # ----------------------------------------------------

        scores = pd.DataFrame({
            "Dataset": dataset,
            "File": df["File"].values,
            "Sample_ID": df["Sample_ID"].values,
            "Channel": df["Channel"].values
        })

        for i in range(transformed.shape[1]):

            scores[f"PC{i+1}"] = transformed[:, i]

        all_scores.append(scores)

        # ----------------------------------------------------
        # PCA LOADINGS
        # ----------------------------------------------------

        loadings = pd.DataFrame(
            pca.components_.T,
            index=feature_names,
            columns=[
                f"PC{i+1}"
                for i in range(n_components)
            ]
        ).reset_index()

        loadings.insert(
            0,
            "Dataset",
            dataset
        )

        loadings.rename(
            columns={"index": "Feature"},
            inplace=True
        )

        all_loadings.append(loadings)

        # ----------------------------------------------------
        # EXPLAINED VARIANCE
        # ----------------------------------------------------

        cumulative = np.cumsum(
            pca.explained_variance_ratio_
        )

        variance = pd.DataFrame({
            "Dataset": dataset,
            "Principal_Component": [
                f"PC{i+1}"
                for i in range(n_components)
            ],
            "Explained_Variance": (
                pca.explained_variance_ratio_
            ),
            "Explained_Variance_Percent": (
                pca.explained_variance_ratio_ * 100
            ),
            "Cumulative_Variance": cumulative,
            "Cumulative_Variance_Percent": (
                cumulative * 100
            )
        })

        all_variance.append(variance)

        # ----------------------------------------------------
        # SUMMARY
        # ----------------------------------------------------

        pc90 = np.argmax(cumulative >= 0.90) + 1

        summaries.append({
            "Dataset": dataset,
            "Observations": len(X_scaled),
            "Original_Features": len(available),
            "Used_Features": len(feature_names),
            "PC1_Variance_Percent":
                pca.explained_variance_ratio_[0] * 100,
            "PC2_Variance_Percent":
                pca.explained_variance_ratio_[1] * 100,
            "PC1_PC2_Cumulative_Percent":
                cumulative[1] * 100,
            "Components_For_90_Percent":
                pc90
        })

        # ----------------------------------------------------
        # SCREE PLOT
        # ----------------------------------------------------

        fig, ax = plt.subplots(figsize=(9, 5))

        ax.bar(
            range(1, n_components + 1),
            pca.explained_variance_ratio_ * 100
        )

        ax.set_xlabel("Principal Component")
        ax.set_ylabel("Explained Variance (%)")
        ax.set_title(f"{dataset} - Scree Plot")
        ax.grid(axis="y", alpha=0.3)

        fig.tight_layout()

        fig.savefig(
            FIG / f"{dataset}_scree_plot.png",
            dpi=150
        )

        plt.close(fig)

        # ----------------------------------------------------
        # PCA SCATTER PLOT
        # ----------------------------------------------------

        fig, ax = plt.subplots(figsize=(8, 6))

        ax.scatter(
            transformed[:, 0],
            transformed[:, 1],
            alpha=0.6
        )

        ax.set_xlabel(
            f"PC1 ({pca.explained_variance_ratio_[0]*100:.2f}%)"
        )

        ax.set_ylabel(
            f"PC2 ({pca.explained_variance_ratio_[1]*100:.2f}%)"
        )

        ax.set_title(f"{dataset} - PCA Projection")
        ax.grid(alpha=0.3)

        fig.tight_layout()

        fig.savefig(
            FIG / f"{dataset}_pca_scatter.png",
            dpi=150
        )

        plt.close(fig)

        print(
            "Completed:",
            dataset,
            "| Observations:",
            len(X_scaled),
            "| Features:",
            len(feature_names)
        )

    except Exception as e:

        errors.append({
            "Dataset": dataset,
            "Error": str(e)
        })

        print("ERROR:", dataset, e)

# ------------------------------------------------------------
# 4. EXPORT RESULTS
# ------------------------------------------------------------

if all_scores:

    pd.concat(
        all_scores,
        ignore_index=True
    ).to_csv(
        OUT / "34A_pca_scores.csv",
        index=False,
        encoding="utf-8-sig"
    )

if all_loadings:

    pd.concat(
        all_loadings,
        ignore_index=True
    ).to_csv(
        OUT / "34B_pca_loadings.csv",
        index=False,
        encoding="utf-8-sig"
    )

if all_variance:

    pd.concat(
        all_variance,
        ignore_index=True
    ).to_csv(
        OUT / "34C_explained_variance.csv",
        index=False,
        encoding="utf-8-sig"
    )

pd.DataFrame(summaries).to_csv(
    OUT / "34D_pca_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(
    errors,
    columns=["Dataset", "Error"]
).to_csv(
    OUT / "34E_pca_errors.csv",
    index=False,
    encoding="utf-8-sig"
)

# ------------------------------------------------------------
# 5. FINAL REPORT
# ------------------------------------------------------------

print("\n============================================")
print("SCRIPT 34 COMPLETED")
print("============================================")
print("Datasets processed:", len(summaries))
print("Errors:", len(errors))
print("Output:", OUT)
print("============================================")

if summaries:
    print(
        pd.DataFrame(summaries).to_string(
            index=False
        )
    )
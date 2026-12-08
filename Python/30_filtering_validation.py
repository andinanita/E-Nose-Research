
# ============================================================
# SCRIPT 30: FILTERING VALIDATION & SIGNAL QUALITY ASSESSMENT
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

RAW = Path("D:/R_Research/Project/outputs/28_preprocessed")
FILTERED = Path("D:/R_Research/Project/outputs/29_signal_processing/filtered_data")

OUT = Path("D:/R_Research/Project/outputs/30_filtering_validation")
OUT.mkdir(parents=True, exist_ok=True)

FIGURES = OUT / "figures"
FIGURES.mkdir(exist_ok=True)

metrics = []
errors = []
structure = []

# ------------------------------------------------------------
# VALIDATION METRICS
# ------------------------------------------------------------

def evaluate_signal(raw, filtered):

    raw = np.asarray(raw, dtype=float)
    filtered = np.asarray(filtered, dtype=float)

    if raw.shape != filtered.shape:
        raise ValueError("Original and filtered shapes differ")

    if len(raw) < 2:
        raise ValueError("Insufficient signal length")

    if not (
        np.isfinite(raw).all()
        and np.isfinite(filtered).all()
    ):
        raise ValueError("Non-finite values detected")

    residual = raw - filtered

    correlation = np.corrcoef(raw, filtered)[0, 1]

    if not np.isfinite(correlation):
        correlation = np.nan

    rmse = np.sqrt(np.mean(residual ** 2))

    return {
        "Raw_Mean": np.mean(raw),
        "Filtered_Mean": np.mean(filtered),
        "Raw_SD": np.std(raw),
        "Filtered_SD": np.std(filtered),
        "RMSE": rmse,
        "MAE": np.mean(np.abs(residual)),
        "Correlation": correlation,
        "SD_Change_Percent": (
            (np.std(filtered) - np.std(raw))
            / np.std(raw) * 100
            if np.std(raw) != 0 else np.nan
        ),
        "Mean_Change_Percent": (
            (np.mean(filtered) - np.mean(raw))
            / abs(np.mean(raw)) * 100
            if np.mean(raw) != 0 else np.nan
        ),
        "Residual_SD": np.std(residual)
    }

# ------------------------------------------------------------
# DS03 - 3D ARRAY VALIDATION
# ------------------------------------------------------------

print("\nVALIDATING DS03")

raw_folder = RAW / "DS03"
filtered_folder = FILTERED / "DS03"

for file in raw_folder.glob("*.npy"):

    filtered_file = (
        filtered_folder /
        f"{file.stem}_filtered.npy"
    )

    try:

        if not filtered_file.exists():
            raise FileNotFoundError(filtered_file)

        raw = np.load(file, allow_pickle=False)
        filtered = np.load(filtered_file, allow_pickle=False)

        structure.append({
            "Dataset": "DS03",
            "File": file.name,
            "Raw_Shape": str(raw.shape),
            "Filtered_Shape": str(filtered.shape),
            "Same_Shape": raw.shape == filtered.shape
        })

        if raw.shape != filtered.shape:
            raise ValueError("Shape mismatch")

        if raw.ndim != 3:
            raise ValueError("Expected 3D array")

        for sample in range(raw.shape[0]):

            for channel in range(raw.shape[1]):

                result = evaluate_signal(
                    raw[sample, channel, :],
                    filtered[sample, channel, :]
                )

                metrics.append({
                    "Dataset": "DS03",
                    "File": file.name,
                    "Sample": sample + 1,
                    "Channel": channel + 1,
                    **result
                })

        # Representative plot
        fig, axes = plt.subplots(
            2, 1, figsize=(12, 7)
        )

        axes[0].plot(raw[0, 0, :], label="Original")
        axes[0].plot(
            filtered[0, 0, :],
            label="Filtered"
        )
        axes[0].set_title("DS03: Original vs Filtered")
        axes[0].legend()
        axes[0].grid(alpha=0.3)

        axes[1].plot(
            raw[0, 0, :] - filtered[0, 0, :]
        )
        axes[1].set_title("Filtering Residual")
        axes[1].set_xlabel("Measurement Index")
        axes[1].grid(alpha=0.3)

        fig.tight_layout()
        fig.savefig(
            FIGURES / "DS03_validation.png",
            dpi=150
        )
        plt.close(fig)

        print("DS03 validated:", file.name)

    except Exception as e:

        errors.append({
            "Dataset": "DS03",
            "File": file.name,
            "Error": str(e)
        })

# ------------------------------------------------------------
# DS08 - CSV SAMPLE VALIDATION
# ------------------------------------------------------------

print("\nVALIDATING DS08")

raw_folder = RAW / "DS08"
filtered_folder = FILTERED / "DS08"

plot_created = False

for file in sorted(raw_folder.glob("*.csv")):

    filtered_file = (
        filtered_folder /
        f"{file.stem}_filtered.csv"
    )

    try:

        if not filtered_file.exists():
            raise FileNotFoundError(filtered_file)

        raw_df = pd.read_csv(file)
        filtered_df = pd.read_csv(filtered_file)

        # Check sample identity
        if "Sample_ID" in raw_df.columns:
            raw_df = raw_df.drop(columns=["Sample_ID"])

        if "Sample_ID" in filtered_df.columns:
            filtered_df = filtered_df.drop(columns=["Sample_ID"])

        structure.append({
            "Dataset": "DS08",
            "File": file.name,
            "Raw_Shape": str(raw_df.shape),
            "Filtered_Shape": str(filtered_df.shape),
            "Same_Shape": raw_df.shape == filtered_df.shape
        })

        if raw_df.shape != filtered_df.shape:
            raise ValueError("Shape mismatch")

        common_columns = [
            c for c in raw_df.columns
            if c in filtered_df.columns
        ]

        numeric_columns = []

        for col in common_columns:

            raw_values = pd.to_numeric(
                raw_df[col],
                errors="coerce"
            )

            filtered_values = pd.to_numeric(
                filtered_df[col],
                errors="coerce"
            )

            if (
                raw_values.notna().all()
                and filtered_values.notna().all()
            ):
                numeric_columns.append(col)

                result = evaluate_signal(
                    raw_values.values,
                    filtered_values.values
                )

                metrics.append({
                    "Dataset": "DS08",
                    "File": file.name,
                    "Sample": file.stem,
                    "Channel": col,
                    **result
                })

        # One representative plot
        if numeric_columns and not plot_created:

            col = numeric_columns[0]

            fig, axes = plt.subplots(
                2, 1, figsize=(12, 7)
            )

            axes[0].plot(
                raw_df[col].values,
                label="Original"
            )

            axes[0].plot(
                filtered_df[col].values,
                label="Filtered"
            )

            axes[0].set_title(
                f"DS08: {file.name} - {col}"
            )
            axes[0].legend()
            axes[0].grid(alpha=0.3)

            residual = (
                raw_df[col].values.astype(float)
                - filtered_df[col].values.astype(float)
            )

            axes[1].plot(residual)
            axes[1].set_title("Filtering Residual")
            axes[1].set_xlabel("Measurement Index")
            axes[1].grid(alpha=0.3)

            fig.tight_layout()
            fig.savefig(
                FIGURES / "DS08_validation.png",
                dpi=150
            )
            plt.close(fig)

            plot_created = True

        print("DS08 validated:", file.name)

    except Exception as e:

        errors.append({
            "Dataset": "DS08",
            "File": file.name,
            "Error": str(e)
        })

# ------------------------------------------------------------
# EXPORT RESULTS
# ------------------------------------------------------------

metrics_df = pd.DataFrame(metrics)

metrics_df.to_csv(
    OUT / "30A_filtering_validation_metrics.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(structure).to_csv(
    OUT / "30B_structure_validation.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(errors).to_csv(
    OUT / "30C_validation_errors.csv",
    index=False,
    encoding="utf-8-sig"
)

# Dataset-level summary
if not metrics_df.empty:

    summary = (
        metrics_df.groupby(
            ["Dataset", "Channel"],
            dropna=False
        )
        .agg(
            Mean_Correlation=("Correlation", "mean"),
            Mean_RMSE=("RMSE", "mean"),
            Mean_SD_Change=("SD_Change_Percent", "mean"),
            Profiles=("RMSE", "count")
        )
        .reset_index()
    )

    summary.to_csv(
        OUT / "30D_validation_summary.csv",
        index=False,
        encoding="utf-8-sig"
    )

# ------------------------------------------------------------
# FINAL REPORT
# ------------------------------------------------------------

print("\n============================================")
print("SCRIPT 30 COMPLETED")
print("============================================")
print("Validation profiles:", len(metrics))
print("Structural records:", len(structure))
print("Errors:", len(errors))
print("Output:", OUT)
print("============================================")
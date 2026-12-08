
# ============================================================
# SCRIPT 29: SIGNAL PREPROCESSING & DIGITAL FILTERING
# E-NOSE RESEARCH PROJECT
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter
import warnings

warnings.filterwarnings("ignore")

# ------------------------------------------------------------
# 1. PATH CONFIGURATION
# ------------------------------------------------------------

ROOT = Path(
    "D:/R_Research/Project/outputs/28_preprocessed"
)

OUT = Path(
    "D:/R_Research/Project/outputs/29_signal_processing"
)

OUT.mkdir(parents=True, exist_ok=True)

FILTERED = OUT / "filtered_data"
FIGURES = OUT / "figures"

FILTERED.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)

results = []
errors = []
deferred = []

# ------------------------------------------------------------
# 2. FILTER CONFIGURATION
# ------------------------------------------------------------

WINDOW_LENGTH = 11
POLYORDER = 2

def apply_savgol(signal):

    signal = np.asarray(signal, dtype=float)

    if len(signal) < WINDOW_LENGTH:
        raise ValueError(
            f"Signal length {len(signal)} "
            f"is shorter than filter window"
        )

    if not np.isfinite(signal).all():
        raise ValueError(
            "Signal contains missing or non-finite values"
        )

    return savgol_filter(
        signal,
        window_length=WINDOW_LENGTH,
        polyorder=POLYORDER,
        mode="interp"
    )

def calculate_metrics(raw, filtered):

    raw = np.asarray(raw, dtype=float)
    filtered = np.asarray(filtered, dtype=float)

    return {
        "Raw_Mean": float(np.mean(raw)),
        "Filtered_Mean": float(np.mean(filtered)),
        "Raw_SD": float(np.std(raw)),
        "Filtered_SD": float(np.std(filtered)),
        "Raw_Range": float(np.ptp(raw)),
        "Filtered_Range": float(np.ptp(filtered)),
        "RMSE_Filter_Change": float(
            np.sqrt(np.mean((raw - filtered) ** 2))
        )
    }

# ------------------------------------------------------------
# 3. DS03 - MIXED EXPLOSIVES
# Original shape: samples x channels x measurements
# Filter along the measurement axis only.
# ------------------------------------------------------------

print("\nPROCESSING DS03")

folder = ROOT / "DS03"
output = FILTERED / "DS03"
output.mkdir(exist_ok=True)

if folder.exists():

    for file in folder.glob("*.npy"):

        try:

            arr = np.load(
                file,
                allow_pickle=False
            )

            if arr.ndim != 3:
                raise ValueError(
                    f"Expected 3D array, got {arr.shape}"
                )

            if not np.isfinite(arr).all():
                raise ValueError(
                    "Array contains non-finite values"
                )

            filtered = np.empty_like(
                arr,
                dtype=np.float64
            )

            for sample in range(arr.shape[0]):

                for channel in range(arr.shape[1]):

                    filtered[sample, channel, :] = (
                        apply_savgol(
                            arr[sample, channel, :]
                        )
                    )

            np.save(
                output / f"{file.stem}_filtered.npy",
                filtered,
                allow_pickle=False
            )

            # Summary metrics
            for channel in range(arr.shape[1]):

                raw_channel = arr[:, channel, :]
                filtered_channel = filtered[:, channel, :]

                metrics = calculate_metrics(
                    raw_channel.ravel(),
                    filtered_channel.ravel()
                )

                results.append({
                    "Dataset": "DS03",
                    "File": file.name,
                    "Channel": channel + 1,
                    "Samples": arr.shape[0],
                    "Measurements": arr.shape[2],
                    "Status": "FILTERED",
                    **metrics
                })

            # Representative visualization
            fig, ax = plt.subplots(figsize=(11, 5))

            ax.plot(
                arr[0, 0, :],
                label="Original",
                alpha=0.7
            )

            ax.plot(
                filtered[0, 0, :],
                label="Savitzky-Golay",
                linewidth=1.5
            )

            ax.set_title(
                "DS03 - Sample 1, Channel 1"
            )

            ax.set_xlabel("Measurement Index")
            ax.set_ylabel("Signal Value")
            ax.legend()
            ax.grid(alpha=0.3)

            fig.tight_layout()

            fig.savefig(
                FIGURES / "DS03_comparison.png",
                dpi=150
            )

            plt.close(fig)

            print(
                "DS03 completed:",
                file.name,
                arr.shape
            )

        except Exception as e:

            errors.append({
                "Dataset": "DS03",
                "File": file.name,
                "Error": str(e)
            })

# ------------------------------------------------------------
# 4. DS08 - PORK ADULTERATION
# Preserve individual sample length (60/120).
# Filter numeric measurement columns along rows.
# ------------------------------------------------------------

print("\nPROCESSING DS08")

folder = ROOT / "DS08"
output = FILTERED / "DS08"
output.mkdir(exist_ok=True)

if folder.exists():

    files = sorted(folder.glob("*.csv"))

    plot_done = False

    for file in files:

        try:

            df = pd.read_csv(file)

            if "Sample_ID" in df.columns:
                sample_id = df["Sample_ID"].iloc[0]
                data = df.drop(columns=["Sample_ID"])
            else:
                sample_id = file.stem
                data = df.copy()

            numeric = data.apply(
                pd.to_numeric,
                errors="coerce"
            )

            valid_columns = [
                col for col in numeric.columns
                if numeric[col].notna().all()
            ]

            if not valid_columns:
                raise ValueError(
                    "No complete numeric measurement columns"
                )

            if len(numeric) < WINDOW_LENGTH:
                raise ValueError(
                    "Sample too short for filter"
                )

            filtered_df = numeric.copy()

            for col in valid_columns:

                raw = numeric[col].to_numpy()

                filtered = apply_savgol(raw)

                filtered_df[col] = filtered

                metrics = calculate_metrics(
                    raw,
                    filtered
                )

                results.append({
                    "Dataset": "DS08",
                    "File": file.name,
                    "Sample_ID": sample_id,
                    "Channel": str(col),
                    "Samples": len(raw),
                    "Status": "FILTERED",
                    **metrics
                })

            # Preserve non-numeric columns if present
            for col in data.columns:

                if col not in valid_columns:
                    filtered_df[col] = data[col].values

            filtered_df.insert(
                0,
                "Sample_ID",
                sample_id
            )

            filtered_df.to_csv(
                output / f"{file.stem}_filtered.csv",
                index=False,
                encoding="utf-8-sig"
            )

            # Only one representative graph
            if not plot_done:

                col = valid_columns[0]

                fig, ax = plt.subplots(figsize=(11, 5))

                ax.plot(
                    numeric[col].values,
                    label="Original",
                    alpha=0.7
                )

                ax.plot(
                    filtered_df[col].values,
                    label="Savitzky-Golay",
                    linewidth=1.5
                )

                ax.set_title(
                    f"DS08 - {file.name} - {col}"
                )

                ax.set_xlabel("Measurement Index")
                ax.set_ylabel("Sensor Value")
                ax.legend()
                ax.grid(alpha=0.3)

                fig.tight_layout()

                fig.savefig(
                    FIGURES / "DS08_comparison.png",
                    dpi=150
                )

                plt.close(fig)

                plot_done = True

            print(
                "DS08 completed:",
                file.name,
                len(numeric),
                "samples"
            )

        except Exception as e:

            errors.append({
                "Dataset": "DS08",
                "File": file.name,
                "Error": str(e)
            })

# ------------------------------------------------------------
# 5. DEFER OTHER DATASETS
# Do not filter until measurement semantics are verified.
# ------------------------------------------------------------

for dataset in [
    "DS01", "DS02", "DS04",
    "DS05", "DS06", "DS07"
]:

    deferred.append({
        "Dataset": dataset,
        "Status": "PENDING",
        "Reason": (
            "Measurement channels, temporal axis, "
            "or sampling characteristics require "
            "dataset-specific verification."
        )
    })

# ------------------------------------------------------------
# 6. EXPORT RESULTS
# ------------------------------------------------------------

pd.DataFrame(results).to_csv(
    OUT / "29A_filtering_metrics.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(
    errors,
    columns=["Dataset", "File", "Error"]
).to_csv(
    OUT / "29B_filtering_errors.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(deferred).to_csv(
    OUT / "29C_deferred_datasets.csv",
    index=False,
    encoding="utf-8-sig"
)

# ------------------------------------------------------------
# 7. FINAL SUMMARY
# ------------------------------------------------------------

print("\n============================================")
print("SCRIPT 29 COMPLETED")
print("============================================")

print("Filtered profiles:", len(results))
print("Errors:", len(errors))
print("Deferred datasets:", len(deferred))

print("Output directory:")
print(OUT)

print("============================================")
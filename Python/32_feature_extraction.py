
# ============================================================
# SCRIPT 32: FEATURE EXTRACTION
# E-NOSE RESEARCH PROJECT | DS01 - DS08
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import skew, kurtosis
import warnings

warnings.filterwarnings("ignore")

# ------------------------------------------------------------
# 1. PATH CONFIGURATION
# ------------------------------------------------------------

PREPARED = Path(
    "D:/R_Research/Project/outputs/31_remaining_preprocessing"
)

FILTERED = Path(
    "D:/R_Research/Project/outputs/29_signal_processing/filtered_data"
)

OUT = Path(
    "D:/R_Research/Project/outputs/32_feature_extraction"
)

OUT.mkdir(parents=True, exist_ok=True)

features = []
errors = []
excluded = []

# ------------------------------------------------------------
# 2. FEATURE CALCULATION
# ------------------------------------------------------------

def calculate_features(values):

    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]

    if len(x) == 0:
        return None

    result = {
        "N_Observations": len(x),
        "Mean": np.mean(x),
        "Median": np.median(x),
        "SD": np.std(x, ddof=1) if len(x) > 1 else 0,
        "Variance": np.var(x, ddof=1) if len(x) > 1 else 0,
        "Minimum": np.min(x),
        "Maximum": np.max(x),
        "Range": np.ptp(x),
        "RMS": np.sqrt(np.mean(x ** 2)),
        "Mean_Absolute": np.mean(np.abs(x)),
        "Energy": np.sum(x ** 2),
        "Skewness": skew(x) if len(x) >= 3 else np.nan,
        "Kurtosis": kurtosis(x) if len(x) >= 4 else np.nan
    }

    return result

# ------------------------------------------------------------
# 3. IDENTIFY NON-SENSOR COLUMNS
# ------------------------------------------------------------

EXCLUDED_NAMES = [
    "sample_id",
    "sample_index",
    "id",
    "index",
    "timestamp",
    "time",
    "date",
    "minute",
    "second",
    "label",
    "class",
    "target",
    "tvc",
    "concentration",
    "gas_type",
    "gas_name"
]

def is_sensor_column(column):

    name = str(column).strip().lower()

    if any(term in name for term in EXCLUDED_NAMES):
        return False

    return True

def extract_dataframe(
    df,
    dataset,
    filename,
    sample_id,
    mode="column"
):

    if mode == "row":

        for row_index, row in df.iterrows():

            values = pd.to_numeric(
                row,
                errors="coerce"
            ).to_numpy(dtype=float)

            result = calculate_features(values)

            if result is not None:

                features.append({
                    "Dataset": dataset,
                    "File": filename,
                    "Sample_ID": f"{sample_id}_{row_index+1}",
                    "Channel": "Row_Sequence",
                    **result
                })

        return

    for col in df.columns:

        if not is_sensor_column(col):

            excluded.append({
                "Dataset": dataset,
                "File": filename,
                "Column": str(col),
                "Reason": "Identifier, metadata, or target candidate"
            })

            continue

        values = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        # Do not silently treat partially nonnumeric
        # columns as complete sensor signals.
        if values.notna().sum() == 0:
            continue

        if values.isna().any():

            excluded.append({
                "Dataset": dataset,
                "File": filename,
                "Column": str(col),
                "Reason": "Contains missing or nonnumeric values"
            })

            continue

        result = calculate_features(values.to_numpy())

        if result is not None:

            features.append({
                "Dataset": dataset,
                "File": filename,
                "Sample_ID": sample_id,
                "Channel": str(col),
                **result
            })

# ============================================================
# DS01 - CALIBRATION CHEMICALS
# ============================================================

print("\nEXTRACTING DS01")

folder = PREPARED / "DS01"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:

            df = pd.read_csv(file)

            extract_dataframe(
                df,
                "DS01",
                file.name,
                file.stem
            )

        except Exception as e:

            errors.append({
                "Dataset": "DS01",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS02 - BEEF CUTS
# ============================================================

print("\nEXTRACTING DS02")

folder = PREPARED / "DS02"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:

            df = pd.read_csv(file)

            extract_dataframe(
                df,
                "DS02",
                file.name,
                file.stem
            )

        except Exception as e:

            errors.append({
                "Dataset": "DS02",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS03 - MIXED EXPLOSIVES
# Filtered 3D arrays: samples x channels x measurements
# ============================================================

print("\nEXTRACTING DS03")

folder = FILTERED / "DS03"

if folder.exists():

    for file in folder.glob("*_filtered.npy"):

        try:

            arr = np.load(
                file,
                allow_pickle=False
            )

            if arr.ndim != 3:
                raise ValueError("Expected 3D array")

            for sample in range(arr.shape[0]):

                for channel in range(arr.shape[1]):

                    result = calculate_features(
                        arr[sample, channel, :]
                    )

                    if result is not None:

                        features.append({
                            "Dataset": "DS03",
                            "File": file.name,
                            "Sample_ID": f"Sample_{sample+1}",
                            "Channel": f"Channel_{channel+1}",
                            **result
                        })

        except Exception as e:

            errors.append({
                "Dataset": "DS03",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS04 - FRUITS AND VEGETABLES
# ============================================================

print("\nEXTRACTING DS04")

folder = PREPARED / "DS04"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:

            df = pd.read_csv(file)

            sensor_columns = [
                col for col in df.columns
                if str(col).startswith("Sensor_Value_")
            ]

            if not sensor_columns:

                excluded.append({
                    "Dataset": "DS04",
                    "File": file.name,
                    "Column": "value",
                    "Reason": "No parsed sensor columns found"
                })

                continue

            extract_dataframe(
                df[sensor_columns],
                "DS04",
                file.name,
                file.stem
            )

        except Exception as e:

            errors.append({
                "Dataset": "DS04",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS05 - SPIKING NEURAL NETWORK
# ============================================================

print("\nEXTRACTING DS05")

folder = PREPARED / "DS05"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:

            df = pd.read_csv(file)

            extract_dataframe(
                df,
                "DS05",
                file.name,
                file.stem
            )

        except Exception as e:

            errors.append({
                "Dataset": "DS05",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS06 - NH3H2 GAS MIXTURE
# ============================================================

print("\nEXTRACTING DS06")

folder = PREPARED / "DS06"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:

            df = pd.read_csv(file)

            extract_dataframe(
                df,
                "DS06",
                file.name,
                file.stem
            )

        except Exception as e:

            errors.append({
                "Dataset": "DS06",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS07 - STAIRCASE THERMAL MODULATION
# Each row is retained as a separate sample.
# ============================================================

print("\nEXTRACTING DS07")

folder = PREPARED / "DS07"

if folder.exists():

    data_files = [
        f for f in folder.glob("*.csv")
        if "label" not in f.stem.lower()
    ]

    for file in data_files:

        try:

            df = pd.read_csv(file)

            df = df.apply(
                pd.to_numeric,
                errors="coerce"
            )

            if df.isna().any().any():
                raise ValueError(
                    "Non-numeric or missing measurement values"
                )

            extract_dataframe(
                df,
                "DS07",
                file.name,
                file.stem,
                mode="row"
            )

        except Exception as e:

            errors.append({
                "Dataset": "DS07",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS08 - PORK ADULTERATION
# Use filtered sample files.
# ============================================================

print("\nEXTRACTING DS08")

folder = FILTERED / "DS08"

if folder.exists():

    for file in folder.glob("*_filtered.csv"):

        try:

            df = pd.read_csv(file)

            if "Sample_ID" in df.columns:

                sample_id = df["Sample_ID"].iloc[0]

                df = df.drop(
                    columns=["Sample_ID"]
                )

            else:

                sample_id = file.stem

            extract_dataframe(
                df,
                "DS08",
                file.name,
                sample_id
            )

        except Exception as e:

            errors.append({
                "Dataset": "DS08",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# 4. EXPORT FEATURE TABLE
# ============================================================

feature_df = pd.DataFrame(features)

feature_df.to_csv(
    OUT / "32A_extracted_features.csv",
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# 5. EXPORT EXCLUDED COLUMNS
# ============================================================

pd.DataFrame(excluded).to_csv(
    OUT / "32B_excluded_columns.csv",
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# 6. EXPORT ERRORS
# ============================================================

pd.DataFrame(
    errors,
    columns=["Dataset", "File", "Error"]
).to_csv(
    OUT / "32C_feature_extraction_errors.csv",
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# 7. DATASET SUMMARY
# ============================================================

if not feature_df.empty:

    summary = (
        feature_df.groupby("Dataset")
        .agg(
            Feature_Profiles=("Channel", "count"),
            Unique_Samples=("Sample_ID", "nunique"),
            Unique_Channels=("Channel", "nunique"),
            Total_Observations=("N_Observations", "sum")
        )
        .reset_index()
    )

    summary.to_csv(
        OUT / "32D_feature_summary.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nFEATURE SUMMARY")
    print(summary.to_string(index=False))

# ============================================================
# FINAL REPORT
# ============================================================

print("\n============================================")
print("SCRIPT 32 COMPLETED")
print("============================================")
print("Feature profiles:", len(feature_df))
print("Excluded columns:", len(excluded))
print("Errors:", len(errors))
print("Output directory:", OUT)
print("============================================")
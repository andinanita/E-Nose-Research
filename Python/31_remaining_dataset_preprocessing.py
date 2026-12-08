
# ============================================================
# SCRIPT 31: REMAINING DATASET PREPROCESSING
# DS01, DS02, DS04, DS05, DS06, DS07
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import re
import warnings

warnings.filterwarnings("ignore")

ROOT = Path(
    "D:/R_Research/Project/outputs/28_preprocessed"
)

OUT = Path(
    "D:/R_Research/Project/outputs/31_remaining_preprocessing"
)

OUT.mkdir(parents=True, exist_ok=True)

manifest = []
errors = []

# ------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------

def save_dataset(df, dataset, filename):
    folder = OUT / dataset
    folder.mkdir(parents=True, exist_ok=True)

    df.to_csv(
        folder / filename,
        index=False,
        encoding="utf-8-sig"
    )

def record(dataset, filename, df, status, note=""):
    manifest.append({
        "Dataset": dataset,
        "File": filename,
        "Rows": len(df),
        "Columns": len(df.columns),
        "Status": status,
        "Notes": note
    })

def numeric_conversion(df):
    result = df.copy()

    for col in result.columns:
        if result[col].dtype == "object":
            converted = pd.to_numeric(
                result[col],
                errors="coerce"
            )

            if converted.notna().sum() > 0:
                result[col] = converted

    return result

# ============================================================
# DS01 - CALIBRATION CHEMICALS
# ============================================================

print("\nPROCESSING DS01")

folder = ROOT / "DS01"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = pd.read_csv(file)

            # Preserve Sample_ID and original column identities.
            # No assumed metadata deletion.
            df = numeric_conversion(df)

            save_dataset(
                df, "DS01", file.name
            )

            record(
                "DS01", file.name, df,
                "PREPARED",
                "Numeric conversion; original columns retained"
            )

        except Exception as e:
            errors.append(["DS01", file.name, str(e)])

# ============================================================
# DS02 - BEEF CUTS
# ============================================================

print("\nPROCESSING DS02")

folder = ROOT / "DS02"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = pd.read_csv(file)

            df = numeric_conversion(df)

            save_dataset(
                df, "DS02", file.name
            )

            record(
                "DS02", file.name, df,
                "PREPARED",
                "Numeric conversion; TVC and labels retained"
            )

        except Exception as e:
            errors.append(["DS02", file.name, str(e)])

# ============================================================
# DS04 - FRUITS AND VEGETABLES
# ============================================================

print("\nPROCESSING DS04")

folder = ROOT / "DS04"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = pd.read_csv(file)

            # Preserve labels and original value representation.
            # Sensor values remain separately identifiable.
            for col in df.columns:

                if col.startswith("Sensor_Value_"):
                    df[col] = pd.to_numeric(
                        df[col],
                        errors="coerce"
                    )

            save_dataset(
                df, "DS04", file.name
            )

            record(
                "DS04", file.name, df,
                "PREPARED",
                "Numeric sensor values preserved; labels retained"
            )

        except Exception as e:
            errors.append(["DS04", file.name, str(e)])

# ============================================================
# DS05 - SPIKING NEURAL NETWORK
# ============================================================

print("\nPROCESSING DS05")

folder = ROOT / "DS05"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = pd.read_csv(file)

            df = numeric_conversion(df)

            save_dataset(
                df, "DS05", file.name
            )

            record(
                "DS05", file.name, df,
                "PREPARED",
                "Original group identifiers and columns retained"
            )

        except Exception as e:
            errors.append(["DS05", file.name, str(e)])

# ============================================================
# DS06 - NH3H2 GAS MIXTURE
# ============================================================

print("\nPROCESSING DS06")

folder = ROOT / "DS06"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = pd.read_csv(file)

            df = numeric_conversion(df)

            save_dataset(
                df, "DS06", file.name
            )

            record(
                "DS06", file.name, df,
                "PREPARED",
                "Gas concentration and original columns retained"
            )

        except Exception as e:
            errors.append(["DS06", file.name, str(e)])

# ============================================================
# DS07 - STAIRCASE THERMAL MODULATION
# ============================================================

print("\nPROCESSING DS07")

folder = ROOT / "DS07"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = pd.read_csv(file)

            # Preserve row order and all original measurements.
            # Do not merge labels without confirmed sample mapping.
            df = numeric_conversion(df)

            save_dataset(
                df, "DS07", file.name
            )

            record(
                "DS07", file.name, df,
                "PREPARED",
                "Original measurement order and label structure retained"
            )

        except Exception as e:
            errors.append(["DS07", file.name, str(e)])

# ============================================================
# EXPORT REPORTS
# ============================================================

manifest_df = pd.DataFrame(manifest)

manifest_df.to_csv(
    OUT / "31A_preprocessing_manifest.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(
    errors,
    columns=["Dataset", "File", "Error"]
).to_csv(
    OUT / "31B_preprocessing_errors.csv",
    index=False,
    encoding="utf-8-sig"
)

if not manifest_df.empty:

    summary = (
        manifest_df.groupby("Dataset")
        .agg(
            Files=("File", "count"),
            Rows=("Rows", "sum"),
            Maximum_Columns=("Columns", "max")
        )
        .reset_index()
    )

    summary.to_csv(
        OUT / "31C_preprocessing_summary.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nSUMMARY")
    print(summary.to_string(index=False))

print("\n========================================")
print("SCRIPT 31 COMPLETED")
print("Processed files:", len(manifest))
print("Errors:", len(errors))
print("Output:", OUT)
print("========================================")
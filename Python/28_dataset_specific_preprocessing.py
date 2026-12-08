
# ============================================================
# SCRIPT 28: DATASET-SPECIFIC PREPROCESSING
# E-NOSE RESEARCH PROJECT | DS01 - DS08
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import re
import json
import shutil
import warnings

warnings.filterwarnings("ignore")

# ------------------------------------------------------------
# 1. PATH CONFIGURATION
# ------------------------------------------------------------

ROOT = Path("D:/R_Research/Project/outputs/23_preprocessing")

OUT = Path(
    "D:/R_Research/Project/outputs/28_preprocessed"
)

OUT.mkdir(parents=True, exist_ok=True)

manifest = []
errors = []
decisions = []

# ------------------------------------------------------------
# 2. HELPER FUNCTIONS
# ------------------------------------------------------------

def make_folder(dataset):
    path = OUT / dataset
    path.mkdir(parents=True, exist_ok=True)
    return path

def log(dataset, filename, rows, columns, status, note=""):
    manifest.append({
        "Dataset": dataset,
        "File": filename,
        "Rows": rows,
        "Columns": columns,
        "Status": status,
        "Notes": note
    })

def log_error(dataset, filename, error):
    errors.append({
        "Dataset": dataset,
        "File": filename,
        "Error": str(error)
    })

def read_csv_safe(file):
    return pd.read_csv(
        file,
        encoding="utf-8-sig",
        low_memory=False
    )

# ============================================================
# DS01 - CALIBRATION CHEMICALS
# Preserve all original channels and metadata
# ============================================================

print("\nPROCESSING DS01")

folder = ROOT / "DS01"
output = make_folder("DS01")

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = read_csv_safe(file)

            # Preserve original 56 columns.
            # Sensor and metadata identities are not guessed.
            df.insert(0, "Sample_ID", file.stem)

            df.to_csv(
                output / file.name,
                index=False,
                encoding="utf-8-sig"
            )

            log(
                "DS01",
                file.name,
                len(df),
                len(df.columns),
                "PRESERVED",
                "Original channels retained"
            )

        except Exception as e:
            log_error("DS01", file.name, e)

# ============================================================
# DS02 - BEEF CUTS
# Preserve sensor measurements, TVC and original labels
# ============================================================

print("\nPROCESSING DS02")

folder = ROOT / "DS02"
output = make_folder("DS02")

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = read_csv_safe(file)

            df.insert(0, "Sample_ID", file.stem)

            df.to_csv(
                output / file.name,
                index=False,
                encoding="utf-8-sig"
            )

            log(
                "DS02",
                file.name,
                len(df),
                len(df.columns),
                "PRESERVED",
                "Original sensor and label columns retained"
            )

        except Exception as e:
            log_error("DS02", file.name, e)

# ============================================================
# DS03 - MIXED EXPLOSIVES
# Preserve original 3D NPY arrays
# ============================================================

print("\nPROCESSING DS03")

folder = ROOT / "DS03"
output = make_folder("DS03")

if folder.exists():

    for file in folder.glob("*.npy"):

        try:
            arr = np.load(file, allow_pickle=False)

            # Preserve original dimensionality.
            # No flattening or channel deletion.
            np.save(
                output / file.name,
                arr,
                allow_pickle=False
            )

            log(
                "DS03",
                file.name,
                arr.shape[0] if arr.ndim > 0 else 1,
                arr.shape[1] if arr.ndim > 1 else 1,
                "PRESERVED_3D",
                f"Shape={arr.shape}; dtype={arr.dtype}"
            )

        except Exception as e:
            log_error("DS03", file.name, e)

# ============================================================
# DS04 - FRUITS AND VEGETABLES
# Parse sensor values into numeric columns
# Preserve original metadata and labels
# ============================================================

print("\nPROCESSING DS04")

folder = ROOT / "DS04"
output = make_folder("DS04")

def parse_sensor_value(value):

    if pd.isna(value):
        return []

    numbers = re.findall(
        r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?",
        str(value)
    )

    return [float(x) for x in numbers]

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = read_csv_safe(file)

            if "value" in df.columns:

                raw_values = df["value"].copy()

                parsed = raw_values.apply(
                    parse_sensor_value
                )

                width = max(
                    (len(x) for x in parsed),
                    default=0
                )

                if width > 0:

                    numeric_values = pd.DataFrame(
                        parsed.tolist(),
                        columns=[
                            f"Sensor_Value_{i+1}"
                            for i in range(width)
                        ],
                        index=df.index
                    )

                    df = pd.concat(
                        [
                            df.drop(columns=["value"]),
                            numeric_values
                        ],
                        axis=1
                    )

                df["Original_Value"] = raw_values.astype(
                    "string"
                )

            df.insert(0, "Sample_ID", file.stem)

            df.to_csv(
                output / file.name,
                index=False,
                encoding="utf-8-sig"
            )

            log(
                "DS04",
                file.name,
                len(df),
                len(df.columns),
                "PARSED",
                "Sensor values converted to numeric columns"
            )

        except Exception as e:
            log_error("DS04", file.name, e)

# ============================================================
# DS05 - SPIKING NEURAL NETWORK
# Preserve reconstructed 2-row header structure
# ============================================================

print("\nPROCESSING DS05")

folder = ROOT / "DS05"
output = make_folder("DS05")

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = read_csv_safe(file)

            # Group identity remains encoded in column names.
            # Do not infer class or concentration labels.
            df.insert(0, "Sample_Index", np.arange(len(df)))

            df.to_csv(
                output / file.name,
                index=False,
                encoding="utf-8-sig"
            )

            log(
                "DS05",
                file.name,
                len(df),
                len(df.columns),
                "PRESERVED",
                "Group and sensor identifiers retained"
            )

        except Exception as e:
            log_error("DS05", file.name, e)

# ============================================================
# DS06 - NH3H2 GAS MIXTURE
# Retain gas concentration and original label columns
# ============================================================

print("\nPROCESSING DS06")

folder = ROOT / "DS06"
output = make_folder("DS06")

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = read_csv_safe(file)

            df.to_csv(
                output / file.name,
                index=False,
                encoding="utf-8-sig"
            )

            log(
                "DS06",
                file.name,
                len(df),
                len(df.columns),
                "PRESERVED",
                "Original concentration and label fields retained"
            )

        except Exception as e:
            log_error("DS06", file.name, e)

# ============================================================
# DS07 - THERMAL MODULATION
# Preserve data and label files separately
# ============================================================

print("\nPROCESSING DS07")

folder = ROOT / "DS07"
output = make_folder("DS07")

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = read_csv_safe(file)

            role = (
                "LABEL"
                if "label" in file.stem.lower()
                else "DATA_OR_UNIDENTIFIED"
            )

            df.to_csv(
                output / file.name,
                index=False,
                encoding="utf-8-sig"
            )

            log(
                "DS07",
                file.name,
                len(df),
                len(df.columns),
                "PRESERVED",
                f"File role: {role}; pairing not assumed"
            )

        except Exception as e:
            log_error("DS07", file.name, e)

# ============================================================
# DS08 - PORK ADULTERATION
# Preserve individual samples and original 60/120 lengths
# ============================================================

print("\nPROCESSING DS08")

folder = ROOT / "DS08"
output = make_folder("DS08")

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = read_csv_safe(file)

            df.insert(0, "Sample_ID", file.stem)

            df.to_csv(
                output / file.name,
                index=False,
                encoding="utf-8-sig"
            )

            log(
                "DS08",
                file.name,
                len(df),
                len(df.columns),
                "PRESERVED",
                "Original sample length and sensor values retained"
            )

        except Exception as e:
            log_error("DS08", file.name, e)

# ============================================================
# 3. EXPORT PROCESSING MANIFEST
# ============================================================

manifest_df = pd.DataFrame(manifest)

manifest_df.to_csv(
    OUT / "28A_preprocessing_manifest.csv",
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# 4. EXPORT ERROR LOG
# ============================================================

pd.DataFrame(
    errors,
    columns=["Dataset", "File", "Error"]
).to_csv(
    OUT / "28B_preprocessing_errors.csv",
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# 5. DATASET SUMMARY
# ============================================================

if not manifest_df.empty:

    summary = (
        manifest_df.groupby("Dataset")
        .agg(
            Files=("File", "count"),
            Total_Rows=("Rows", "sum"),
            Maximum_Columns=("Columns", "max")
        )
        .reset_index()
    )

    summary.to_csv(
        OUT / "28C_preprocessing_summary.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nDATASET SUMMARY")
    print(summary.to_string(index=False))

# ============================================================
# 6. FINAL REPORT
# ============================================================

print("\n============================================")
print("SCRIPT 28 COMPLETED")
print("============================================")
print("Processed files:", len(manifest))
print("Errors:", len(errors))
print("Output directory:", OUT)
print("============================================")
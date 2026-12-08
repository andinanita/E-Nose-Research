
# ============================================================
# SCRIPT 18: DATA VALIDATION & LABEL MAPPING
# E-NOSE MULTI-DATASET PROJECT
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import h5py
import json
import re
import zipfile
import warnings

warnings.filterwarnings("ignore")

ROOT = Path("D:/SPS/Datasets")
OUT = Path("D:/R_Research/Project/outputs/18_validation")

OUT.mkdir(parents=True, exist_ok=True)

results = []
column_mapping = []
sample_mapping = []
errors = []

def record(dataset, file, category, details):
    results.append({
        "Dataset": dataset,
        "File": str(file),
        "Category": category,
        "Details": str(details)
    })

# ============================================================
# DS01: CALIBRATION CHEMICALS
# ============================================================

def audit_ds01(folder):

    files = list(folder.rglob("*.txt"))

    for file in files:

        if file.name.lower() == "readme.txt":
            continue

        try:
            df = pd.read_csv(
                file,
                sep=r"\s+",
                header=None,
                engine="python"
            )

            record(
                "DS01",
                file.name,
                "TXT_STRUCTURE",
                {
                    "rows": len(df),
                    "columns": len(df.columns),
                    "expected_columns": 56,
                    "valid_structure": len(df.columns) == 56
                }
            )

        except Exception as e:
            errors.append({
                "Dataset": "DS01",
                "File": str(file),
                "Error": str(e)
            })

# ============================================================
# DS02: BEEF CUTS
# ============================================================

def audit_ds02(folder):

    files = list(folder.rglob("*.xlsx"))

    for file in files:

        try:
            excel = pd.ExcelFile(file)

            for sheet in excel.sheet_names:

                df = pd.read_excel(
                    file,
                    sheet_name=sheet,
                    header=0
                )

                label_candidates = [
                    c for c in df.columns
                    if any(k in str(c).lower()
                           for k in ["label", "class", "tvc"])
                ]

                sensor_candidates = [
                    c for c in df.columns
                    if str(c).upper().startswith("MQ")
                ]

                record(
                    "DS02",
                    file.name,
                    "HEADER_AND_LABEL",
                    {
                        "sheet": sheet,
                        "rows": len(df),
                        "columns": len(df.columns),
                        "label_candidates": label_candidates,
                        "sensor_candidates": sensor_candidates,
                        "missing": int(df.isna().sum().sum())
                    }
                )

        except Exception as e:
            errors.append({
                "Dataset": "DS02",
                "File": str(file),
                "Error": str(e)
            })

# ============================================================
# DS03: MIXED EXPLOSIVES
# ============================================================

def audit_ds03(folder):

    files = list(folder.rglob("*.h5"))

    for file in files:

        try:
            with h5py.File(file, "r") as h5:

                def visitor(name, obj):

                    if isinstance(obj, h5py.Dataset):

                        record(
                            "DS03",
                            file.name,
                            "HDF5_STRUCTURE",
                            {
                                "internal_path": name,
                                "shape": obj.shape,
                                "dtype": str(obj.dtype),
                                "attributes": dict(obj.attrs),
                                "missing": (
                                    int(np.isnan(obj[:]).sum())
                                    if np.issubdtype(
                                        obj.dtype, np.number
                                    ) else None
                                )
                            }
                        )

                h5.visititems(visitor)

        except Exception as e:
            errors.append({
                "Dataset": "DS03",
                "File": str(file),
                "Error": str(e)
            })

# ============================================================
# DS04: FRUITS AND VEGETABLES
# ============================================================

def audit_ds04(folder):

    files = list(folder.rglob("*.csv"))

    for file in files:

        try:
            df = pd.read_csv(file)

            if "value" not in df.columns:
                continue

            lengths = []

            for value in df["value"].dropna():

                text = str(value).strip()

                numbers = re.findall(
                    r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?",
                    text
                )

                lengths.append(len(numbers))

            record(
                "DS04",
                file.name,
                "SENSOR_VALUE_STRUCTURE",
                {
                    "rows": len(df),
                    "columns": list(df.columns),
                    "label_candidates": [
                        c for c in df.columns
                        if "label" in c.lower()
                    ],
                    "value_lengths": sorted(set(lengths)),
                    "feed_ids": (
                        df["feed_id"].nunique()
                        if "feed_id" in df.columns else None
                    )
                }
            )

        except Exception as e:
            errors.append({
                "Dataset": "DS04",
                "File": str(file),
                "Error": str(e)
            })

# ============================================================
# DS05: SPIKING NEURAL NETWORK
# ============================================================

def audit_ds05(folder):

    files = list(folder.rglob("*.xlsx"))

    for file in files:

        try:
            df = pd.read_excel(
                file,
                header=None
            )

            header_preview = df.iloc[:3].to_dict(
                orient="records"
            )

            record(
                "DS05",
                file.name,
                "MULTIROW_HEADER",
                {
                    "shape": df.shape,
                    "first_three_rows": header_preview,
                    "missing": int(df.isna().sum().sum()),
                    "candidate_label_columns": [
                        i for i in range(df.shape[1])
                        if df.iloc[:, i].nunique(dropna=True) < 30
                    ]
                }
            )

        except Exception as e:
            errors.append({
                "Dataset": "DS05",
                "File": str(file),
                "Error": str(e)
            })

# ============================================================
# DS06: NH3H2
# ============================================================

def audit_ds06(folder):

    files = list(folder.rglob("*.csv"))

    for file in files:

        try:
            df = pd.read_csv(file, header=0)

            record(
                "DS06",
                file.name,
                "HEADER_AND_LABEL",
                {
                    "rows": len(df),
                    "columns": list(df.columns),
                    "label_candidates": [
                        c for c in df.columns
                        if any(k in c.lower()
                               for k in ["label", "gas"])
                    ],
                    "missing": int(df.isna().sum().sum())
                }
            )

        except Exception as e:
            errors.append({
                "Dataset": "DS06",
                "File": str(file),
                "Error": str(e)
            })

# ============================================================
# DS07: THERMAL MODULATION
# ============================================================

def audit_ds07(folder):

    files = list(folder.rglob("*.xlsx"))

    for file in files:

        try:
            excel = pd.ExcelFile(file)

            for sheet in excel.sheet_names:

                df = pd.read_excel(
                    file,
                    sheet_name=sheet,
                    header=None
                )

                record(
                    "DS07",
                    file.name,
                    "THERMAL_DATA_STRUCTURE",
                    {
                        "sheet": sheet,
                        "shape": df.shape,
                        "missing": int(df.isna().sum().sum()),
                        "first_rows": df.head(3).to_json(
                            orient="records"
                        )
                    }
                )

        except Exception as e:
            errors.append({
                "Dataset": "DS07",
                "File": str(file),
                "Error": str(e)
            })

# ============================================================
# DS08: PORK ADULTERATION
# ============================================================

def audit_ds08(folder):

    files = list(folder.rglob("*.csv"))

    for file in files:

        try:
            # Read without header to preserve first observation
            raw = pd.read_csv(
                file,
                header=None
            )

            # Read with header as alternative interpretation
            headed = pd.read_csv(
                file,
                header=0
            )

            sample_mapping.append({
                "Dataset": "DS08",
                "File": file.name,
                "Raw_Rows": len(raw),
                "Raw_Columns": len(raw.columns),
                "Header_Rows": len(headed),
                "Header_Columns": len(headed.columns),
                "First_Row": raw.iloc[0].tolist()
                if len(raw) else None
            })

            record(
                "DS08",
                file.name,
                "HEADER_VALIDATION",
                {
                    "raw_shape": raw.shape,
                    "headed_shape": headed.shape,
                    "raw_first_row": raw.iloc[0].tolist()
                    if len(raw) else None,
                    "raw_missing": int(raw.isna().sum().sum()),
                    "header_missing": int(
                        headed.isna().sum().sum()
                    )
                }
            )

        except Exception as e:
            errors.append({
                "Dataset": "DS08",
                "File": str(file),
                "Error": str(e)
            })

# ============================================================
# RUN ALL EIGHT DATASETS
# ============================================================

print("\nSTARTING SCRIPT 18")
print("VALIDATING ALL DATASETS")

folders = sorted([
    p for p in ROOT.iterdir()
    if p.is_dir()
])

if len(folders) != 8:
    print("WARNING: Found", len(folders), "folders instead of 8")

# Match by dataset folder name
for folder in folders:

    name = folder.name.lower()

    print("\nPROCESSING:", folder.name)

    if "calibration chemicals" in name:
        audit_ds01(folder)

    elif "various beef cuts" in name:
        audit_ds02(folder)

    elif "mixed explosives" in name:
        audit_ds03(folder)

    elif "fruits and vegetables" in name:
        audit_ds04(folder)

    elif "spiking neural network" in name:
        audit_ds05(folder)

    elif "nh3h2" in name:
        audit_ds06(folder)

    elif "staircase thermal" in name:
        audit_ds07(folder)

    elif "pork adulteration" in name:
        audit_ds08(folder)

# ============================================================
# EXPORT RESULTS
# ============================================================

def export(data, filename):

    if data:

        pd.DataFrame(data).to_csv(
            OUT / filename,
            index=False,
            encoding="utf-8-sig"
        )

export(results, "18_validation_results.csv")
export(sample_mapping, "18_sample_mapping.csv")
export(errors, "18_error_log.csv")

print("\n====================================")
print("SCRIPT 18 COMPLETED")
print("Validation records:", len(results))
print("DS08 files checked:", len(sample_mapping))
print("Errors:", len(errors))
print("OUTPUT:", OUT)
print("====================================")
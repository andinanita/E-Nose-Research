
# ============================================================
# SCRIPT 21: PRELIMINARY DATA QUALITY ASSESSMENT
# E-NOSE PROJECT | 8 DATASETS
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import h5py
import json
import warnings

warnings.filterwarnings("ignore")

# ------------------------------------------------------------
# 1. PATH CONFIGURATION
# ------------------------------------------------------------

ROOT = Path("D:/SPS/Datasets")
OUT = Path(
    "D:/R_Research/Project/outputs/21_data_quality"
)

OUT.mkdir(parents=True, exist_ok=True)

if not ROOT.exists():
    raise FileNotFoundError(f"Dataset directory not found: {ROOT}")

# ------------------------------------------------------------
# 2. DATASET IDENTIFICATION
# ------------------------------------------------------------

folders = sorted([
    p for p in ROOT.iterdir()
    if p.is_dir() and not p.name.startswith(".")
])

if len(folders) != 8:
    print(f"WARNING: Found {len(folders)} dataset folders, expected 8.")

dataset_ids = {
    folder: f"DS{i:02d}"
    for i, folder in enumerate(folders, start=1)
}

# ------------------------------------------------------------
# 3. OUTPUT CONTAINERS
# ------------------------------------------------------------

file_audit = []
column_audit = []
dataset_summary = []
hdf5_audit = []
errors = []

def numeric_profile(df, dataset_id, filename):

    for col in df.columns:

        series = df[col]
        numeric = pd.to_numeric(series, errors="coerce")

        column_audit.append({
            "Dataset": dataset_id,
            "File": filename,
            "Column": str(col),
            "Data_Type": str(series.dtype),
            "Total_Values": len(series),
            "Missing": int(series.isna().sum()),
            "Numeric_Values": int(numeric.notna().sum()),
            "Unique_Values": int(series.nunique(dropna=True)),
            "Mean": (
                float(numeric.mean())
                if numeric.notna().any() else None
            ),
            "SD": (
                float(numeric.std())
                if numeric.notna().sum() > 1 else None
            ),
            "Minimum": (
                float(numeric.min())
                if numeric.notna().any() else None
            ),
            "Maximum": (
                float(numeric.max())
                if numeric.notna().any() else None
            )
        })

def register_table(df, dataset_id, path, fmt):

    file_audit.append({
        "Dataset": dataset_id,
        "File": path.name,
        "Format": fmt,
        "Rows": len(df),
        "Columns": len(df.columns),
        "Missing_Total": int(df.isna().sum().sum()),
        "Duplicate_Rows": int(df.duplicated().sum()),
        "Status": "SUCCESS"
    })

    numeric_profile(df, dataset_id, path.name)

# ------------------------------------------------------------
# 4. CSV INSPECTION
# ------------------------------------------------------------

def inspect_csv(path, dataset_id):

    df = None

    for encoding in ["utf-8-sig", "utf-8", "latin1"]:

        try:
            df = pd.read_csv(
                path,
                encoding=encoding,
                low_memory=False
            )
            break

        except Exception:
            continue

    if df is None:
        raise ValueError("Unable to read CSV")

    register_table(df, dataset_id, path, "CSV")

# ------------------------------------------------------------
# 5. TXT INSPECTION
# ------------------------------------------------------------

def inspect_txt(path, dataset_id):

    df = None

    for encoding in ["utf-8", "latin1"]:

        try:
            df = pd.read_csv(
                path,
                sep=r"\s+",
                header=None,
                encoding=encoding,
                engine="python",
                on_bad_lines="error"
            )
            break

        except Exception:
            continue

    if df is None:
        raise ValueError("Unable to read TXT")

    register_table(df, dataset_id, path, "TXT")

# ------------------------------------------------------------
# 6. EXCEL INSPECTION
# ------------------------------------------------------------

def inspect_excel(path, dataset_id):

    excel = pd.ExcelFile(path)

    for sheet in excel.sheet_names:

        df = pd.read_excel(
            path,
            sheet_name=sheet,
            header=None
        )

        file_audit.append({
            "Dataset": dataset_id,
            "File": path.name,
            "Format": "EXCEL",
            "Sheet": sheet,
            "Rows": len(df),
            "Columns": len(df.columns),
            "Missing_Total": int(df.isna().sum().sum()),
            "Duplicate_Rows": int(df.duplicated().sum()),
            "Status": "SUCCESS"
        })

        numeric_profile(
            df,
            dataset_id,
            f"{path.name}::{sheet}"
        )

# ------------------------------------------------------------
# 7. HDF5 INSPECTION
# ------------------------------------------------------------

def inspect_hdf5(path, dataset_id):

    with h5py.File(path, "r") as h5:

        def visitor(name, obj):

            if isinstance(obj, h5py.Dataset):

                record = {
                    "Dataset": dataset_id,
                    "File": path.name,
                    "Internal_Path": name,
                    "Shape": str(obj.shape),
                    "Data_Type": str(obj.dtype)
                }

                if (
                    obj.size > 0
                    and np.issubdtype(obj.dtype, np.number)
                ):

                    values = np.asarray(obj[()])

                    record["Missing"] = int(
                        np.isnan(values).sum()
                    )

                    record["Mean"] = float(
                        np.nanmean(values)
                    )

                    record["SD"] = float(
                        np.nanstd(values)
                    )

                hdf5_audit.append(record)

        h5.visititems(visitor)

    file_audit.append({
        "Dataset": dataset_id,
        "File": path.name,
        "Format": "HDF5",
        "Status": "SUCCESS"
    })

# ------------------------------------------------------------
# 8. PROCESS ALL DATASETS
# ------------------------------------------------------------

print("\nSTARTING DATA QUALITY ASSESSMENT")

for folder, dataset_id in dataset_ids.items():

    print("\n" + "=" * 60)
    print(dataset_id, "-", folder.name)
    print("=" * 60)

    files = sorted(folder.rglob("*"))

    for path in files:

        if not path.is_file():
            continue

        # Exclude operating system and development files
        if (
            "__MACOSX" in path.parts
            or path.name.startswith("._")
            or ".idea" in path.parts
            or path.name == ".DS_Store"
        ):
            continue

        ext = path.suffix.lower()

        try:

            if ext == ".csv":
                inspect_csv(path, dataset_id)

            elif ext == ".txt":
                inspect_txt(path, dataset_id)

            elif ext in [".xlsx", ".xls"]:
                inspect_excel(path, dataset_id)

            elif ext in [".h5", ".hdf5"]:
                inspect_hdf5(path, dataset_id)

        except Exception as e:

            errors.append({
                "Dataset": dataset_id,
                "File": str(path),
                "Error": str(e)
            })

            print("ERROR:", path.name, str(e)[:120])

# ------------------------------------------------------------
# 9. DATASET SUMMARY
# ------------------------------------------------------------

audit_df = pd.DataFrame(file_audit)

if not audit_df.empty:

    for dataset_id in dataset_ids.values():

        subset = audit_df[
            audit_df["Dataset"] == dataset_id
        ]

        dataset_summary.append({
            "Dataset": dataset_id,
            "Inspected_Records": len(subset),
            "Total_Rows": (
                pd.to_numeric(
                    subset.get("Rows", pd.Series(dtype=float)),
                    errors="coerce"
                ).sum()
            ),
            "Missing_Total": (
                pd.to_numeric(
                    subset.get(
                        "Missing_Total",
                        pd.Series(dtype=float)
                    ),
                    errors="coerce"
                ).sum()
            ),
            "Failed_Files": len([
                e for e in errors
                if e["Dataset"] == dataset_id
            ])
        })

# ------------------------------------------------------------
# 10. EXPORT RESULTS
# ------------------------------------------------------------

def export(data, filename):

    if data:

        pd.DataFrame(data).to_csv(
            OUT / filename,
            index=False,
            encoding="utf-8-sig"
        )

export(file_audit, "21A_file_quality_audit.csv")
export(column_audit, "21B_column_quality_profile.csv")
export(dataset_summary, "21C_dataset_quality_summary.csv")
export(hdf5_audit, "21D_hdf5_quality_audit.csv")
export(errors, "21E_error_log.csv")

# ------------------------------------------------------------
# 11. FINAL SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("DATA QUALITY ASSESSMENT COMPLETED")
print("=" * 60)

print("Dataset folders:", len(dataset_ids))
print("Inspected records:", len(file_audit))
print("Column profiles:", len(column_audit))
print("HDF5 objects:", len(hdf5_audit))
print("Errors:", len(errors))

print("\nDATASET SUMMARY:")

if dataset_summary:
    print(pd.DataFrame(dataset_summary).to_string(index=False))

print("\nOUTPUT DIRECTORY:")
print(OUT)

print("\nSCRIPT 21 FINISHED!")
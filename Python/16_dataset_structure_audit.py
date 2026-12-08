
# ============================================================
# SCRIPT 16: DATASET STRUCTURE AUDIT
# Project: E-Nose Multi-Dataset Analysis
# Language: Python
# ============================================================

from pathlib import Path
import pandas as pd
import json
import csv
import warnings

warnings.filterwarnings("ignore")

# ROOT DIRECTORY
ROOT = Path("D:/SPS/Datasets")

# OUTPUT DIRECTORY
OUT = Path("D:/R_Research/Project/outputs/16_structure_audit")
OUT.mkdir(parents=True, exist_ok=True)

# DATASET FOLDERS
datasets = sorted([p for p in ROOT.iterdir() if p.is_dir()])

# RESULTS
file_results = []
column_results = []
sheet_results = []
text_results = []
h5_results = []

def read_table(path):
    """Read CSV using common encoding and delimiter fallbacks."""
    for encoding in ["utf-8", "utf-8-sig", "latin1"]:
        try:
            return pd.read_csv(
                path,
                sep=None,
                engine="python",
                encoding=encoding,
                on_bad_lines="warn"
            )
        except Exception:
            continue
    return None

def inspect_csv(path, dataset_name):
    df = read_table(path)

    if df is None:
        return

    file_results.append({
        "Dataset": dataset_name,
        "File": path.name,
        "Format": "CSV",
        "Rows": len(df),
        "Columns": len(df.columns),
        "Missing_Total": int(df.isna().sum().sum()),
        "Duplicate_Rows": int(df.duplicated().sum()),
        "Read_Status": "Success"
    })

    for col in df.columns:
        column_results.append({
            "Dataset": dataset_name,
            "File": path.name,
            "Column": str(col),
            "Data_Type": str(df[col].dtype),
            "Missing": int(df[col].isna().sum()),
            "Unique_Values": int(df[col].nunique())
        })

def inspect_excel(path, dataset_name):
    try:
        excel = pd.ExcelFile(path)

        for sheet in excel.sheet_names:
            df = pd.read_excel(path, sheet_name=sheet)

            sheet_results.append({
                "Dataset": dataset_name,
                "File": path.name,
                "Sheet": sheet,
                "Rows": len(df),
                "Columns": len(df.columns),
                "Missing_Total": int(df.isna().sum().sum())
            })

            file_results.append({
                "Dataset": dataset_name,
                "File": path.name,
                "Format": "XLSX",
                "Rows": len(df),
                "Columns": len(df.columns),
                "Missing_Total": int(df.isna().sum().sum()),
                "Duplicate_Rows": int(df.duplicated().sum()),
                "Read_Status": "Success"
            })

            for col in df.columns:
                column_results.append({
                    "Dataset": dataset_name,
                    "File": path.name,
                    "Column": str(col),
                    "Data_Type": str(df[col].dtype),
                    "Missing": int(df[col].isna().sum()),
                    "Unique_Values": int(df[col].nunique())
                })

    except Exception as e:
        file_results.append({
            "Dataset": dataset_name,
            "File": path.name,
            "Format": "XLSX",
            "Rows": None,
            "Columns": None,
            "Missing_Total": None,
            "Duplicate_Rows": None,
            "Read_Status": str(e)
        })

def inspect_txt(path, dataset_name):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines = [next(f, "").rstrip() for _ in range(8)]

        text_results.append({
            "Dataset": dataset_name,
            "File": path.name,
            "Line_Count": sum(1 for _ in open(
                path, encoding="utf-8", errors="replace"
            )),
            "First_Line": lines[0],
            "Preview": " | ".join(lines[:5])
        })

    except Exception as e:
        print("TXT ERROR:", path.name, e)

def inspect_h5(path, dataset_name):
    try:
        import h5py

        with h5py.File(path, "r") as f:
            def visitor(name, obj):
                if isinstance(obj, h5py.Dataset):
                    h5_results.append({
                        "Dataset": dataset_name,
                        "File": path.name,
                        "Internal_Path": name,
                        "Shape": str(obj.shape),
                        "Data_Type": str(obj.dtype)
                    })

            f.visititems(visitor)

    except Exception as e:
        print("HDF5 ERROR:", path.name, e)

print("\nSTARTING STRUCTURE AUDIT")
print("Dataset folders:", len(datasets))

# PROCESS ALL DATASETS
for dataset in datasets:

    name = dataset.name

    print("\nProcessing:", name)

    files = [
        p for p in dataset.rglob("*")
        if p.is_file()
        and not any(part.startswith(".") for part in p.parts)
    ]

    for path in files:

        ext = path.suffix.lower()

        if ext == ".csv":
            inspect_csv(path, name)

        elif ext in [".xlsx", ".xls"]:
            inspect_excel(path, name)

        elif ext == ".txt":
            inspect_txt(path, name)

        elif ext == ".h5":
            inspect_h5(path, name)

# SAVE OUTPUTS
def save_csv(data, filename):
    if data:
        pd.DataFrame(data).to_csv(
            OUT / filename,
            index=False,
            encoding="utf-8-sig"
        )

save_csv(file_results, "file_structure.csv")
save_csv(column_results, "column_profile.csv")
save_csv(sheet_results, "excel_sheet_profile.csv")
save_csv(text_results, "txt_profile.csv")
save_csv(h5_results, "hdf5_profile.csv")

# SUMMARY
print("\n========== AUDIT SUMMARY ==========")

if file_results:
    summary = pd.DataFrame(file_results)

    print(summary.groupby(
        ["Format", "Read_Status"],
        dropna=False
    ).size())

    print("\nTotal inspected files:", len(summary))

print("\nOUTPUT DIRECTORY:")
print(OUT)

print("\nDATASET STRUCTURE AUDIT COMPLETED!")
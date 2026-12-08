
# ============================================================
# SCRIPT 17B: COMPLETE DEEP INSPECTION - 8 DATASETS
# Project: E-Nose Multi-Dataset Analysis
# Language: Python
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import zipfile
import h5py
import json
import warnings

warnings.filterwarnings("ignore")

# ------------------------------------------------------------
# 1. DIRECTORIES
# ------------------------------------------------------------

ROOT = Path("D:/SPS/Datasets")

OUT = Path(
    "D:/R_Research/Project/outputs/17B_complete_audit"
)

OUT.mkdir(parents=True, exist_ok=True)

if not ROOT.exists():
    raise FileNotFoundError(f"Dataset folder not found: {ROOT}")

# ------------------------------------------------------------
# 2. RESULT CONTAINERS
# ------------------------------------------------------------

file_results = []
table_results = []
column_results = []
sheet_results = []
txt_results = []
hdf5_results = []
zip_results = []
error_results = []

# ------------------------------------------------------------
# 3. CSV INSPECTION
# ------------------------------------------------------------

def inspect_csv(path, dataset):

    df = None
    used_encoding = None

    for encoding in ["utf-8-sig", "utf-8", "latin1"]:

        try:
            df = pd.read_csv(
                path,
                header=None,
                encoding=encoding,
                low_memory=False,
                on_bad_lines="warn"
            )

            used_encoding = encoding
            break

        except Exception:
            continue

    if df is None:
        raise ValueError("CSV could not be read")

    file_results.append({
        "Dataset": dataset,
        "File": str(path),
        "Format": "CSV",
        "Rows": len(df),
        "Columns": len(df.columns),
        "Size_KB": round(path.stat().st_size / 1024, 2),
        "Status": "Success"
    })

    table_results.append({
        "Dataset": dataset,
        "File": str(path),
        "Shape": str(df.shape),
        "Encoding": used_encoding,
        "Missing_Total": int(df.isna().sum().sum()),
        "Duplicate_Rows": int(df.duplicated().sum()),
        "First_5_Rows": df.head(5).to_json(
            orient="records",
            force_ascii=False
        )
    })

    for col in df.columns:

        column_results.append({
            "Dataset": dataset,
            "File": str(path),
            "Column_Position": int(col),
            "Data_Type": str(df[col].dtype),
            "Missing": int(df[col].isna().sum()),
            "Unique_Values": int(df[col].nunique()),
            "First_Value": str(df[col].iloc[0])
            if len(df) else None
        })

# ------------------------------------------------------------
# 4. EXCEL INSPECTION
# ------------------------------------------------------------

def inspect_excel(path, dataset):

    excel = pd.ExcelFile(path)

    for sheet in excel.sheet_names:

        df = pd.read_excel(
            path,
            sheet_name=sheet,
            header=None
        )

        sheet_results.append({
            "Dataset": dataset,
            "File": str(path),
            "Sheet": sheet,
            "Rows": len(df),
            "Columns": len(df.columns),
            "Missing_Total": int(df.isna().sum().sum()),
            "First_5_Rows": df.head(5).to_json(
                orient="records",
                force_ascii=False
            )
        })

        file_results.append({
            "Dataset": dataset,
            "File": str(path),
            "Format": "EXCEL",
            "Rows": len(df),
            "Columns": len(df.columns),
            "Size_KB": round(path.stat().st_size / 1024, 2),
            "Status": "Success"
        })

        for col in df.columns:

            column_results.append({
                "Dataset": dataset,
                "File": str(path),
                "Column_Position": int(col),
                "Data_Type": str(df[col].dtype),
                "Missing": int(df[col].isna().sum()),
                "Unique_Values": int(df[col].nunique()),
                "First_Value": str(df[col].iloc[0])
                if len(df) else None
            })

# ------------------------------------------------------------
# 5. TXT INSPECTION
# ------------------------------------------------------------

def inspect_txt(path, dataset):

    with open(
        path,
        "r",
        encoding="utf-8",
        errors="replace"
    ) as f:

        preview = [next(f, "").rstrip("\n") for _ in range(8)]

    with open(
        path,
        "r",
        encoding="utf-8",
        errors="replace"
    ) as f:

        line_count = sum(1 for _ in f)

    txt_results.append({
        "Dataset": dataset,
        "File": str(path),
        "Line_Count": line_count,
        "First_Line": preview[0],
        "Preview": " | ".join(preview[:5])
    })

    file_results.append({
        "Dataset": dataset,
        "File": str(path),
        "Format": "TXT",
        "Rows": line_count,
        "Columns": None,
        "Size_KB": round(path.stat().st_size / 1024, 2),
        "Status": "Success"
    })

# ------------------------------------------------------------
# 6. HDF5 INSPECTION
# ------------------------------------------------------------

def inspect_hdf5(path, dataset):

    with h5py.File(path, "r") as f:

        def visitor(name, obj):

            if isinstance(obj, h5py.Dataset):

                preview = np.asarray(obj[()])

                hdf5_results.append({
                    "Dataset": dataset,
                    "File": str(path),
                    "Internal_Path": name,
                    "Shape": str(obj.shape),
                    "Data_Type": str(obj.dtype),
                    "Attributes": str(dict(obj.attrs)),
                    "Preview": str(preview.reshape(-1)[:10])
                })

        f.visititems(visitor)

    file_results.append({
        "Dataset": dataset,
        "File": str(path),
        "Format": "HDF5",
        "Rows": None,
        "Columns": None,
        "Size_KB": round(path.stat().st_size / 1024, 2),
        "Status": "Success"
    })

# ------------------------------------------------------------
# 7. ZIP INSPECTION
# ------------------------------------------------------------

def inspect_zip(path, dataset):

    with zipfile.ZipFile(path, "r") as archive:

        members = archive.infolist()

        for item in members:

            if item.is_dir():
                continue

            zip_results.append({
                "Dataset": dataset,
                "Archive": str(path),
                "Internal_File": item.filename,
                "Size_KB": round(item.file_size / 1024, 2),
                "Extension": Path(item.filename).suffix.lower()
            })

    file_results.append({
        "Dataset": dataset,
        "File": str(path),
        "Format": "ZIP",
        "Rows": None,
        "Columns": None,
        "Size_KB": round(path.stat().st_size / 1024, 2),
        "Status": "Archive inspected"
    })

# ------------------------------------------------------------
# 8. PROCESS ALL EIGHT DATASET FOLDERS
# ------------------------------------------------------------

dataset_dirs = sorted([
    p for p in ROOT.iterdir()
    if p.is_dir()
])

print("\nTOTAL DATASET FOLDERS:", len(dataset_dirs))

if len(dataset_dirs) != 8:
    print("WARNING: Expected 8 folders, found:", len(dataset_dirs))

for index, folder in enumerate(dataset_dirs, start=1):

    dataset = folder.name

    print("\n" + "=" * 65)
    print(f"DATASET {index}/8: {dataset}")
    print("=" * 65)

    files = sorted([
        p for p in folder.rglob("*")
        if p.is_file()
        and not any(part.startswith(".") for part in p.parts)
    ])

    for path in files:

        ext = path.suffix.lower()

        try:

            if ext == ".csv":
                inspect_csv(path, dataset)

            elif ext in [".xlsx", ".xls"]:
                inspect_excel(path, dataset)

            elif ext == ".txt":
                inspect_txt(path, dataset)

            elif ext in [".h5", ".hdf5"]:
                inspect_hdf5(path, dataset)

            elif ext == ".zip":
                inspect_zip(path, dataset)

        except Exception as e:

            error_results.append({
                "Dataset": dataset,
                "File": str(path),
                "Error": str(e)
            })

            print("ERROR:", path.name, str(e)[:150])

# ------------------------------------------------------------
# 9. SAVE OUTPUTS
# ------------------------------------------------------------

def save_csv(data, filename):

    if data:

        pd.DataFrame(data).to_csv(
            OUT / filename,
            index=False,
            encoding="utf-8-sig"
        )

save_csv(file_results, "17B_file_inventory.csv")
save_csv(table_results, "17B_table_profile.csv")
save_csv(column_results, "17B_column_profile.csv")
save_csv(sheet_results, "17B_excel_sheet_profile.csv")
save_csv(txt_results, "17B_txt_profile.csv")
save_csv(hdf5_results, "17B_hdf5_profile.csv")
save_csv(zip_results, "17B_zip_contents.csv")
save_csv(error_results, "17B_error_log.csv")

# ------------------------------------------------------------
# 10. FINAL SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("COMPLETE DEEP INSPECTION SUMMARY")
print("=" * 65)

summary = pd.DataFrame(file_results)

if not summary.empty:

    print("\nFILES BY DATASET:")
    print(
        summary.groupby("Dataset").size().to_string()
    )

    print("\nFILES BY FORMAT:")
    print(
        summary.groupby("Format").size().to_string()
    )

print("\nTotal inspected files:", len(file_results))
print("Total CSV profiles:", len(table_results))
print("Total Excel sheets:", len(sheet_results))
print("Total TXT files:", len(txt_results))
print("Total HDF5 datasets:", len(hdf5_results))
print("Total ZIP members:", len(zip_results))
print("Total errors:", len(error_results))

print("\nOUTPUT DIRECTORY:")
print(OUT)

print("\nSCRIPT 17B COMPLETED!")
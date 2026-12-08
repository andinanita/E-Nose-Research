
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path("D:/SPS/Datasets")
OUT = Path("D:/R_Research/Project/outputs/22_targeted_validation")
OUT.mkdir(parents=True, exist_ok=True)

reports = []

def find_folder(keyword):
    return next(
        p for p in ROOT.iterdir()
        if p.is_dir() and keyword in p.name.lower()
    )

# ============================================================
# DS01 - EXCLUDE README FROM SENSOR DATA
# ============================================================

folder = find_folder("calibration chemicals")

for file in folder.rglob("*.txt"):

    if file.name.lower() == "readme.txt":
        reports.append({
            "Dataset": "DS01",
            "File": file.name,
            "Finding": "Documentation file excluded from sensor data"
        })

# ============================================================
# DS04 - LOCATE MISSING VALUES
# ============================================================

folder = find_folder("fruits and vegetables")

for file in folder.rglob("*.csv"):

    df = pd.read_csv(file)

    missing = df.isna().stack()
    positions = missing[missing].index.tolist()

    for row, col in positions:
        reports.append({
            "Dataset": "DS04",
            "File": file.name,
            "Finding": "Missing value",
            "Row": row,
            "Column": col
        })

# ============================================================
# DS05 - INSPECT HEADER AND ACTUAL DATA
# ============================================================

folder = find_folder("spiking neural network")

for file in folder.rglob("*.xlsx"):

    df = pd.read_excel(file, header=None)

    for row in range(min(5, len(df))):

        reports.append({
            "Dataset": "DS05",
            "File": file.name,
            "Finding": "Header and data boundary inspection",
            "Row": row,
            "Values": str(df.iloc[row].tolist())[:1500]
        })

    # Check missing values after first two header rows
    data = df.iloc[2:].copy()

    reports.append({
        "Dataset": "DS05",
        "File": file.name,
        "Finding": "Actual measurement missing values",
        "Missing": int(data.isna().sum().sum()),
        "Rows": len(data),
        "Columns": len(data.columns)
    })

# ============================================================
# DS03 - HDF5 DIMENSION VALIDATION
# ============================================================

import h5py

folder = find_folder("mixed explosives")

for file in folder.rglob("*.h5"):

    with h5py.File(file, "r") as h5:

        def visitor(name, obj):

            if isinstance(obj, h5py.Dataset):

                reports.append({
                    "Dataset": "DS03",
                    "File": file.name,
                    "Finding": "HDF5 dimensions",
                    "Internal_Path": name,
                    "Shape": str(obj.shape),
                    "Dtype": str(obj.dtype)
                })

        h5.visititems(visitor)

# ============================================================
# DS07 - SHEET STRUCTURE
# ============================================================

folder = find_folder("staircase thermal")

for file in folder.rglob("*.xlsx"):

    excel = pd.ExcelFile(file)

    for sheet in excel.sheet_names:

        df = pd.read_excel(file, sheet_name=sheet, header=None)

        reports.append({
            "Dataset": "DS07",
            "File": file.name,
            "Finding": "Excel sheet structure",
            "Sheet": sheet,
            "Rows": len(df),
            "Columns": len(df.columns),
            "Missing": int(df.isna().sum().sum()),
            "First_Rows": str(
                df.head(3).values.tolist()
            )[:1500]
        })

# ============================================================
# EXPORT
# ============================================================

pd.DataFrame(reports).to_csv(
    OUT / "22_targeted_validation_results.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nTARGETED VALIDATION COMPLETED")
print("Total findings:", len(reports))
print("Output:", OUT)
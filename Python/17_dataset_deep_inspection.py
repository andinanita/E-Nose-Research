
# ============================================================
# SCRIPT 17: DATASET DEEP INSPECTION
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import h5py
import json

ROOT = Path("D:/SPS/Datasets")
OUT = Path("D:/R_Research/Project/outputs/17_deep_inspection")

OUT.mkdir(parents=True, exist_ok=True)

report = []

def inspect_excel(path):
    xls = pd.ExcelFile(path)

    for sheet in xls.sheet_names:
        df = pd.read_excel(path, sheet_name=sheet, header=None)

        print(f"\nEXCEL: {path.name} | {sheet}")
        print(df.head(5).to_string(index=False))

        report.append({
            "File": str(path),
            "Sheet": sheet,
            "Shape": str(df.shape),
            "First_Rows": df.head(5).to_json(
                orient="records", force_ascii=False
            )
        })

def inspect_csv(path):
    df = pd.read_csv(path, header=None)

    print(f"\nCSV: {path.name}")
    print("Shape:", df.shape)
    print(df.head(5).to_string(index=False))

    report.append({
        "File": str(path),
        "Sheet": "",
        "Shape": str(df.shape),
        "First_Rows": df.head(5).to_json(
            orient="records", force_ascii=False
        )
    })

def inspect_hdf5(path):
    with h5py.File(path, "r") as f:

        def visitor(name, obj):
            if isinstance(obj, h5py.Dataset):

                print("\nHDF5:", name)
                print("Shape:", obj.shape)
                print("Type:", obj.dtype)

                preview = obj[0].tolist() if len(obj.shape) else obj[()]

                report.append({
                    "File": str(path),
                    "Sheet": name,
                    "Shape": str(obj.shape),
                    "First_Rows": str(preview)[:2000]
                })

        f.visititems(visitor)

# TARGET DATASETS
targets = [
    "Dataset for electronic nose from various beef cuts",
    "Mixed explosives dataset",
    "Multi-Task Spiking Neural Network for Simultaneous Vapor Recognition and Concentration Estimation",
    "NH3H2 Gas mixture dataset for Electronic Nose system",
    "Staircase thermal modulation artificial OB dataset",
    "The dataset for pork adulteration from electronic nose system"
]

for dataset_name in targets:

    folder = ROOT / dataset_name

    print("\n" + "=" * 65)
    print("DATASET:", dataset_name)
    print("=" * 65)

    if not folder.exists():
        print("Folder not found")
        continue

    # Avoid repeatedly printing hundreds of similar files
    files = list(folder.rglob("*"))

    if "beef cuts" in dataset_name.lower():
        files = [p for p in files if p.suffix.lower() == ".xlsx"][:1]

    elif "pork adulteration" in dataset_name.lower():
        files = [
            p for p in files
            if p.suffix.lower() == ".csv"
        ][:3]

    elif "explosives" in dataset_name.lower():
        files = [
            p for p in files
            if p.suffix.lower() == ".h5"
        ]

    elif "fruits" in dataset_name.lower():
        files = [
            p for p in files
            if p.suffix.lower() == ".csv"
        ][:3]

    for path in files:

        try:
            if path.suffix.lower() in [".xlsx", ".xls"]:
                inspect_excel(path)

            elif path.suffix.lower() == ".csv":
                inspect_csv(path)

            elif path.suffix.lower() == ".h5":
                inspect_hdf5(path)

        except Exception as e:
            print("ERROR:", path.name, e)

# SAVE REPORT
pd.DataFrame(report).to_json(
    OUT / "17_deep_inspection.json",
    orient="records",
    indent=2,
    force_ascii=False
)

print("\nDEEP INSPECTION COMPLETED!")
print("Output:", OUT)
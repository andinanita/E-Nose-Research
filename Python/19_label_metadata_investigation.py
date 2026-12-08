
# ============================================================
# SCRIPT 19: LABEL AND METADATA INVESTIGATION
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path("D:/SPS/Datasets")
OUT = Path("D:/R_Research/Project/outputs/19_metadata")

OUT.mkdir(parents=True, exist_ok=True)

reports = []

def find_folder(keyword):
    return next(
        (p for p in ROOT.iterdir()
         if p.is_dir() and keyword in p.name.lower()),
        None
    )

def save_report(data, filename):
    if data:
        pd.DataFrame(data).to_csv(
            OUT / filename,
            index=False,
            encoding="utf-8-sig"
        )

# ------------------------------------------------------------
# DS04
# ------------------------------------------------------------

folder = find_folder("fruits and vegetables")
ds04 = []

if folder:
    for file in folder.rglob("*.csv"):
        try:
            df = pd.read_csv(file)

            ds04.append({
                "File": file.name,
                "Rows": len(df),
                "Feed_ID": (
                    str(df["feed_id"].dropna().unique().tolist())
                    if "feed_id" in df else None
                ),
                "Labels": (
                    str(df["label"].value_counts(dropna=False).to_dict())
                    if "label" in df else None
                ),
                "Missing_Label": (
                    int(df["label"].isna().sum())
                    if "label" in df else None
                )
            })

        except Exception as e:
            reports.append({"Dataset": "DS04", "Error": str(e)})

save_report(ds04, "19_DS04_label_distribution.csv")

# ------------------------------------------------------------
# DS05
# ------------------------------------------------------------

folder = find_folder("spiking neural network")
ds05 = []

if folder:
    for file in folder.rglob("*.xlsx"):
        df = pd.read_excel(file, header=None)

        for col in range(df.shape[1]):
            ds05.append({
                "Column": col,
                "Group": str(df.iloc[0, col]),
                "Sensor": str(df.iloc[1, col]),
                "First_Value": str(df.iloc[2, col]),
                "Non_Missing": int(df.iloc[2:, col].notna().sum())
            })

save_report(ds05, "19_DS05_sensor_mapping.csv")

# ------------------------------------------------------------
# DS06
# ------------------------------------------------------------

folder = find_folder("nh3h2")
ds06 = []

if folder:
    for file in folder.rglob("*.csv"):
        df = pd.read_csv(file)

        for col in df.columns:
            ds06.append({
                "Column": col,
                "Data_Type": str(df[col].dtype),
                "Unique_Values": int(df[col].nunique()),
                "Missing": int(df[col].isna().sum()),
                "Value_Preview": str(
                    df[col].dropna().unique()[:15].tolist()
                )
            })

save_report(ds06, "19_DS06_label_metadata.csv")

# ------------------------------------------------------------
# DS07
# ------------------------------------------------------------

folder = find_folder("staircase thermal")
ds07 = []

if folder:
    label_file = next(
        (p for p in folder.rglob("*.xlsx")
         if "label" in p.name.lower()),
        None
    )

    if label_file:
        df = pd.read_excel(label_file, header=None)

        ds07.append({
            "File": label_file.name,
            "Rows": len(df),
            "Columns": len(df.columns),
            "Label_Distribution": str(
                df.iloc[:, 0].value_counts(dropna=False).to_dict()
            ),
            "Unique_Labels": str(
                df.iloc[:, 0].dropna().unique().tolist()
            )
        })

save_report(ds07, "19_DS07_label_distribution.csv")

# ------------------------------------------------------------
# DS08
# ------------------------------------------------------------

folder = find_folder("pork adulteration")
ds08 = []

if folder:
    for file in folder.rglob("*.csv"):

        if "__MACOSX" in file.parts or file.name.startswith("._"):
            continue

        # Extract sample ID from filename
        sample_id = file.stem.split("_")[0]

        df = pd.read_csv(file, header=None)

        ds08.append({
            "File": file.name,
            "Sample_ID": sample_id,
            "Rows": len(df),
            "Columns": len(df.columns),
            "First_Values": str(
                df.iloc[0].tolist()
            ) if len(df) else None
        })

save_report(ds08, "19_DS08_sample_metadata.csv")

# ------------------------------------------------------------
# FINAL
# ------------------------------------------------------------

print("\nSCRIPT 19 COMPLETED")
print("DS04:", len(ds04))
print("DS05:", len(ds05))
print("DS06:", len(ds06))
print("DS07:", len(ds07))
print("DS08:", len(ds08))
print("OUTPUT:", OUT)
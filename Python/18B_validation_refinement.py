
# ============================================================
# SCRIPT 18B: VALIDATION REFINEMENT
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import re

ROOT = Path("D:/SPS/Datasets")
OUT = Path("D:/R_Research/Project/outputs/18B_refinement")

OUT.mkdir(parents=True, exist_ok=True)

results = []
ds04_results = []
ds05_results = []
ds07_results = []
errors = []

folders = sorted([
    p for p in ROOT.iterdir()
    if p.is_dir()
])

def find_folder(keyword):
    return next(
        (p for p in folders if keyword in p.name.lower()),
        None
    )

# ------------------------------------------------------------
# DS08: PORK ADULTERATION
# ------------------------------------------------------------

folder = find_folder("pork adulteration")

if folder:

    files = [
        p for p in folder.rglob("*.csv")
        if "__MACOSX" not in p.parts
        and not p.name.startswith("._")
    ]

    for file in files:

        try:
            df = pd.read_csv(file, header=None)

            results.append({
                "Dataset": "DS08",
                "File": file.name,
                "Rows": len(df),
                "Columns": len(df.columns),
                "Missing": int(df.isna().sum().sum()),
                "Numeric_Columns": int(
                    df.apply(pd.to_numeric, errors="coerce")
                      .notna().all().sum()
                )
            })

        except Exception as e:
            errors.append({
                "Dataset": "DS08",
                "File": file.name,
                "Error": str(e)
            })

# ------------------------------------------------------------
# DS04: FRUITS AND VEGETABLES
# ------------------------------------------------------------

folder = find_folder("fruits and vegetables")

if folder:

    files = list(folder.rglob("*.csv"))

    for file in files:

        try:
            df = pd.read_csv(file)

            if "value" not in df.columns:
                continue

            lengths = []

            for value in df["value"].dropna():

                numbers = re.findall(
                    r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?",
                    str(value)
                )

                lengths.append(len(numbers))

            ds04_results.append({
                "File": file.name,
                "Rows": len(df),
                "Feed_IDs": str(
                    df["feed_id"].unique().tolist()
                ) if "feed_id" in df.columns else "",
                "Labels": str(
                    df["label"].dropna().unique().tolist()
                ) if "label" in df.columns else "",
                "Value_Lengths": str(sorted(set(lengths))),
                "Unique_Value_Lengths": len(set(lengths))
            })

        except Exception as e:
            errors.append({
                "Dataset": "DS04",
                "File": file.name,
                "Error": str(e)
            })

# ------------------------------------------------------------
# DS05: MULTIROW HEADER
# ------------------------------------------------------------

folder = find_folder("spiking neural network")

if folder:

    for file in folder.rglob("*.xlsx"):

        try:
            raw = pd.read_excel(file, header=None)

            header1 = raw.iloc[0].ffill()
            header2 = raw.iloc[1]

            for i in range(raw.shape[1]):

                ds05_results.append({
                    "File": file.name,
                    "Column_Position": i,
                    "Group": str(header1.iloc[i]),
                    "Sensor": str(header2.iloc[i]),
                    "First_Data_Value": str(raw.iloc[2, i])
                })

        except Exception as e:
            errors.append({
                "Dataset": "DS05",
                "File": file.name,
                "Error": str(e)
            })

# ------------------------------------------------------------
# DS07: DATA AND LABEL CONSISTENCY
# ------------------------------------------------------------

folder = find_folder("staircase thermal")

if folder:

    excel_files = list(folder.rglob("*.xlsx"))

    for file in excel_files:

        try:
            xls = pd.ExcelFile(file)

            for sheet in xls.sheet_names:

                df = pd.read_excel(
                    file,
                    sheet_name=sheet,
                    header=None
                )

                ds07_results.append({
                    "File": file.name,
                    "Sheet": sheet,
                    "Rows": len(df),
                    "Columns": len(df.columns),
                    "Missing": int(df.isna().sum().sum())
                })

        except Exception as e:
            errors.append({
                "Dataset": "DS07",
                "File": file.name,
                "Error": str(e)
            })

# ------------------------------------------------------------
# EXPORT
# ------------------------------------------------------------

outputs = {
    "18B_DS08_validation.csv": results,
    "18B_DS04_feed_audit.csv": ds04_results,
    "18B_DS05_header_mapping.csv": ds05_results,
    "18B_DS07_label_audit.csv": ds07_results,
    "18B_error_log.csv": errors
}

for filename, data in outputs.items():

    if data:

        pd.DataFrame(data).to_csv(
            OUT / filename,
            index=False,
            encoding="utf-8-sig"
        )

print("\n========== SCRIPT 18B SUMMARY ==========")
print("DS08 actual CSV files:", len(results))
print("DS04 files inspected:", len(ds04_results))
print("DS05 header columns:", len(ds05_results))
print("DS07 sheets inspected:", len(ds07_results))
print("Errors:", len(errors))
print("OUTPUT:", OUT)
print("\nSCRIPT 18B COMPLETED!")

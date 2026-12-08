
from pathlib import Path
import pandas as pd
import numpy as np
import re

ROOT = Path("D:/SPS/Datasets")
OUT = Path("D:/R_Research/Project/outputs/25_targeted_investigation")
OUT.mkdir(parents=True, exist_ok=True)

reports = []

def find_folder(keyword):
    return next(
        p for p in ROOT.iterdir()
        if p.is_dir() and keyword in p.name.lower()
    )

# ==================================================
# DS04 - PARSE SENSOR VALUES
# ==================================================

folder = find_folder("fruits and vegetables")

for file in folder.rglob("*.csv"):
    try:
        df = pd.read_csv(file)

        if "value" not in df.columns:
            continue

        values = []

        for value in df["value"].dropna():
            nums = re.findall(
                r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?",
                str(value)
            )

            values.extend([float(x) for x in nums])

        reports.append({
            "Dataset": "DS04",
            "File": file.name,
            "Rows": len(df),
            "Parsed_Values": len(values),
            "Value_Min": min(values) if values else np.nan,
            "Value_Max": max(values) if values else np.nan,
            "Value_Mean": np.mean(values) if values else np.nan,
            "Value_SD": np.std(values) if values else np.nan,
            "Missing_Label": (
                int(df["label"].isna().sum())
                if "label" in df.columns else None
            )
        })

    except Exception as e:
        reports.append({
            "Dataset": "DS04",
            "File": file.name,
            "Error": str(e)
        })

# ==================================================
# DS07 - CHECK FIRST ROW AND LABEL ALIGNMENT
# ==================================================

folder = find_folder("staircase thermal")

for file in folder.rglob("*.xlsx"):

    try:
        df = pd.read_excel(file, header=None)

        reports.append({
            "Dataset": "DS07",
            "File": file.name,
            "Rows": len(df),
            "Columns": len(df.columns),
            "First_Row": str(df.iloc[0].tolist())[:1200],
            "Second_Row": str(df.iloc[1].tolist())[:1200],
            "Last_Row": str(df.iloc[-1].tolist())[:1200],
            "Missing": int(df.isna().sum().sum())
        })

    except Exception as e:
        reports.append({
            "Dataset": "DS07",
            "File": file.name,
            "Error": str(e)
        })

# ==================================================
# DS01 - CONSTANT CHANNEL INVESTIGATION
# ==================================================

folder = find_folder("calibration chemicals")

for file in folder.rglob("*.txt"):

    if file.name.lower() == "readme.txt":
        continue

    try:
        df = pd.read_csv(
            file,
            sep=r"\s+",
            header=None,
            engine="python"
        )

        for col in df.columns:

            numeric = pd.to_numeric(
                df[col], errors="coerce"
            ).dropna()

            if len(numeric) == 0:
                continue

            reports.append({
                "Dataset": "DS01",
                "File": file.name,
                "Column": f"V{col+1}",
                "Unique": numeric.nunique(),
                "Zero_Count": int((numeric == 0).sum()),
                "Mean": numeric.mean(),
                "SD": numeric.std()
            })

    except Exception as e:
        reports.append({
            "Dataset": "DS01",
            "File": file.name,
            "Error": str(e)
        })

# ==================================================
# DS08 - LENGTH AND SENSOR CONSISTENCY
# ==================================================

folder = find_folder("pork adulteration")

for file in folder.rglob("*.csv"):

    if "__MACOSX" in file.parts or file.name.startswith("._"):
        continue

    try:
        df = pd.read_csv(file, header=None)

        reports.append({
            "Dataset": "DS08",
            "File": file.name,
            "Rows": len(df),
            "Columns": len(df.columns),
            "Missing": int(df.isna().sum().sum()),
            "Constant_Columns": int(
                (df.nunique(dropna=False) <= 1).sum()
            ),
            "Numeric_Columns": int(
                df.apply(
                    lambda x: pd.to_numeric(
                        x, errors="coerce"
                    ).notna().all()
                ).sum()
            )
        })

    except Exception as e:
        reports.append({
            "Dataset": "DS08",
            "File": file.name,
            "Error": str(e)
        })

# ==================================================
# EXPORT
# ==================================================

result = pd.DataFrame(reports)

result.to_csv(
    OUT / "25_targeted_investigation.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nSCRIPT 25 COMPLETED")
print("Total investigation records:", len(result))
print("Output:", OUT)
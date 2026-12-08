
from pathlib import Path
import pandas as pd
import numpy as np
import h5py
import json

ROOT = Path("D:/SPS/Datasets")
OUT = Path("D:/R_Research/Project/outputs/27_structural_verification")
OUT.mkdir(parents=True, exist_ok=True)

results = []
errors = []

def find_folder(keyword):
    return next(
        p for p in ROOT.iterdir()
        if p.is_dir() and keyword in p.name.lower()
    )

def add(dataset, file, metric, value):
    results.append({
        "Dataset": dataset,
        "File": str(file),
        "Metric": metric,
        "Value": str(value)
    })

# --------------------------------------------------
# DS01
# --------------------------------------------------

folder = find_folder("calibration chemicals")

for f in folder.rglob("*.txt"):
    if f.name.lower() == "readme.txt":
        continue

    try:
        df = pd.read_csv(
            f, sep=r"\s+", header=None, engine="python"
        )
        add("DS01", f.name, "Rows", len(df))
        add("DS01", f.name, "Columns", len(df.columns))
    except Exception as e:
        errors.append(["DS01", f.name, str(e)])

# --------------------------------------------------
# DS02
# --------------------------------------------------

folder = find_folder("various beef cuts")

for f in folder.rglob("*.xlsx"):
    try:
        xls = pd.ExcelFile(f)

        for sheet in xls.sheet_names:
            df = pd.read_excel(f, sheet_name=sheet, header=0)

            add("DS02", f"{f.name}/{sheet}", "Rows", len(df))
            add("DS02", f"{f.name}/{sheet}", "Columns", len(df.columns))
            add("DS02", f"{f.name}/{sheet}", "Headers", list(df.columns))

    except Exception as e:
        errors.append(["DS02", f.name, str(e)])

# --------------------------------------------------
# DS03
# --------------------------------------------------

folder = find_folder("mixed explosives")

for f in folder.rglob("*.h5"):
    try:
        with h5py.File(f, "r") as h5:

            def visitor(name, obj):
                if isinstance(obj, h5py.Dataset):
                    add("DS03", f.name, name, obj.shape)

            h5.visititems(visitor)

    except Exception as e:
        errors.append(["DS03", f.name, str(e)])

# --------------------------------------------------
# DS04
# --------------------------------------------------

folder = find_folder("fruits and vegetables")

for f in folder.rglob("*.csv"):
    try:
        df = pd.read_csv(f)

        add("DS04", f.name, "Rows", len(df))
        add("DS04", f.name, "Columns", list(df.columns))

        if "value" in df.columns:
            lengths = []

            for value in df["value"].dropna():
                import re
                nums = re.findall(
                    r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?",
                    str(value)
                )
                lengths.append(len(nums))

            add("DS04", f.name, "Sensor_Value_Lengths",
                sorted(set(lengths)))

    except Exception as e:
        errors.append(["DS04", f.name, str(e)])

# --------------------------------------------------
# DS05
# --------------------------------------------------

folder = find_folder("spiking neural network")

for f in folder.rglob("*.xlsx"):
    try:
        df = pd.read_excel(f, header=None)

        add("DS05", f.name, "Shape", df.shape)
        add("DS05", f.name, "Header_Row_1",
            df.iloc[0].tolist())
        add("DS05", f.name, "Header_Row_2",
            df.iloc[1].tolist())
        add("DS05", f.name, "Measurement_Rows",
            len(df.iloc[2:]))

    except Exception as e:
        errors.append(["DS05", f.name, str(e)])

# --------------------------------------------------
# DS06
# --------------------------------------------------

folder = find_folder("nh3h2")

for f in folder.rglob("*.csv"):
    try:
        df = pd.read_csv(f)

        add("DS06", f.name, "Shape", df.shape)
        add("DS06", f.name, "Columns", list(df.columns))
        add("DS06", f.name, "Missing",
            int(df.isna().sum().sum()))

    except Exception as e:
        errors.append(["DS06", f.name, str(e)])

# --------------------------------------------------
# DS07
# --------------------------------------------------

folder = find_folder("staircase thermal")

for f in folder.rglob("*.xlsx"):
    try:
        df = pd.read_excel(f, header=None)

        add("DS07", f.name, "Shape", df.shape)
        add("DS07", f.name, "First_Row",
            df.iloc[0].tolist())
        add("DS07", f.name, "Second_Row",
            df.iloc[1].tolist())
        add("DS07", f.name, "Last_Row",
            df.iloc[-1].tolist())

    except Exception as e:
        errors.append(["DS07", f.name, str(e)])

# --------------------------------------------------
# DS08
# --------------------------------------------------

folder = find_folder("pork adulteration")

for f in folder.rglob("*.csv"):

    if "__MACOSX" in f.parts or f.name.startswith("._"):
        continue

    try:
        df = pd.read_csv(f, header=None)

        add("DS08", f.name, "Rows", len(df))
        add("DS08", f.name, "Columns", len(df.columns))

    except Exception as e:
        errors.append(["DS08", f.name, str(e)])

# --------------------------------------------------
# EXPORT
# --------------------------------------------------

pd.DataFrame(results).to_csv(
    OUT / "27A_structural_results.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(
    errors,
    columns=["Dataset", "File", "Error"]
).to_csv(
    OUT / "27B_structural_errors.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nSCRIPT 27 COMPLETED")
print("Records:", len(results))
print("Errors:", len(errors))
print("Output:", OUT)
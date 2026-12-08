
from pathlib import Path
import pandas as pd
import numpy as np
import json
import re

ROOT = Path("D:/R_Research/Project/outputs/23_preprocessing")
OUT = Path("D:/R_Research/Project/outputs/26_reconstructed")

OUT.mkdir(parents=True, exist_ok=True)

manifest = []
errors = []

def save(df, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")

# ==================================================
# DS01 - CALIBRATION CHEMICALS
# ==================================================

folder = ROOT / "DS01"

if folder.exists():
    for file in folder.glob("*.csv"):
        try:
            df = pd.read_csv(file)

            manifest.append({
                "Dataset": "DS01",
                "Sample_ID": file.stem,
                "Rows": len(df),
                "Features": df.shape[1],
                "Status": "Preserved",
                "Output_File": file.name
            })
        except Exception as e:
            errors.append(["DS01", file.name, str(e)])

# ==================================================
# DS02 - BEEF CUTS
# ==================================================

folder = ROOT / "DS02"

if folder.exists():
    for file in folder.glob("*.csv"):
        try:
            df = pd.read_csv(file)

            manifest.append({
                "Dataset": "DS02",
                "Sample_ID": file.stem,
                "Rows": len(df),
                "Features": df.shape[1],
                "Status": "Preserved",
                "Output_File": file.name
            })
        except Exception as e:
            errors.append(["DS02", file.name, str(e)])

# ==================================================
# DS03 - MIXED EXPLOSIVES
# ==================================================

folder = ROOT / "DS03"

if folder.exists():
    for file in folder.glob("*.npy"):
        try:
            arr = np.load(file, mmap_mode="r")

            manifest.append({
                "Dataset": "DS03",
                "Sample_ID": file.stem,
                "Rows": arr.shape[0] if arr.ndim else 1,
                "Features": int(np.prod(arr.shape[1:]))
                if arr.ndim > 1 else 1,
                "Status": "Preserved_NPY",
                "Output_File": file.name
            })
        except Exception as e:
            errors.append(["DS03", file.name, str(e)])

# ==================================================
# DS04 - FRUITS AND VEGETABLES
# ==================================================

folder = ROOT / "DS04"
out = OUT / "DS04"

if folder.exists():
    for file in folder.glob("*.csv"):
        try:
            df = pd.read_csv(file)

            if "value" in df.columns:

                def parse_values(value):
                    if pd.isna(value):
                        return []

                    nums = re.findall(
                        r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?",
                        str(value)
                    )
                    return [float(x) for x in nums]

                parsed = df["value"].apply(parse_values)

                max_width = max(
                    (len(x) for x in parsed),
                    default=0
                )

                if max_width:
                    sensor_values = pd.DataFrame(
                        parsed.tolist(),
                        columns=[
                            f"Sensor_Value_{i+1}"
                            for i in range(max_width)
                        ]
                    )

                    df = pd.concat(
                        [
                            df.drop(columns=["value"]),
                            sensor_values
                        ],
                        axis=1
                    )

            save(df, out / file.name)

            manifest.append({
                "Dataset": "DS04",
                "Sample_ID": file.stem,
                "Rows": len(df),
                "Features": df.shape[1],
                "Status": "Parsed_Sensor_Values",
                "Output_File": file.name
            })

        except Exception as e:
            errors.append(["DS04", file.name, str(e)])

# ==================================================
# DS05 - SPIKING NEURAL NETWORK
# ==================================================

folder = ROOT / "DS05"

if folder.exists():
    for file in folder.glob("*.csv"):
        try:
            df = pd.read_csv(file)

            manifest.append({
                "Dataset": "DS05",
                "Sample_ID": file.stem,
                "Rows": len(df),
                "Features": df.shape[1],
                "Status": "Preserved",
                "Output_File": file.name
            })
        except Exception as e:
            errors.append(["DS05", file.name, str(e)])

# ==================================================
# DS06 - NH3H2
# ==================================================

folder = ROOT / "DS06"

if folder.exists():
    for file in folder.glob("*.csv"):
        try:
            df = pd.read_csv(file)

            manifest.append({
                "Dataset": "DS06",
                "Sample_ID": file.stem,
                "Rows": len(df),
                "Features": df.shape[1],
                "Status": "Preserved",
                "Output_File": file.name
            })
        except Exception as e:
            errors.append(["DS06", file.name, str(e)])

# ==================================================
# DS07 - THERMAL MODULATION
# ==================================================

folder = ROOT / "DS07"
out = OUT / "DS07"

if folder.exists():

    for file in folder.glob("*.csv"):

        try:
            df = pd.read_csv(file, header=None)

            save(
                df,
                out / file.name
            )

            manifest.append({
                "Dataset": "DS07",
                "Sample_ID": file.stem,
                "Rows": len(df),
                "Features": df.shape[1],
                "Status": "Preserved",
                "Output_File": file.name
            })

        except Exception as e:
            errors.append(["DS07", file.name, str(e)])

# ==================================================
# DS08 - PORK ADULTERATION
# ==================================================

folder = ROOT / "DS08"

if folder.exists():
    for file in folder.glob("*.csv"):
        try:
            df = pd.read_csv(file)

            manifest.append({
                "Dataset": "DS08",
                "Sample_ID": file.stem,
                "Rows": len(df),
                "Features": df.shape[1],
                "Status": "Preserved",
                "Output_File": file.name
            })

        except Exception as e:
            errors.append(["DS08", file.name, str(e)])

# ==================================================
# EXPORT
# ==================================================

manifest_df = pd.DataFrame(manifest)

manifest_df.to_csv(
    OUT / "26A_reconstruction_manifest.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(
    errors,
    columns=["Dataset", "File", "Error"]
).to_csv(
    OUT / "26B_reconstruction_errors.csv",
    index=False,
    encoding="utf-8-sig"
)

summary = (
    manifest_df.groupby("Dataset")
    .agg(
        Files=("Sample_ID", "count"),
        Total_Rows=("Rows", "sum"),
        Features=("Features", "max")
    )
    .reset_index()
)

summary.to_csv(
    OUT / "26C_reconstruction_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n===================================")
print("SCRIPT 26 COMPLETED")
print(summary.to_string(index=False))
print("Errors:", len(errors))
print("Output:", OUT)
print("===================================")
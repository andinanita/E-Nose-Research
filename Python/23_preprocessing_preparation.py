
# ============================================================
# SCRIPT 23: PREPROCESSING PREPARATION
# E-NOSE PROJECT - 8 DATASETS
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import h5py
import json
import warnings

warnings.filterwarnings("ignore")

ROOT = Path("D:/SPS/Datasets")
OUT = Path("D:/R_Research/Project/outputs/23_preprocessing")

OUT.mkdir(parents=True, exist_ok=True)

REPORT = []
ERRORS = []

folders = sorted([
    p for p in ROOT.iterdir()
    if p.is_dir() and not p.name.startswith(".")
])

def find_folder(keyword):
    return next(
        (p for p in folders if keyword in p.name.lower()),
        None
    )

def save_df(df, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")

def log(dataset, file, status, detail):
    REPORT.append({
        "Dataset": dataset,
        "File": str(file),
        "Status": status,
        "Detail": str(detail)
    })

# ============================================================
# DS01 - CALIBRATION CHEMICALS
# ============================================================

folder = find_folder("calibration chemicals")

if folder:
    output = OUT / "DS01"
    output.mkdir(exist_ok=True)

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

            if df.shape[1] != 56:
                log("DS01", file.name, "REVIEW",
                    f"Unexpected columns: {df.shape[1]}")
                continue

            df.columns = [f"V{i}" for i in range(1, 57)]

            save_df(df, output / f"{file.stem}.csv")

            log("DS01", file.name, "PREPARED", df.shape)

        except Exception as e:
            ERRORS.append({
                "Dataset": "DS01",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS02 - BEEF CUTS
# ============================================================

folder = find_folder("various beef cuts")

if folder:
    output = OUT / "DS02"
    output.mkdir(exist_ok=True)

    for file in folder.rglob("*.xlsx"):

        try:
            excel = pd.ExcelFile(file)

            for sheet in excel.sheet_names:

                df = pd.read_excel(
                    file,
                    sheet_name=sheet,
                    header=0
                )

                save_df(
                    df,
                    output / f"{sheet}.csv"
                )

                log("DS02", sheet, "PREPARED", df.shape)

        except Exception as e:
            ERRORS.append({
                "Dataset": "DS02",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS03 - MIXED EXPLOSIVES
# Preserve original HDF5 dimensions
# ============================================================

folder = find_folder("mixed explosives")

if folder:
    output = OUT / "DS03"
    output.mkdir(exist_ok=True)

    for file in folder.rglob("*.h5"):

        try:
            with h5py.File(file, "r") as h5:

                def visitor(name, obj):

                    if isinstance(obj, h5py.Dataset):

                        if (
                            obj.size > 0
                            and np.issubdtype(obj.dtype, np.number)
                        ):

                            array = np.asarray(obj[()])

                            np.save(
                                output / f"{name.replace('/', '_')}.npy",
                                array
                            )

                            log(
                                "DS03",
                                name,
                                "PRESERVED",
                                array.shape
                            )

                h5.visititems(visitor)

        except Exception as e:
            ERRORS.append({
                "Dataset": "DS03",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS04 - FRUITS AND VEGETABLES
# Preserve raw value strings and labels
# ============================================================

folder = find_folder("fruits and vegetables")

if folder:
    output = OUT / "DS04"
    output.mkdir(exist_ok=True)

    for file in folder.rglob("*.csv"):

        try:
            df = pd.read_csv(file)

            if "value" in df.columns:

                df["value_raw"] = df["value"].astype("string")

            save_df(
                df,
                output / file.name
            )

            log("DS04", file.name, "PRESERVED", df.shape)

        except Exception as e:
            ERRORS.append({
                "Dataset": "DS04",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS05 - SPIKING NEURAL NETWORK
# Reconstruct two-row header
# ============================================================

folder = find_folder("spiking neural network")

if folder:
    output = OUT / "DS05"
    output.mkdir(exist_ok=True)

    for file in folder.rglob("*.xlsx"):

        try:
            raw = pd.read_excel(file, header=None)

            groups = raw.iloc[0].ffill()

            sensors = raw.iloc[1]

            columns = [
                f"{str(groups.iloc[i]).strip()}_"
                f"{str(sensors.iloc[i]).strip().replace(' ', '_')}"
                for i in range(raw.shape[1])
            ]

            data = raw.iloc[2:].copy()
            data.columns = columns
            data = data.reset_index(drop=True)

            save_df(
                data,
                output / f"{file.stem}.csv"
            )

            log("DS05", file.name, "PREPARED", data.shape)

        except Exception as e:
            ERRORS.append({
                "Dataset": "DS05",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS06 - NH3H2
# Preserve original labels and concentrations
# ============================================================

folder = find_folder("nh3h2")

if folder:
    output = OUT / "DS06"
    output.mkdir(exist_ok=True)

    for file in folder.rglob("*.csv"):

        try:
            df = pd.read_csv(file)

            save_df(df, output / file.name)

            log("DS06", file.name, "PRESERVED", df.shape)

        except Exception as e:
            ERRORS.append({
                "Dataset": "DS06",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS07 - THERMAL MODULATION
# Preserve data and label separately
# ============================================================

folder = find_folder("staircase thermal")

if folder:
    output = OUT / "DS07"
    output.mkdir(exist_ok=True)

    for file in folder.rglob("*.xlsx"):

        try:
            df = pd.read_excel(file, header=None)

            save_df(
                df,
                output / f"{file.stem}.csv"
            )

            log("DS07", file.name, "PRESERVED", df.shape)

        except Exception as e:
            ERRORS.append({
                "Dataset": "DS07",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS08 - PORK ADULTERATION
# Preserve separate samples and original values
# ============================================================

folder = find_folder("pork adulteration")

if folder:
    output = OUT / "DS08"
    output.mkdir(exist_ok=True)

    for file in folder.rglob("*.csv"):

        if "__MACOSX" in file.parts or file.name.startswith("._"):
            continue

        try:
            df = pd.read_csv(file, header=None)

            save_df(
                df,
                output / file.name
            )

            log("DS08", file.name, "PRESERVED", df.shape)

        except Exception as e:
            ERRORS.append({
                "Dataset": "DS08",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# EXPORT LOGS
# ============================================================

pd.DataFrame(REPORT).to_csv(
    OUT / "23_preparation_log.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(ERRORS).to_csv(
    OUT / "23_error_log.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n===================================")
print("SCRIPT 23 COMPLETED")
print("Prepared records:", len(REPORT))
print("Errors:", len(ERRORS))
print("Output:", OUT)
print("===================================")
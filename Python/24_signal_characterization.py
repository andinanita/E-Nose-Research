
# ============================================================
# SCRIPT 24: OPTIMIZED SIGNAL CHARACTERIZATION
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings

warnings.filterwarnings("ignore")

ROOT = Path("D:/R_Research/Project/outputs/23_preprocessing")
OUT = Path("D:/R_Research/Project/outputs/24_signal_analysis")

OUT.mkdir(parents=True, exist_ok=True)

stats = []
errors = []
special = []

MAX_PLOTS = 3
MAX_CHANNELS = 4

# ============================================================
# ANALYSIS FUNCTION
# ============================================================

def analyze_file(file, dataset, make_plot=False):

    df = pd.read_csv(file)

    numeric = df.select_dtypes(include=np.number)

    if numeric.empty:
        return

    for col in numeric.columns:

        x = pd.to_numeric(
            numeric[col], errors="coerce"
        ).dropna().values

        if len(x) < 3:
            continue

        stats.append({
            "Dataset": dataset,
            "File": file.name,
            "Variable": str(col),
            "N": len(x),
            "Mean": float(np.mean(x)),
            "Median": float(np.median(x)),
            "SD": float(np.std(x, ddof=1)),
            "Min": float(np.min(x)),
            "Max": float(np.max(x)),
            "Range": float(np.ptp(x)),
            "Zero_Count": int(np.sum(x == 0)),
            "Unique_Count": len(np.unique(x)),
            "Constant": len(np.unique(x)) == 1
        })

    if make_plot:

        selected = list(numeric.columns[:MAX_CHANNELS])

        fig, axes = plt.subplots(
            len(selected),
            1,
            figsize=(10, 2.5 * len(selected)),
            squeeze=False
        )

        for i, col in enumerate(selected):

            x = numeric[col].dropna().values

            axes[i, 0].plot(
                x,
                linewidth=0.7
            )

            axes[i, 0].set_title(str(col))
            axes[i, 0].set_xlabel("Sample Index")
            axes[i, 0].set_ylabel("Sensor Value")
            axes[i, 0].grid(alpha=0.25)

        fig.suptitle(f"{dataset} - {file.name}")
        fig.tight_layout()

        safe_name = (
            f"{dataset}_{file.stem}"
            .replace(" ", "_")
        )

        fig.savefig(
            OUT / f"{safe_name}.png",
            dpi=120,
            bbox_inches="tight"
        )

        plt.close(fig)

# ============================================================
# PROCESS CSV DATASETS
# ============================================================

for folder in sorted(ROOT.iterdir()):

    if not folder.is_dir():
        continue

    dataset = folder.name

    print(f"\nProcessing {dataset}")

    files = sorted(folder.rglob("*.csv"))

    plot_count = 0

    for file in files:

        try:

            make_plot = plot_count < MAX_PLOTS

            analyze_file(
                file,
                dataset,
                make_plot=make_plot
            )

            if make_plot:
                plot_count += 1

        except Exception as e:

            errors.append({
                "Dataset": dataset,
                "File": file.name,
                "Error": str(e)
            })

    print(
        "CSV files:",
        len(files),
        "| Plots:",
        plot_count
    )

# ============================================================
# DS03: NPY STRUCTURE
# ============================================================

ds03 = ROOT / "DS03"

if ds03.exists():

    for file in ds03.rglob("*.npy"):

        try:

            arr = np.load(file, mmap_mode="r")

            special.append({
                "Dataset": "DS03",
                "File": file.name,
                "Shape": str(arr.shape),
                "Dimensions": arr.ndim,
                "Dtype": str(arr.dtype)
            })

        except Exception as e:

            errors.append({
                "Dataset": "DS03",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# DS07: THERMAL MODULATION
# ============================================================

ds07 = ROOT / "DS07"

if ds07.exists():

    for file in ds07.rglob("*.csv"):

        try:

            df = pd.read_csv(file, header=None)

            special.append({
                "Dataset": "DS07",
                "File": file.name,
                "Shape": str(df.shape),
                "Dimensions": 2,
                "Dtype": str(df.dtypes.unique().tolist())
            })

        except Exception as e:

            errors.append({
                "Dataset": "DS07",
                "File": file.name,
                "Error": str(e)
            })

# ============================================================
# EXPORT RESULTS
# ============================================================

if stats:

    pd.DataFrame(stats).to_csv(
        OUT / "24A_signal_statistics.csv",
        index=False,
        encoding="utf-8-sig"
    )

if special:

    pd.DataFrame(special).to_csv(
        OUT / "24B_special_dataset_audit.csv",
        index=False,
        encoding="utf-8-sig"
    )

pd.DataFrame(errors).to_csv(
    OUT / "24C_signal_errors.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n===================================")
print("SCRIPT 24 OPTIMIZED COMPLETED")
print("Signal profiles:", len(stats))
print("Special records:", len(special))
print("Errors:", len(errors))
print("Output:", OUT)
print("===================================")
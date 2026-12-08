
# ============================================================
# SCRIPT 33: FREQUENCY DOMAIN ANALYSIS
# FFT, PSD, AND SPECTRAL FEATURES
# ============================================================

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.signal import welch, get_window
import warnings

warnings.filterwarnings("ignore")

# ------------------------------------------------------------
# PATHS
# ------------------------------------------------------------

RAW = Path("D:/R_Research/Project/outputs/28_preprocessed")
FILTERED = Path("D:/R_Research/Project/outputs/29_signal_processing/filtered_data")

OUT = Path("D:/R_Research/Project/outputs/33_frequency_analysis")
FIG = OUT / "figures"

OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

spectral_results = []
errors = []
deferred = []

# ------------------------------------------------------------
# SAMPLING CONFIGURATION
# ------------------------------------------------------------

# Leave as None until verified from original acquisition metadata.
# Do not assume one sample per second.
FS_DS03 = None
FS_DS08 = None

# ------------------------------------------------------------
# FREQUENCY ANALYSIS
# ------------------------------------------------------------

def analyze_spectrum(signal, fs):

    x = np.asarray(signal, dtype=float)

    if len(x) < 16:
        raise ValueError("Insufficient observations")

    if not np.isfinite(x).all():
        raise ValueError("Non-finite signal values")

    # Remove DC component for spectral analysis
    x_centered = x - np.mean(x)

    n = len(x_centered)

    # Hann window
    window = get_window("hann", n)

    # Windowed FFT
    fft_values = np.fft.rfft(
        x_centered * window
    )

    frequencies = np.fft.rfftfreq(
        n,
        d=1 / fs
    )

    amplitude = (
        np.abs(fft_values)
        / np.sum(window)
    )

    if len(amplitude) > 2:
        amplitude[1:-1] *= 2

    # Welch PSD
    nperseg = min(128, n)

    freq_psd, psd = welch(
        x_centered,
        fs=fs,
        window="hann",
        nperseg=nperseg,
        noverlap=nperseg // 2,
        detrend="constant",
        scaling="density"
    )

    dominant_index = (
        np.argmax(amplitude[1:]) + 1
        if len(amplitude) > 1 else 0
    )

    dominant_frequency = frequencies[dominant_index]

    spectral_centroid = (
        np.sum(frequencies * amplitude)
        / np.sum(amplitude)
        if np.sum(amplitude) > 0 else np.nan
    )

    spectral_energy = np.sum(amplitude ** 2)

    return {
        "Frequency": frequencies,
        "Amplitude": amplitude,
        "PSD_Frequency": freq_psd,
        "PSD": psd,
        "Dominant_Frequency": dominant_frequency,
        "Spectral_Centroid": spectral_centroid,
        "Spectral_Energy": spectral_energy,
        "Frequency_Resolution": fs / n
    }

# ------------------------------------------------------------
# DS03 - 3D ARRAY
# Analyze each sample and sensor channel.
# ------------------------------------------------------------

print("\nPROCESSING DS03")

if FS_DS03 is None:

    deferred.append({
        "Dataset": "DS03",
        "Reason": "Sampling frequency not verified",
        "Status": "DEFERRED"
    })

else:

    folder = FILTERED / "DS03"

    for file in folder.glob("*_filtered.npy"):

        try:

            arr = np.load(file, allow_pickle=False)

            for sample in range(arr.shape[0]):

                for channel in range(arr.shape[1]):

                    x = arr[sample, channel, :]

                    result = analyze_spectrum(
                        x, FS_DS03
                    )

                    spectral_results.append({
                        "Dataset": "DS03",
                        "File": file.name,
                        "Sample_ID": sample + 1,
                        "Channel": channel + 1,
                        "Sampling_Frequency_Hz": FS_DS03,
                        "Dominant_Frequency_Hz":
                            result["Dominant_Frequency"],
                        "Spectral_Centroid_Hz":
                            result["Spectral_Centroid"],
                        "Spectral_Energy":
                            result["Spectral_Energy"],
                        "Frequency_Resolution_Hz":
                            result["Frequency_Resolution"]
                    })

                    if sample == 0 and channel == 0:

                        pd.DataFrame({
                            "Frequency_Hz": result["Frequency"],
                            "Amplitude": result["Amplitude"]
                        }).to_csv(
                            OUT / "DS03_example_fft.csv",
                            index=False
                        )

                        fig, ax = plt.subplots(figsize=(10, 5))

                        ax.plot(
                            result["Frequency"],
                            result["Amplitude"]
                        )

                        ax.set_title(
                            "DS03 - Example FFT Spectrum"
                        )

                        ax.set_xlabel("Frequency (Hz)")
                        ax.set_ylabel("Amplitude")
                        ax.grid(alpha=0.3)

                        fig.tight_layout()

                        fig.savefig(
                            FIG / "DS03_fft.png",
                            dpi=150
                        )

                        plt.close(fig)

        except Exception as e:

            errors.append({
                "Dataset": "DS03",
                "File": file.name,
                "Error": str(e)
            })

# ------------------------------------------------------------
# DS08 - INDIVIDUAL CSV SAMPLES
# ------------------------------------------------------------

print("\nPROCESSING DS08")

if FS_DS08 is None:

    deferred.append({
        "Dataset": "DS08",
        "Reason": "Sampling frequency not verified",
        "Status": "DEFERRED"
    })

else:

    folder = FILTERED / "DS08"

    for file in sorted(folder.glob("*_filtered.csv")):

        try:

            df = pd.read_csv(file)

            if "Sample_ID" in df.columns:
                df = df.drop(columns=["Sample_ID"])

            for col in df.columns:

                x = pd.to_numeric(
                    df[col],
                    errors="coerce"
                )

                if x.isna().any():
                    continue

                result = analyze_spectrum(
                    x.values, FS_DS08
                )

                spectral_results.append({
                    "Dataset": "DS08",
                    "File": file.name,
                    "Sample_ID": file.stem,
                    "Channel": col,
                    "Sampling_Frequency_Hz": FS_DS08,
                    "Dominant_Frequency_Hz":
                        result["Dominant_Frequency"],
                    "Spectral_Centroid_Hz":
                        result["Spectral_Centroid"],
                    "Spectral_Energy":
                        result["Spectral_Energy"],
                    "Frequency_Resolution_Hz":
                        result["Frequency_Resolution"]
                })

        except Exception as e:

            errors.append({
                "Dataset": "DS08",
                "File": file.name,
                "Error": str(e)
            })

# ------------------------------------------------------------
# EXPORT
# ------------------------------------------------------------

pd.DataFrame(spectral_results).to_csv(
    OUT / "33A_spectral_features.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(deferred).to_csv(
    OUT / "33B_sampling_deferred.csv",
    index=False,
    encoding="utf-8-sig"
)

pd.DataFrame(errors).to_csv(
    OUT / "33C_frequency_errors.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n====================================")
print("SCRIPT 33 COMPLETED")
print("Spectral profiles:", len(spectral_results))
print("Deferred datasets:", len(deferred))
print("Errors:", len(errors))
print("Output:", OUT)
print("====================================")
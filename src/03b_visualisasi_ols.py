"""
================================================================================
Modul 03b: Visualisasi Diagnostik Residual OLS (03b_visualisasi_ols.py)
================================================================================
Tujuan:
  Membuat visualisasi diagnostik residual untuk model OLS:
  1. Residual vs Fitted Plot (evaluasi pola heteroskedastisitas dan linearitas)
  2. Q-Q Plot Residual (evaluasi normalitas residual secara grafis)
  3. Peta Persebaran Spasial Residual OLS (evaluasi pola spasial residual)

Ketentuan & Catatan:
  - Menggunakan hasil estimasi OLS yang sudah dihitung (output/tabel/residual_ols.csv)
    dan data koordinat dari dataset (data/data_jawa.csv).
  - Tidak mengubah dataset, model, konfigurasi, maupun hasil estimasi OLS.
  - Koordinat adalah titik representatif geocoding wilayah (bukan centroid geometris).
  - Autokorelasi spasial residual diinterpretasikan sebagai dependensi spasial / 
    spatial autocorrelation (bukan bukti langsung spatial non-stationarity).
================================================================================
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Definisi Path
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "data_jawa.csv"
RESIDUAL_PATH = BASE_DIR / "output" / "tabel" / "residual_ols.csv"
METRIK_PATH = BASE_DIR / "output" / "tabel" / "metrik_ols.csv"
ASUMSI_PATH = BASE_DIR / "output" / "tabel" / "tabel6_asumsi_ols.csv"

# Direktori Output Visualisasi OLS
OUTPUT_GRAFIK_DIR = BASE_DIR / "output" / "ols" / "grafik"
OUTPUT_PETA_DIR = BASE_DIR / "output" / "ols" / "peta"

for d in [OUTPUT_GRAFIK_DIR, OUTPUT_PETA_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Konfigurasi Font & Tampilan Matplotlib
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8,
    "grid.color": "#CBCBCB",
    "grid.linestyle": ":",
    "grid.alpha": 0.6,
})


def plot_residual_vs_fitted(df_res):
    """
    1. Residual vs Fitted Plot
    Memeriksa asumsi kelinieran (linearity) dan kehomogenan ragam (homoskedasticity).
    """
    fitted = df_res["fitted"]
    resid = df_res["residual"]
    
    fig, ax = plt.subplots(figsize=(8, 6), dpi=300)
    
    # Scatter points
    ax.scatter(fitted, resid, alpha=0.75, color="#1f77b4", edgecolor="#0d3b66", s=45, label="Observasi (n=119)")
    
    # Garis referensi residual = 0
    ax.axhline(0, color="#d62728", linestyle="--", linewidth=1.2, label="Residual = 0")
    
    # Garis trend LOESS / polynomial smoothing sederhana untuk melihat tendensi rata-rata
    z = np.polyfit(fitted, resid, 2)
    p = np.poly1d(z)
    fitted_sorted = np.sort(fitted)
    ax.plot(fitted_sorted, p(fitted_sorted), color="#2ca02c", linestyle="-", linewidth=1.5, label="Trend Rata-rata")
    
    # Anotasi batas 2 standard error
    se_resid = resid.std(ddof=1)
    ax.axhline(2 * se_resid, color="#7f7f7f", linestyle=":", linewidth=0.9, alpha=0.8, label=r"$\pm 2\,\text{SE}$")
    ax.axhline(-2 * se_resid, color="#7f7f7f", linestyle=":", linewidth=0.9, alpha=0.8)
    
    # Anotasi observasi residual ekstrem (|resid| > 2*se)
    # Penataan posisi teks (offset) secara spesifik agar tidak saling bertumpuk (khususnya wilayah dengan fitted berdekatan)
    offsets = {
        "Kota Magelang": (-15, 12),
        "Sidoarjo": (-45, -16),
        "Kota Depok": (8, -12),
        "Kota Salatiga": (8, 10),
        "Kota Yogyakarta": (8, -12),
        "Lebak": (8, -14),
    }
    
    outliers = df_res[resid.abs() > 2 * se_resid]
    for _, row in outliers.iterrows():
        nama = row["kabupaten_kota"]
        xy_off = offsets.get(nama, (8, 8))
        ax.annotate(
            nama,
            (row["fitted"], row["residual"]),
            textcoords="offset points",
            xytext=xy_off,
            fontsize=8,
            color="#333333",
            bbox=dict(boxstyle="round,pad=0.2", fc="yellow", alpha=0.5, ec="gray", lw=0.5),
            arrowprops=dict(arrowstyle="->", color="#555555", lw=0.6, shrinkA=0, shrinkB=2)
        )
        
    ax.set_title("Residual vs Fitted Values (Model OLS Global, n = 119)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Fitted Values (Prediksi IPM)", fontsize=11, labelpad=8)
    ax.set_ylabel(r"Residual OLS ($e_i = Y_i - \hat{Y}_i$)", fontsize=11, labelpad=8)
    ax.grid(True)
    ax.legend(loc="upper left", frameon=True, framealpha=0.9, fontsize=9)
    
    caption = (
        "Catatan: Garis putus-putus merah menunjukkan e = 0. Garis hijau menunjukkan tren lokal.\n"
        "Pola garis tren menunjukkan adanya indikasi pola sistematis pada residual yang perlu diperhatikan dalam evaluasi model."
    )
    plt.figtext(0.5, -0.04, caption, wrap=True, horizontalalignment="center", fontsize=8.5, color="#555555")
    
    out_path = OUTPUT_GRAFIK_DIR / "residual_vs_fitted.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[OK] Residual vs Fitted plot berhasil disimpan: {out_path}")


def plot_qq_residual(df_res):
    """
    2. Q-Q Plot Residual
    Memeriksa apakah residual OLS berdistribusi normal secara grafis.
    """
    resid_std = df_res["residual_std"]
    
    fig, ax = plt.subplots(figsize=(7.5, 6), dpi=300)
    
    # stats.probplot menghitung kuantil teoritis standar normal vs kuantil sampel
    (osm, osr), (slope, intercept, r) = stats.probplot(resid_std, dist="norm")
    
    # Scatter titik kuantil
    ax.scatter(osm, osr, alpha=0.8, color="#1f77b4", edgecolor="#0d3b66", s=45, label="Kuantil Residual Standar")
    
    # Garis teoritis 45 derajat (y = slope*x + intercept)
    x_line = np.linspace(min(osm) - 0.2, max(osm) + 0.2, 100)
    y_line = slope * x_line + intercept
    ax.plot(x_line, y_line, color="#d62728", linestyle="--", linewidth=1.5, label="Garis Normal Teoritis")
    
    # Identifikasi titik di ujung ekstrem jika menjauh dari garis
    ax.set_title("Normal Q-Q Plot Residual OLS (Standardized, n = 119)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Theoretical Quantiles (Standar Normal)", fontsize=11, labelpad=8)
    ax.set_ylabel("Sample Quantiles (Residual Standar)", fontsize=11, labelpad=8)
    ax.grid(True)
    ax.legend(loc="upper left", frameon=True, framealpha=0.9, fontsize=9.5)
    
    caption = (
        "Catatan: Sebagian besar titik mengikuti garis diagonal merah, dengan sedikit penyimpangan pada bagian ekor.\n"
        "Didukung hasil uji Kolmogorov-Smirnov (p = 0.7379) dan Shapiro-Wilk (p = 0.0986) yang tidak menolak normalitas."
    )
    plt.figtext(0.5, -0.04, caption, wrap=True, horizontalalignment="center", fontsize=8.5, color="#555555")
    
    out_path = OUTPUT_GRAFIK_DIR / "qq_plot_residual.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[OK] Q-Q Plot Residual berhasil disimpan: {out_path}")


def plot_peta_residual(df_merged):
    """
    3. Peta Persebaran Spasial Residual OLS
    Menampilkan persebaran spasial residual di 119 kabupaten/kota di Pulau Jawa.
    """
    fig, ax = plt.subplots(figsize=(13, 6.5), dpi=300)
    
    # Residual OLS
    res = df_merged["residual"]
    
    # Gunakan diverging colormap (Coolwarm atau RdBu_r: Merah = Overpredicted / Residual Negatif; Biru = Underpredicted / Residual Positif)
    # Atau RdYlBu: Merah = Residual Negatif (IPM aktual < prediksi), Biru = Residual Positif (IPM aktual > prediksi)
    vmax = max(abs(res.min()), abs(res.max()))
    vmin = -vmax
    
    scatter = ax.scatter(
        df_merged["bujur"],
        df_merged["lintang"],
        c=res,
        cmap="coolwarm",
        vmin=vmin,
        vmax=vmax,
        s=60,
        edgecolor="#222222",
        linewidth=0.7,
        alpha=0.9,
        zorder=3
    )
    
    # Anotasi beberapa wilayah ekstrem untuk konteks geografis
    # Ekstrem positif (underpredicted: aktual jauh lebih tinggi dari prediksi OLS)
    top_pos = df_merged.nlargest(3, "residual")
    for _, row in top_pos.iterrows():
        ax.annotate(
            f"{row['kabupaten_kota']} (+{row['residual']:.1f})",
            (row["bujur"], row["lintang"]),
            xytext=(0, 8), textcoords="offset points",
            fontsize=7.5, fontweight="bold", color="#08306b",
            ha="center", bbox=dict(boxstyle="round,pad=0.15", fc="white", alpha=0.7, ec="#08306b", lw=0.6),
            zorder=4
        )
        
    # Ekstrem negatif (overpredicted: aktual jauh lebih rendah dari prediksi OLS)
    top_neg = df_merged.nsmallest(3, "residual")
    for _, row in top_neg.iterrows():
        ax.annotate(
            f"{row['kabupaten_kota']} ({row['residual']:.1f})",
            (row["bujur"], row["lintang"]),
            xytext=(0, -11), textcoords="offset points",
            fontsize=7.5, fontweight="bold", color="#67000d",
            ha="center", bbox=dict(boxstyle="round,pad=0.15", fc="white", alpha=0.7, ec="#67000d", lw=0.6),
            zorder=4
        )
    
    # Colorbar
    cbar = plt.colorbar(scatter, ax=ax, orientation="horizontal", pad=0.12, shrink=0.6, aspect=25)
    cbar.set_label(r"Residual OLS ($e_i = Y_i - \hat{Y}_i$)", fontsize=10, labelpad=6)
    cbar.ax.tick_params(labelsize=9)
    
    # Setting peta
    ax.set_title("Peta Persebaran Spasial Residual Model OLS Global (Pulau Jawa, n=119)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Bujur (°E)", fontsize=10, labelpad=6)
    ax.set_ylabel("Lintang (°S)", fontsize=10, labelpad=6)
    ax.grid(True, linestyle=":", alpha=0.5)
    
    # Keterangan konteks
    caption = (
        "Catatan: Titik koordinat adalah representasi lokasi wilayah (geocoding administratif), bukan centroid geometris.\n"
        "Warna biru (residual < 0): IPM aktual lebih rendah daripada prediksi OLS. Warna merah (residual > 0): IPM aktual lebih tinggi daripada prediksi OLS.\n"
        "Keberadaan autokorelasi spasial residual didukung oleh hasil uji Moran's I (I = 0.2045; p = 0.0003), bukan hanya berdasarkan pola warna pada peta."
    )
    plt.figtext(0.5, -0.05, caption, wrap=True, horizontalalignment="center", fontsize=8.5, color="#555555")
    
    out_path = OUTPUT_PETA_DIR / "peta_persebaran_residual_ols.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[OK] Peta Persebaran Spasial Residual OLS berhasil disimpan: {out_path}")


def main():
    print("=" * 70)
    print("  MEMBUAT VISUALISASI DIAGNOSTIK RESIDUAL OLS")
    print("=" * 70)
    
    # 1. Memuat data residual OLS
    if not RESIDUAL_PATH.exists():
        raise FileNotFoundError(f"File residual OLS tidak ditemukan di {RESIDUAL_PATH}")
    df_res = pd.read_csv(RESIDUAL_PATH)
    print(f"Residual OLS dimuat: {len(df_res)} baris.")
    
    # 2. Memuat data koordinat wilayah dari data_jawa.csv
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"File data tidak ditemukan di {DATA_PATH}")
    df_data = pd.read_csv(DATA_PATH)
    print(f"Data koordinat dimuat: {len(df_data)} baris.")
    
    # Gabungkan residual dengan koordinat berdasarkan nama kabupaten_kota
    df_merged = pd.merge(df_res, df_data[["kabupaten_kota", "lintang", "bujur"]], on="kabupaten_kota", how="left")
    assert len(df_merged) == len(df_res), "Jumlah baris penggabungan tidak cocok!"
    assert not df_merged["lintang"].isna().any(), "Ada koordinat yang bernilai NaN!"
    
    # 3. Menghasilkan visualisasi
    print("\n[1/3] Membuat Residual vs Fitted Plot...")
    plot_residual_vs_fitted(df_res)
    
    print("\n[2/3] Membuat Q-Q Plot Residual...")
    plot_qq_residual(df_res)
    
    print("\n[3/3] Membuat Peta Persebaran Spasial Residual OLS...")
    plot_peta_residual(df_merged)
    
    print("\n" + "=" * 70)
    print("  SEMUA VISUALISASI DIAGNOSTIK RESIDUAL OLS BERHASIL DIBUAT")
    print("=" * 70)


if __name__ == "__main__":
    main()

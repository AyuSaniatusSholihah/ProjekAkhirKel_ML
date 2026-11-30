"""
================================================================================
Modul 01: Exploratory Data Analysis (EDA) - 01_eksplorasi.py
================================================================================
Penelitian : Analisis OLS vs GWR Pengaruh Pilar Digitalisasi (IMDI 2024) 
             terhadap Indeks Pembangunan Manusia (IPM 2024) di Pulau Jawa (n=119)
Deskripsi  :
  1. Menghitung statistik deskriptif (Mean, Median, Min, Max, StdDev, Q1, Q3, IQR).
  2. Menganalisis sebaran data dengan histogram masing-masing variabel.
  3. Menghitung korelasi linier Pearson beserta p-value dan visualisasi heatmap.
     (Korelasi hanya menunjukkan keterkaitan linier, bukan hubungan sebab-akibat).
  4. Menyajikan peta persebaran spasial titik representatif wilayah untuk 4 variabel
     (titik koordinat adalah hasil geocoding wilayah, bukan centroid geometris).
Keluaran   :
  - output/eda/tabel/statistik_deskriptif.csv
  - output/eda/tabel/matriks_korelasi_pearson.csv
  - output/eda/tabel/pvalue_korelasi_pearson.csv
  - output/eda/grafik/histogram_distribusi.png
  - output/eda/grafik/heatmap_korelasi.png
  - output/eda/peta/peta_persebaran_spasial.png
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

# Konfigurasi Path
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "data_jawa.csv"
OUTPUT_DIR = BASE_DIR / "output" / "eda"
TABEL_DIR = OUTPUT_DIR / "tabel"
GRAFIK_DIR = OUTPUT_DIR / "grafik"
PETA_DIR = OUTPUT_DIR / "peta"

# Pastikan folder output tersedia
for d in [TABEL_DIR, GRAFIK_DIR, PETA_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Definisi Variabel
VARS = ["ipm", "x1_infrastruktur", "x2_keterampilan", "x3_pemberdayaan"]
LABELS = {
    "ipm": "IPM (Indeks Pembangunan Manusia)",
    "x1_infrastruktur": "X1 (Infrastruktur & Ekosistem)",
    "x2_keterampilan": "X2 (Keterampilan Digital)",
    "x3_pemberdayaan": "X3 (Pemberdayaan Digital)"
}


def muat_data():
    """Membaca dan memvalidasi dataset."""
    if not DATA_PATH.exists():
        sys.exit(f"[X] File data tidak ditemukan: {DATA_PATH}")
    df = pd.read_csv(DATA_PATH)
    if len(df) != 119:
        sys.exit(f"[X] Jumlah baris = {len(df)}, seharusnya 119.")
    for v in VARS + ["lintang", "bujur"]:
        if v not in df.columns:
            sys.exit(f"[X] Kolom '{v}' tidak ditemukan di dataset.")
    return df


def hitung_statistik_deskriptif(df):
    """Menghitung statistik deskriptif lengkap dengan metode kuartil linear (Type 7)."""
    hasil = []
    for col in VARS:
        s = df[col]
        n = len(s)
        mean_val = s.mean()
        std_val = s.std(ddof=1)
        min_val = s.min()
        max_val = s.max()
        # Metode linear interpolation (Type 7) standar Pandas
        q1_val = s.quantile(0.25, interpolation="linear")
        med_val = s.quantile(0.50, interpolation="linear")
        q3_val = s.quantile(0.75, interpolation="linear")
        iqr_val = q3_val - q1_val

        hasil.append({
            "variabel": col,
            "label": LABELS[col],
            "n": n,
            "mean": round(mean_val, 4),
            "std_dev": round(std_val, 4),
            "minimum": round(min_val, 4),
            "q1": round(q1_val, 4),
            "median": round(med_val, 4),
            "q3": round(q3_val, 4),
            "maksimum": round(max_val, 4),
            "iqr": round(iqr_val, 4)
        })

    df_desc = pd.DataFrame(hasil)
    out_path = TABEL_DIR / "statistik_deskriptif.csv"
    df_desc.to_csv(out_path, index=False)
    print(f"[✓] Statistik deskriptif disimpan: {out_path}")
    return df_desc


def buat_histogram(df):
    """Membuat histogram distribusi untuk ke-4 variabel."""
    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    axes = axes.flatten()

    colors = ["#2b5c8f", "#2a9d8f", "#e76f51", "#8338ec"]

    for i, col in enumerate(VARS):
        ax = axes[i]
        vals = df[col]
        mean_val = vals.mean()
        med_val = vals.median()

        # Histogram
        counts, bins, patches = ax.hist(
            vals, bins=12, color=colors[i], edgecolor="black", alpha=0.75, rwidth=0.9
        )

        # Garis Mean & Median
        ax.axvline(mean_val, color="red", linestyle="--", linewidth=1.5, label=f"Mean: {mean_val:.2f}")
        ax.axvline(med_val, color="darkgreen", linestyle="-.", linewidth=1.5, label=f"Median: {med_val:.2f}")

        ax.set_title(LABELS[col], fontsize=12, fontweight="bold", pad=8)
        ax.set_xlabel("Nilai", fontsize=10)
        ax.set_ylabel("Frekuensi (Jumlah Wilayah)", fontsize=10)
        ax.grid(axis="y", linestyle=":", alpha=0.6)
        ax.legend(frameon=True, fontsize=9, loc="upper right")

    plt.suptitle("Histogram Distribusi Variabel Penelitian (n = 119 Kabupaten/Kota)", fontsize=14, fontweight="bold", y=0.98)
    plt.tight_layout()
    out_path = GRAFIK_DIR / "histogram_distribusi.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[✓] Grafik histogram disimpan: {out_path}")


def analisis_korelasi(df):
    """Menghitung matriks korelasi Pearson beserta p-value dan membuat heatmap."""
    n_vars = len(VARS)
    corr_matrix = np.zeros((n_vars, n_vars))
    pval_matrix = np.zeros((n_vars, n_vars))

    for i in range(n_vars):
        for j in range(n_vars):
            r, p = stats.pearsonr(df[VARS[i]], df[VARS[j]])
            corr_matrix[i, j] = r
            pval_matrix[i, j] = p

    df_corr = pd.DataFrame(corr_matrix, index=VARS, columns=VARS).round(4)
    df_pval = pd.DataFrame(pval_matrix, index=VARS, columns=VARS).round(4)

    path_corr = TABEL_DIR / "matriks_korelasi_pearson.csv"
    path_pval = TABEL_DIR / "pvalue_korelasi_pearson.csv"
    df_corr.to_csv(path_corr)
    df_pval.to_csv(path_pval)
    print(f"[✓] Matriks korelasi Pearson disimpan: {path_corr}")
    print(f"[✓] Matriks p-value korelasi disimpan: {path_pval}")

    # Heatmap Korelasi
    fig, ax = plt.subplots(figsize=(8.5, 7.2))
    cax = ax.imshow(corr_matrix, cmap="coolwarm", vmin=-1.0, vmax=1.0)
    cbar = fig.colorbar(cax, fraction=0.046, pad=0.04)
    cbar.set_label("Koefisien Korelasi Pearson (r)", fontsize=10)

    short_labels = ["IPM (Y)", "X1 (Infrastruktur)", "X2 (Keterampilan)", "X3 (Pemberdayaan)"]
    ax.set_xticks(range(n_vars))
    ax.set_yticks(range(n_vars))
    ax.set_xticklabels(short_labels, fontsize=10, rotation=15, ha="right")
    ax.set_yticklabels(short_labels, fontsize=10)

    # Anotasi teks r dan p-value
    for i in range(n_vars):
        for j in range(n_vars):
            r_val = corr_matrix[i, j]
            p_val = pval_matrix[i, j]
            sig_mark = "***" if p_val < 0.001 else ("**" if p_val < 0.01 else ("*" if p_val < 0.05 else ""))
            if i == j:
                teks = "1.000\n(-)"
            else:
                p_teks = "p < 0.001" if p_val < 0.001 else f"p = {p_val:.3f}"
                teks = f"{r_val:.3f}{sig_mark}\n({p_teks})"
            warna_teks = "white" if abs(r_val) > 0.45 else "black"
            ax.text(j, i, teks, ha="center", va="center", color=warna_teks, fontsize=9.5, fontweight="bold")

    ax.set_title("Heatmap Korelasi Pearson Antarvariabel Penelitian\n(n = 119 Kabupaten/Kota Pulau Jawa)", fontsize=12, fontweight="bold", pad=12)
    fig.text(
        0.5, 0.02,
        "*Catatan: Nilai korelasi hanya menunjukkan derajat keterkaitan linier, BUKAN hubungan sebab-akibat (kausalitas).\nSignifikansi: * p < 0.05, ** p < 0.01, *** p < 0.001.",
        ha="center", va="bottom", fontsize=9, style="italic"
    )

    plt.tight_layout(rect=[0, 0.08, 1, 0.98])
    out_path = GRAFIK_DIR / "heatmap_korelasi.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[✓] Heatmap korelasi disimpan: {out_path}")

    return df_corr, df_pval


def buat_peta_persebaran_spasial(df):
    """
    Membuat peta persebaran titik untuk IPM, X1, X2, dan X3.
    Titik koordinat merepresentasikan geocoding/pusat administratif wilayah (bukan centroid geometris).
    """
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    axes = axes.flatten()

    cmaps = ["YlOrRd", "Blues", "Purples", "YlGn"]

    for i, col in enumerate(VARS):
        ax = axes[i]
        vals = df[col]

        sc = ax.scatter(
            df["bujur"], df["lintang"],
            c=vals, cmap=cmaps[i], s=75,
            edgecolors="black", linewidth=0.7, alpha=0.9
        )
        cbar = fig.colorbar(sc, ax=ax, fraction=0.03, pad=0.02)
        cbar.set_label(f"Skor {col.upper()}", fontsize=9)

        ax.set_title(LABELS[col], fontsize=11, fontweight="bold", pad=6)
        ax.set_xlabel("Bujur (°E)", fontsize=9)
        ax.set_ylabel("Lintang (°S)", fontsize=9)
        ax.grid(True, linestyle=":", alpha=0.5)

        # Atur batas koordinat Pulau Jawa
        ax.set_xlim(105.5, 114.8)
        ax.set_ylim(-8.6, -5.5)

    plt.suptitle(
        "Peta Persebaran Spasial Variabel Penelitian di Pulau Jawa (n = 119)\n"
        "(Catatan: Titik koordinat merupakan hasil geocoding wilayah administratif, bukan centroid poligon geometris)",
        fontsize=13, fontweight="bold", y=0.98
    )
    plt.tight_layout()
    out_path = PETA_DIR / "peta_persebaran_spasial.png"
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[✓] Peta persebaran spasial disimpan: {out_path}")


def main():
    print("=" * 70)
    print("   EKSEKUSI EXPLORATORY DATA ANALYSIS (EDA) - 01_eksplorasi.py")
    print("=" * 70)
    df = muat_data()
    print(f"[+] Data berhasil dimuat: {len(df)} observasi.")

    df_desc = hitung_statistik_deskriptif(df)
    buat_histogram(df)
    df_corr, df_pval = analisis_korelasi(df)
    buat_peta_persebaran_spasial(df)

    print("=" * 70)
    print("STATUS: EDA SELESAI. Seluruh output tabel, grafik, dan peta berhasil dibuat.")
    print("=" * 70)


if __name__ == "__main__":
    main()

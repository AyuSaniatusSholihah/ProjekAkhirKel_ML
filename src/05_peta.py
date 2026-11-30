"""
================================================================================
Modul 05: Visualisasi Peta dan Grafik Penelitian (src/05_peta.py)
================================================================================
Peran: Visualisasi Penelitian (Nisa)
Deskripsi:
  Membuat visualisasi peta spasial dan grafik evaluasi akademik (Gambar 2 s.d. 8)
  berdasarkan hasil analisis OLS dan GWR revisi (model Gaussian Adaptive k=11):
  - Gambar 2 & 3: Peta persebaran spasial variabel penelitian (IPM, X1, X2, X3).
  - Gambar 4: Kurva evaluasi skor Leave-One-Out Cross-Validation (CV) 6 model.
  - Gambar 5: Peta koefisien lokal b1 (Pilar Infrastruktur & Ekosistem Digital).
  - Gambar 6: Peta koefisien lokal b2 (Pilar Keterampilan Digital).
  - Gambar 7: Peta koefisien lokal b3 (Pilar Pemberdayaan Digital).
  - Gambar 8: Peta sebaran Local R^2 (daya penjelas lokal model GWR).

Ketentuan Metodologis & Desain:
  1. Koefisien tidak signifikan secara lokal (p >= 0.05 dua sisi) diwarnai abu-abu netral (#B0B0B0).
  2. Wilayah signifikan diwarnai dengan gradasi warna jelas sesuai arah dan besaran koefisien.
  3. Menyertakan catatan inferensial membedakan signifikansi lokal (|t| > 1.96) dengan
     hasil uji heterogenitas spasial Monte Carlo (B=1000, seed=42).
  4. Kurva CV menampilkan minimum interior Adaptive dan tren penurunan Fixed secara jujur
     (956.77 km dicatat sebagai batas bentang fisis Pulau Jawa, bukan minimum optimal).
  5. Local R^2 dihitung secara eksak berbasis pembobotan WLS lokal:
     y_hat_ij = X_j * beta_i, Local R^2_i = 1 - RSS_i / TSS_i.
  6. Seluruh gambar disimpan dalam format PNG beresolusi tinggi (DPI 300) di output/gambar/.
================================================================================
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.lines import Line2D
from scipy.spatial.distance import cdist

# Setup path modul
CURRENT_DIR = Path(__file__).resolve().parent
BASE_DIR = CURRENT_DIR.parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

import config
import utils

# Pastikan direktori output gambar tersedia
OUTPUT_GAMBAR_DIR = BASE_DIR / "output" / "gambar"
OUTPUT_GAMBAR_DIR.mkdir(parents=True, exist_ok=True)

# Konfigurasi style font matplotlib untuk publikasi akademik
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.labelsize": 10,
    "axes.titlesize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "figure.titlesize": 13,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight"
})


# ==============================================================================
# 1. GAMBAR 2 & 3: PERSEBARAN SPASIAL VARIABEL PENELITIAN
# ==============================================================================
def buat_gambar2_3(df_data):
    """
    Menghasilkan Gambar 2 & 3: Peta persebaran spasial variabel penelitian di Pulau Jawa.
    Disajikan dalam format multi-panel (2x2 grid):
      (a) IPM (Y), (b) X1 (Infrastruktur), (c) X2 (Keterampilan), (d) X3 (Pemberdayaan).
    """
    fig, axes = plt.subplots(2, 2, figsize=(15, 9))
    axes = axes.flatten()

    vars_info = [
        ("ipm", "Indeks Pembangunan Manusia (IPM)", "YlOrRd", "Skor IPM"),
        ("x1_infrastruktur", "X1: Pilar Infrastruktur & Ekosistem Digital", "Blues", "Skor X1"),
        ("x2_keterampilan", "X2: Pilar Keterampilan Digital", "Purples", "Skor X2"),
        ("x3_pemberdayaan", "X3: Pilar Pemberdayaan Digital", "YlGn", "Skor X3")
    ]

    for i, (col, title, cmap, label_cbar) in enumerate(vars_info):
        ax = axes[i]
        vals = df_data[col]

        sc = ax.scatter(
            df_data["bujur"], df_data["lintang"],
            c=vals, cmap=cmap, s=70,
            edgecolors="#222222", linewidth=0.6, alpha=0.92, zorder=3
        )
        cbar = fig.colorbar(sc, ax=ax, fraction=0.032, pad=0.02)
        cbar.set_label(label_cbar, fontsize=9)
        cbar.ax.tick_params(labelsize=8)

        panel_letter = chr(97 + i)
        ax.set_title(f"({panel_letter}) {title}", fontsize=11, fontweight="bold", pad=8)
        ax.set_xlabel("Bujur Geografis (°E)", fontsize=9)
        ax.set_ylabel("Lintang Geografis (°S)", fontsize=9)
        ax.grid(True, linestyle=":", alpha=0.5, color="#888888", zorder=1)
        ax.set_xlim(105.4, 114.8)
        ax.set_ylim(-8.6, -5.6)
        ax.set_facecolor("#FAFAFA")

    plt.suptitle(
        "Gambar 2 & 3: Peta Persebaran Spasial Variabel Penelitian di Pulau Jawa (n = 119)\n"
        "(Koordinat titik merepresentasikan pusat administratif kabupaten/kota, WGS84)",
        fontsize=12, fontweight="bold", y=0.98
    )
    plt.tight_layout(rect=[0, 0.02, 1, 0.95])
    out_path = OUTPUT_GAMBAR_DIR / "gambar2_3_persebaran.png"
    plt.savefig(out_path)
    plt.close()
    print(f"[✓] Gambar 2 & 3 berhasil dibuat: {out_path}")


# ==============================================================================
# 2. GAMBAR 4: KURVA CROSS-VALIDATION (CV) 6 MODEL GWR
# ==============================================================================
def buat_gambar4(df_cv):
    """
    Menghasilkan Gambar 4: Kurva skor Leave-One-Out Cross-Validation (CV).
    Panel kiri: Tipe Adaptive (k = 10 s.d. 118).
    Panel kanan: Tipe Fixed (h = 50 s.d. 3000 km).
    """
    fig, (ax_adp, ax_fix) = plt.subplots(1, 2, figsize=(14, 6))

    kernel_styles = {
        "gaussian": {"color": "#1f77b4", "label": "Gaussian", "ls": "-", "marker": "o"},
        "bisquare": {"color": "#2ca02c", "label": "Bisquare", "ls": "--", "marker": "s"},
        "exponential": {"color": "#d62728", "label": "Exponential", "ls": ":", "marker": "^"}
    }

    # --- Panel Kiri: Adaptive ---
    df_adp = df_cv[df_cv["tipe"] == "Adaptive"]
    for kernel, style in kernel_styles.items():
        sub = df_adp[df_adp["kernel"] == kernel].sort_values("bandwidth")
        ax_adp.plot(
            sub["bandwidth"], sub["cv"],
            label=f"Adaptive {style['label']}",
            color=style["color"], linestyle=style["ls"],
            linewidth=1.8, alpha=0.85
        )

    # Tandai titik minimum global Adaptive yang valid
    # Gaussian Adaptive k=11
    sub_gauss = df_adp[df_adp["kernel"] == "gaussian"]
    min_gauss = sub_gauss.loc[sub_gauss["cv"].idxmin()]
    ax_adp.scatter(
        [min_gauss["bandwidth"]], [min_gauss["cv"]],
        color="#1f77b4", s=90, edgecolors="black", zorder=5
    )
    ax_adp.annotate(
        f"Minimum Global:\nk = {int(min_gauss['bandwidth'])}, CV = {min_gauss['cv']:.4f}",
        xy=(min_gauss["bandwidth"], min_gauss["cv"]),
        xytext=(min_gauss["bandwidth"] + 8, min_gauss["cv"] - 0.05),
        arrowprops=dict(facecolor="#1f77b4", arrowstyle="->", lw=1.2),
        fontsize=8.5, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="#EBF5FB", ec="#1f77b4", alpha=0.9)
    )

    # Bisquare Adaptive k=28
    sub_bi = df_adp[df_adp["kernel"] == "bisquare"]
    min_bi = sub_bi.loc[sub_bi["cv"].idxmin()]
    ax_adp.scatter(
        [min_bi["bandwidth"]], [min_bi["cv"]],
        color="#2ca02c", s=90, edgecolors="black", zorder=5
    )
    ax_adp.annotate(
        f"Minimum Interior:\nk = {int(min_bi['bandwidth'])}, CV = {min_bi['cv']:.4f}",
        xy=(min_bi["bandwidth"], min_bi["cv"]),
        xytext=(min_bi["bandwidth"] + 8, min_bi["cv"] + 0.12),
        arrowprops=dict(facecolor="#2ca02c", arrowstyle="->", lw=1.2),
        fontsize=8.5, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="#EAFAF1", ec="#2ca02c", alpha=0.9)
    )

    ax_adp.set_title("(a) Adaptive Bandwidth (k = 10 s.d. 118)", fontsize=11, fontweight="bold")
    ax_adp.set_xlabel("Jumlah Tetangga Terdekat (k)", fontsize=10)
    ax_adp.set_ylabel("Skor Cross-Validation (CV)", fontsize=10)
    ax_adp.grid(True, linestyle=":", alpha=0.6)
    ax_adp.legend(frameon=True, loc="upper right")
    ax_adp.set_ylim(13.6, 14.8)

    # --- Panel Kanan: Fixed ---
    df_fix = df_cv[df_cv["tipe"] == "Fixed"]
    for kernel, style in kernel_styles.items():
        sub = df_fix[df_fix["kernel"] == kernel].sort_values("bandwidth")
        ax_fix.plot(
            sub["bandwidth"], sub["cv"],
            label=f"Fixed {style['label']}",
            color=style["color"], linestyle=style["ls"],
            linewidth=1.8, marker=style["marker"], markersize=4, alpha=0.85
        )

    # Garis batas bentang fisis maksimum Pulau Jawa (956.77 km)
    ax_fix.axvline(
        x=956.77, color="#E74C3C", linestyle="--", linewidth=1.5,
        label="Batas Bentang Jawa (956,77 km)"
    )
    # Garis horizontal batas OLS global (CV = 13.8079)
    ax_fix.axhline(
        y=13.8079, color="#7F8C8D", linestyle=":", linewidth=1.5,
        label="Batas Asimtot OLS Global (13,8079)"
    )

    ax_fix.annotate(
        "Fixed CV monoton menurun;\n956,77 km BUKAN minimum optimal\n(CV terus mendekati OLS)",
        xy=(956.77, 14.1),
        xytext=(1150, 14.35),
        arrowprops=dict(facecolor="#E74C3C", arrowstyle="->", lw=1.2),
        fontsize=8.5, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="#FDEDEC", ec="#E74C3C", alpha=0.9)
    )

    ax_fix.set_title("(b) Fixed Bandwidth (h = 50 s.d. 3.000 km)", fontsize=11, fontweight="bold")
    ax_fix.set_xlabel("Bandwidth Jarak (km)", fontsize=10)
    ax_fix.set_ylabel("Skor Cross-Validation (CV)", fontsize=10)
    ax_fix.grid(True, linestyle=":", alpha=0.6)
    ax_fix.legend(frameon=True, loc="upper right")
    ax_fix.set_ylim(13.6, 15.2)

    plt.suptitle(
        "Gambar 4: Evaluasi Skor Cross-Validation (CV) pada Enam Kombinasi Model GWR\n"
        "(Catatan Metodologis: Model Fixed tidak memiliki minimum interior pada batas spasial Pulau Jawa)",
        fontsize=12, fontweight="bold", y=0.98
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.94])
    out_path = OUTPUT_GAMBAR_DIR / "gambar4_kurva_cv.png"
    plt.savefig(out_path)
    plt.close()
    print(f"[✓] Gambar 4 berhasil dibuat: {out_path}")


# ==============================================================================
# 3. HELPER: PLOTTING PETA KOEFISIEN LOKAL DENGAN SIGNIFIKANSI
# ==============================================================================
def plot_peta_koefisien_lokal(
    df_data, df_koef, var_coef, var_pval,
    title_text, var_label, out_filename,
    mc_pval, cmap_sig="YlOrRd", fig_num=5
):
    """
    Fungsi pembuat peta koefisien lokal dengan standar akademik:
    - Wilayah tidak signifikan (p >= 0.05 dua sisi) diwarnai abu-abu netral (#B0B0B0).
    - Wilayah signifikan diwarnai dengan colormap kontinyu sesuai nilai koefisien.
    - Menyertakan catatan inferensial eksplisit membedakan signifikansi lokal dengan
      uji heterogenitas spasial Monte Carlo (B=1000).
    """
    # Gabungkan koordinat dengan koefisien
    coords_lon = df_data["bujur"].values
    coords_lat = df_data["lintang"].values
    coef_vals = df_koef[var_coef].values
    p_vals = df_koef[var_pval].values

    sig_mask = p_vals < 0.05
    n_sig = int(np.sum(sig_mask))
    n_insig = int(len(p_vals) - n_sig)

    fig, ax = plt.subplots(figsize=(13, 6))

    # 1. Plot wilayah tidak signifikan (Abu-abu netral)
    if n_insig > 0:
        ax.scatter(
            coords_lon[~sig_mask], coords_lat[~sig_mask],
            c="#B0B0B0", s=65, edgecolors="#666666", linewidth=0.6,
            alpha=0.75, zorder=2, label=f"Tidak Signifikan (p \u2265 0,05; n = {n_insig})"
        )

    # 2. Plot wilayah signifikan (Gradasi warna)
    if n_sig > 0:
        sc = ax.scatter(
            coords_lon[sig_mask], coords_lat[sig_mask],
            c=coef_vals[sig_mask], cmap=cmap_sig, s=75,
            edgecolors="#222222", linewidth=0.7, alpha=0.95, zorder=3,
            label=f"Signifikan (p < 0,05; n = {n_sig})"
        )
        cbar = fig.colorbar(sc, ax=ax, fraction=0.024, pad=0.02)
        cbar.set_label(f"Besaran Koefisien Lokal ({var_label})", fontsize=9)
        cbar.ax.tick_params(labelsize=8)

    ax.set_title(title_text, fontsize=11, fontweight="bold", pad=8)
    ax.set_xlabel("Bujur Geografis (°E)", fontsize=9)
    ax.set_ylabel("Lintang Geografis (°S)", fontsize=9)
    ax.grid(True, linestyle=":", alpha=0.5, color="#888888", zorder=1)
    ax.set_xlim(105.4, 114.8)
    ax.set_ylim(-8.6, -5.6)
    ax.set_facecolor("#FAFAFA")

    # Legenda penanda signifikansi
    legend_elements = []
    if n_sig > 0:
        legend_elements.append(
            Line2D([0], [0], marker="o", color="w", label=f"Signifikan Lokal (p < 0,05, n = {n_sig})",
                   markerfacecolor="#D9534F" if cmap_sig == "YlOrRd" else "#2E86C1",
                   markersize=8, markeredgecolor="black")
        )
    if n_insig > 0:
        legend_elements.append(
            Line2D([0], [0], marker="o", color="w", label=f"Tidak Signifikan (p \u2265 0,05, n = {n_insig})",
                   markerfacecolor="#B0B0B0", markersize=8, markeredgecolor="#666666")
        )

    ax.legend(handles=legend_elements, loc="lower right", frameon=True, fontsize=8.5, framealpha=0.92)

    # Catatan inferensial akademis di bawah grafik
    catatan = (
        f"* Catatan Inferensial (Model GWR Gaussian Adaptive k=11):\n"
        f"  - Signifikansi Lokal diuji melalui uji-t dua sisi (\u03b1 = 0,05, |t| > 1,96).\n"
        f"  - Uji Heterogenitas Spasial Global Monte Carlo (B = 1.000, seed = 42): p-value = {mc_pval:.4f}.\n"
        f"    Keputusan: Gagal menolak H0 (tidak ditemukan bukti heterogenitas spasial yang signifikan pada \u03b1 = 5%).\n"
        f"    Variasi koefisien lokal di atas merefleksikan fluktuasi estimasi lokal sampel, bukan bukti heterogenitas struktural."
    )
    fig.text(
        0.12, -0.04, catatan,
        ha="left", va="top", fontsize=8.2, style="italic", color="#2C3E50"
    )

    out_path = OUTPUT_GAMBAR_DIR / out_filename
    plt.savefig(out_path)
    plt.close()
    print(f"[✓] Gambar {fig_num} berhasil dibuat: {out_path}")


# ==============================================================================
# 4. GAMBAR 8: PETA SEBARAN LOCAL R-SQUARED
# ==============================================================================
def buat_gambar8(df_data, df_koef):
    """
    Menghasilkan Gambar 8: Peta sebaran spasial Local R^2 (daya penjelas lokal).
    Local R^2 dihitung secara eksak dari pembobotan WLS lokal:
      y_hat_ij = X_j @ beta_i
      RSS_i = sum_j w_ij * (y_j - y_hat_ij)^2
      TSS_i = sum_j w_ij * (y_j - y_bar_wi)^2
      Local R^2_i = 1 - RSS_i / TSS_i
    """
    n = len(df_data)
    y = df_data["ipm"].values

    # Hitung koordinat proyeksi UTM km
    east_km, north_km = utils.latlon_to_utm49s(df_data["bujur"].values, df_data["lintang"].values)
    coords_km = np.column_stack([east_km, north_km])
    dists = cdist(coords_km, coords_km)

    # Matriks bobot Gaussian Adaptive k=11
    k = 11
    W = np.zeros((n, n))
    for i in range(n):
        d_i = dists[i, :]
        d_sorted = np.sort(d_i)
        b_i = d_sorted[k - 1]
        W[i, :] = np.exp(-0.5 * (d_i / b_i)**2)

    # Design matriks X
    # Periksa apakah X dipusatkan sesuai config
    X_raw = df_data[["x1_infrastruktur", "x2_keterampilan", "x3_pemberdayaan"]].values
    X_mat = X_raw - X_raw.mean(axis=0) if config.PUSATKAN_X else X_raw
    Xd = np.column_stack([np.ones(n), X_mat])

    # Koefisien lokal beta_i
    betas = df_koef[["b0_intercept", "b1_x1", "b2_x2", "b3_x3"]].values

    # Hitung Local R^2 untuk setiap lokasi i
    local_r2 = np.zeros(n)
    for i in range(n):
        w_i = W[i, :]
        beta_i = betas[i, :]
        y_hat_ij = Xd @ beta_i
        rss_i = np.sum(w_i * ((y - y_hat_ij)**2))
        y_bar_wi = np.sum(w_i * y) / np.sum(w_i)
        tss_i = np.sum(w_i * ((y - y_bar_wi)**2))
        local_r2[i] = 1.0 - (rss_i / tss_i)

    # Verifikasi integritas nilai
    r2_min = local_r2.min()
    r2_max = local_r2.max()
    r2_mean = local_r2.mean()
    r2_med = np.median(local_r2)

    fig, ax = plt.subplots(figsize=(13, 6))

    sc = ax.scatter(
        df_data["bujur"], df_data["lintang"],
        c=local_r2, cmap="YlGnBu", s=75,
        edgecolors="#222222", linewidth=0.7, alpha=0.95, zorder=3
    )
    cbar = fig.colorbar(sc, ax=ax, fraction=0.024, pad=0.02)
    cbar.set_label("Nilai Local R² (Koefisien Determinasi Lokal)", fontsize=9)
    cbar.ax.tick_params(labelsize=8)

    ax.set_title(
        "Gambar 8: Peta Sebaran Spasial Local R² Model GWR Gaussian Adaptive (k = 11)\n"
        f"(Rerata: {r2_mean:.4f} | Median: {r2_med:.4f} | Rentang: [{r2_min:.4f}, {r2_max:.4f}])",
        fontsize=11, fontweight="bold", pad=8
    )
    ax.set_xlabel("Bujur Geografis (°E)", fontsize=9)
    ax.set_ylabel("Lintang Geografis (°S)", fontsize=9)
    ax.grid(True, linestyle=":", alpha=0.5, color="#888888", zorder=1)
    ax.set_xlim(105.4, 114.8)
    ax.set_ylim(-8.6, -5.6)
    ax.set_facecolor("#FAFAFA")

    catatan = (
        f"* Catatan Metodologis:\n"
        f"  - Local R² dihitung berbasis WLS: Local R²_i = 1 - RSS_i / TSS_i, di mana y_hat_ij = X_j \u03b2_i menggunakan bobot w_ij (Gaussian k=11).\n"
        f"  - Daya penjelas lokal model GWR berada pada rentang {r2_min:.2%} s.d. {r2_max:.2%} (R-squared OLS Global = 53,23%).\n"
        f"  - Nilai Local R² lebih tinggi di wilayah dengan fit model lokal yang lebih kuat (wilayah Jawa bagian tengah dan barat)."
    )
    fig.text(
        0.12, -0.04, catatan,
        ha="left", va="top", fontsize=8.2, style="italic", color="#2C3E50"
    )

    out_path = OUTPUT_GAMBAR_DIR / "gambar8_local_r2.png"
    plt.savefig(out_path)
    plt.close()
    print(f"[✓] Gambar 8 berhasil dibuat: {out_path}")

    # Simpan juga tabel Local R2 untuk keterlacakan data audit
    df_out_r2 = df_data[["provinsi", "kabupaten_kota", "bujur", "lintang"]].copy()
    df_out_r2["local_r2"] = local_r2
    df_out_r2.to_csv(BASE_DIR / "output" / "gwr_revisi" / "tabel" / "local_r2_gaussian_adaptive_k11.csv", index=False)
    print(f"[✓] Data Local R2 disimpan ke tabel revisi: local_r2_gaussian_adaptive_k11.csv")


# ==============================================================================
# MAIN FUNCTION
# ==============================================================================
def main():
    print("=" * 75)
    print("   EKSEKUSI PEMBUATAN VISUALISASI PENELITIAN (src/05_peta.py)")
    print("=" * 75)

    # 1. Muat dataset dan output terverifikasi
    path_data = BASE_DIR / "data" / "data_jawa.csv"
    path_cv = BASE_DIR / "output" / "tabel" / "semua_kurva_cv_6model.csv"
    path_koef = BASE_DIR / "output" / "gwr_revisi" / "tabel" / "koef_lokal_gwr_gaussian_adaptive.csv"

    print(f"[*] Membaca data: {path_data}")
    df_data = pd.read_csv(path_data)
    print(f"[*] Membaca data kurva CV: {path_cv}")
    df_cv = pd.read_csv(path_cv)
    print(f"[*] Membaca koefisien lokal GWR: {path_koef}")
    df_koef = pd.read_csv(path_koef)

    # 2. Gambar 2 & 3
    print("\n[1/5] Membuat Gambar 2 & 3 (Peta Persebaran Spasial)...")
    buat_gambar2_3(df_data)

    # 3. Gambar 4
    print("\n[2/5] Membuat Gambar 4 (Kurva Evaluasi CV 6 Model)...")
    buat_gambar4(df_cv)

    # 4. Gambar 5: Koefisien X1
    # Hasil Monte Carlo B=1000: p = 0.3686
    print("\n[3/5] Membuat Gambar 5 (Peta Koefisien Lokal X1)...")
    plot_peta_koefisien_lokal(
        df_data, df_koef,
        var_coef="b1_x1", var_pval="p_b1",
        title_text="Gambar 5: Peta Sebaran Spasial Koefisien Lokal Pilar Infrastruktur Digital (X1)",
        var_label="b1 (X1)", out_filename="gambar5_koef_x1.png",
        mc_pval=0.3686, cmap_sig="Blues", fig_num=5
    )

    # 5. Gambar 6: Koefisien X2
    # Hasil Monte Carlo B=1000: p = 0.3167
    print("\n[4/5] Membuat Gambar 6 (Peta Koefisien Lokal X2)...")
    plot_peta_koefisien_lokal(
        df_data, df_koef,
        var_coef="b2_x2", var_pval="p_b2",
        title_text="Gambar 6: Peta Sebaran Spasial Koefisien Lokal Pilar Keterampilan Digital (X2)",
        var_label="b2 (X2)", out_filename="gambar6_koef_x2.png",
        mc_pval=0.3167, cmap_sig="Purples", fig_num=6
    )

    # 6. Gambar 7: Koefisien X3
    # Hasil Monte Carlo B=1000: p = 0.6284
    print("\n[5/5] Membuat Gambar 7 (Peta Koefisien Lokal X3)...")
    plot_peta_koefisien_lokal(
        df_data, df_koef,
        var_coef="b3_x3", var_pval="p_b3",
        title_text="Gambar 7: Peta Sebaran Spasial Koefisien Lokal Pilar Pemberdayaan Digital (X3)",
        var_label="b3 (X3)", out_filename="gambar7_koef_x3.png",
        mc_pval=0.6284, cmap_sig="YlGn", fig_num=7
    )

    # 7. Gambar 8: Local R^2
    print("\n[Bonus/Final] Membuat Gambar 8 (Peta Sebaran Local R²)...")
    buat_gambar8(df_data, df_koef)

    print("\n" + "=" * 75)
    print("   [✓] SELURUH GAMBAR 2 S.D. 8 TELAH SELESAI DIBUAT DENGAN SUKSES!")
    print(f"   Lokasi berkas: {OUTPUT_GAMBAR_DIR}")
    print("=" * 75)


if __name__ == "__main__":
    main()

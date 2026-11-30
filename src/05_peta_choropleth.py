"""
================================================================================
Modul 05: Visualisasi Peta Choropleth Final (src/05_peta_choropleth.py)
================================================================================
Penelitian : Analisis Heterogenitas Spasial Pengaruh Pilar Digitalisasi (IMDI 2024)
             terhadap Indeks Pembangunan Manusia (IPM 2024) di Pulau Jawa (n=119)
Model GWR  : Gaussian Adaptive Bandwidth k = 11 (Terkalibrasi Global CV Terkecil)
Sumber Peta: Batas Administrasi Resmi BIG Skala 1:50.000 (Pembaruan September 2023)

Deskripsi:
  Menghasilkan 4 peta choropleth definitif berbasis batas poligon administrasi resmi:
  1. choropleth_koef_x1_revisi.png : Koefisien lokal b1 (Infrastruktur Digital, YlOrRd sekuensial)
  2. choropleth_koef_x2_revisi.png : Koefisien lokal b2 (Keterampilan Digital, Abu-abu n=113, Merah n=6)
  3. choropleth_koef_x3_revisi.png : Koefisien lokal b3 (Pemberdayaan Digital, Abu-abu n=104, Merah n=15)
  4. choropleth_local_r2.png       : Koefisien determinasi lokal Local R^2 (YlGnBu sekuensial)

Ketentuan Visual & Metodologis:
  - Uji signifikansi lokal dua sisi pada alpha = 0.05 (|t| > 1.96).
  - Wilayah tidak signifikan lokal diwarnai abu-abu netral (#C5C5C5).
  - Wilayah signifikan diwarnai dengan gradasi warna yang kontras dan jelas.
  - Setiap gambar memuat judul, legenda, colorbar, skala, sumber data BIG,
    serta catatan inferensial membedakan signifikansi lokal dengan uji global Monte Carlo.
  - Gambar disimpan dengan resolusi publikasi akademik (DPI 300) di output/gambar/.
================================================================================
"""

import sys
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.cm as cm
from matplotlib.patches import Polygon as MplPolygon, PathPatch
from matplotlib.path import Path as MplPath
from matplotlib.collections import PatchCollection
from matplotlib.lines import Line2D

# Setup Direktori Kerja Absolut
CURRENT_DIR = Path(__file__).resolve().parent
BASE_DIR = CURRENT_DIR.parent
SPASIAL_DIR = BASE_DIR / "data" / "spasial"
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


def convert_geometry_to_patches(geom):
    """
    Mengonversi geometri GeoJSON (Polygon / MultiPolygon) menjadi daftar matplotlib Patch.
    Menangani koordinat multi-dimensi (mengambil lon dan lat pada index 0 dan 1).
    """
    patches_list = []
    gtype = geom.get("type")
    coords = geom.get("coordinates", [])
    polys = [coords] if gtype == "Polygon" else coords

    for poly in polys:
        if not poly:
            continue
        ext = np.array(poly[0])[:, :2]
        if len(poly) > 1:
            verts = [ext]
            codes = [np.full(len(ext), MplPath.LINETO)]
            codes[0][0] = MplPath.MOVETO
            codes[0][-1] = MplPath.CLOSEPOLY
            for hole in poly[1:]:
                if not hole:
                    continue
                h = np.array(hole)[:, :2]
                c = np.full(len(h), MplPath.LINETO)
                c[0] = MplPath.MOVETO
                c[-1] = MplPath.CLOSEPOLY
                verts.append(h)
                codes.append(c)
            path = MplPath(np.concatenate(verts), np.concatenate(codes))
            patches_list.append(PathPatch(path))
        else:
            patches_list.append(MplPolygon(ext, closed=True))
    return patches_list


def render_choropleth(
    features, df_merged, val_col, pval_col,
    title_text, cbar_label, out_path,
    vmin=None, vmax=None,
    cmap_name="YlOrRd", mc_pval=None,
    catatan_khusus=None
):
    """
    Fungsi perender peta choropleth akademik untuk Pulau Jawa.
    """
    fig, ax = plt.subplots(figsize=(15, 6.5))

    # Kumpulkan patch dan warna
    patches_sig = []
    colors_sig = []
    patches_insig = []

    # Setup Colormap dan Normalizer sekuensial
    norm = mcolors.Normalize(vmin=vmin, vmax=vmax)
    colormap = plt.get_cmap(cmap_name)

    # Dictionary data untuk pencocokan cepat
    data_lookup = df_merged.set_index(["provinsi", "kabupaten_kota"]).to_dict("index")

    n_sig = 0
    n_insig = 0

    for feat in features:
        props = feat["properties"]
        key = (props.get("PROVINSI_CSV"), props.get("KABKOTA_CSV"))
        geom = feat.get("geometry")
        poly_patches = convert_geometry_to_patches(geom)

        if key in data_lookup:
            row = data_lookup[key]
            val = row[val_col]
            is_sig = (row[pval_col] < 0.05) if pval_col else True

            if is_sig:
                n_sig += 1
                color = colormap(norm(val))
                for p in poly_patches:
                    patches_sig.append(p)
                    colors_sig.append(color)
            else:
                n_insig += 1
                for p in poly_patches:
                    patches_insig.append(p)
        else:
            print(f"[!] Peringatan: Fitur tidak ditemukan di CSV: {key}")
            for p in poly_patches:
                patches_insig.append(p)

    # 1. Tambahkan wilayah tidak signifikan (Abu-abu netral #C5C5C5)
    if patches_insig:
        coll_insig = PatchCollection(
            patches_insig,
            facecolor="#C5C5C5",
            edgecolor="#707070",
            linewidth=0.45,
            alpha=0.9,
            zorder=2
        )
        ax.add_collection(coll_insig)

    # 2. Tambahkan wilayah signifikan (Berdasarkan gradasi colormap)
    if patches_sig:
        coll_sig = PatchCollection(
            patches_sig,
            facecolors=colors_sig,
            edgecolor="#222222",
            linewidth=0.55,
            alpha=0.95,
            zorder=3
        )
        ax.add_collection(coll_sig)

    # 3. Pengaturan Batas Koordinat Pulau Jawa
    ax.set_xlim(105.1, 115.8)
    ax.set_ylim(-8.8, -5.2)
    ax.set_aspect("equal")
    ax.set_facecolor("#F7F9F9")
    ax.grid(True, linestyle=":", alpha=0.5, color="#A0A0A0", zorder=1)
    ax.set_xlabel("Bujur Geografis (°E)", fontsize=9.5)
    ax.set_ylabel("Lintang Geografis (°S)", fontsize=9.5)
    ax.set_title(title_text, fontsize=11.5, fontweight="bold", pad=10)

    # 4. Tambahkan Colorbar
    sm = cm.ScalarMappable(norm=norm, cmap=colormap)
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax, fraction=0.020, pad=0.02, aspect=25)
    cbar.set_label(cbar_label, fontsize=9.5)
    cbar.ax.tick_params(labelsize=8.5)

    # 5. Legenda Penanda Signifikansi
    legend_elements = []
    if pval_col:
        if n_sig > 0:
            sample_color = colormap(norm((vmin + vmax) / 2.0))
            legend_elements.append(
                Line2D([0], [0], marker="s", color="w", label=f"Signifikan Lokal Positif (p < 0,05; n = {n_sig})",
                       markerfacecolor=sample_color, markersize=10, markeredgecolor="#222222")
            )
        if n_insig > 0:
            legend_elements.append(
                Line2D([0], [0], marker="s", color="w", label=f"Tidak Signifikan (p \u2265 0,05; n = {n_insig})",
                       markerfacecolor="#C5C5C5", markersize=10, markeredgecolor="#707070")
            )
    else:
        legend_elements.append(
            Line2D([0], [0], marker="s", color="w", label=f"Seluruh Wilayah Model (n = {len(df_merged)})",
                   markerfacecolor="#4A90E2", markersize=10, markeredgecolor="#222222")
        )

    ax.legend(handles=legend_elements, loc="lower right", frameon=True, fontsize=8.5, framealpha=0.95)

    # 6. Catatan Kaki Inferensial Akademik
    catatan_lines = [
        "* Informasi & Catatan Metodologis:",
        "  - Peta menampilkan estimasi lokal model Geographically Weighted Regression (GWR) Gaussian Adaptive k = 11.",
        "  - Batas administrasi: Badan Informasi Geospasial (BIG) skala 1:50.000 (Pembaruan September 2023).",
    ]
    if pval_col:
        catatan_lines.append(
            f"  - Signifikansi Lokal diuji melalui uji-t dua sisi (\u03b1 = 0,05). Wilayah abu-abu menunjukkan koefisien tidak signifikan secara lokal."
        )
    if mc_pval is not None:
        catatan_lines.append(
            f"  - Uji Heterogenitas Spasial Global Monte Carlo (B = 1.000, seed = 42): p-value = {mc_pval:.4f} "
            f"-> Gagal menolak H0 (tidak terbukti adanya heterogenitas spasial struktural signifikan pada \u03b1 = 5%)."
        )
    if catatan_khusus:
        catatan_lines.append(f"  - {catatan_khusus}")

    fig.text(
        0.08, -0.06, "\n".join(catatan_lines),
        ha="left", va="top", fontsize=8.2, style="italic", color="#2C3E50"
    )

    plt.tight_layout(rect=[0, 0.05, 1, 0.98])
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"[✓] Berhasil menyimpan berkas: {out_path.name}")
    print(f"    -> Jumlah Wilayah: {n_sig} signifikan lokal, {n_insig} tidak signifikan.")


def main():
    print("=" * 75)
    print("   PEMBUATAN PETA CHOROPLETH DEFINITIF (src/05_peta_choropleth.py)")
    print("   GWR Gaussian Adaptive k = 11 | Batas Administrasi BIG (n = 119)")
    print("=" * 75)

    # 1. Muat GeoJSON Poligon Batas Administrasi Resmi BIG (Versi Compact)
    geo_path = SPASIAL_DIR / "batas_kabkota_pulau_jawa_compact.geojson"
    if not geo_path.exists():
        # Fallback jika file compact belum ada
        geo_path = SPASIAL_DIR / "batas_kabkota_pulau_jawa.geojson"
    print(f"[*] Membaca data spasial: {geo_path.name}")
    with open(geo_path, "r", encoding="utf-8") as f:
        geojson = json.load(f)
    features = geojson["features"]

    # 2. Muat hasil GWR Gaussian Adaptive k=11
    path_koef = BASE_DIR / "output" / "gwr_revisi" / "tabel" / "koef_lokal_gwr_gaussian_adaptive.csv"
    path_r2 = BASE_DIR / "output" / "gwr_revisi" / "tabel" / "local_r2_gaussian_adaptive_k11.csv"
    print(f"[*] Membaca koefisien GWR: {path_koef}")
    df_koef = pd.read_csv(path_koef)
    print(f"[*] Membaca Local R2: {path_r2}")
    df_r2 = pd.read_csv(path_r2)

    df_merged = pd.merge(
        df_koef,
        df_r2[["provinsi", "kabupaten_kota", "local_r2"]],
        on=["provinsi", "kabupaten_kota"],
        how="inner"
    )
    if len(df_merged) != 119:
        sys.exit(f"[X] Kesalahan join: jumlah baris = {len(df_merged)}, seharusnya 119.")

    # Verifikasi jumlah wilayah signifikan sebelum rendering
    n_sig_x1 = (df_merged["p_b1"] < 0.05).sum()
    n_sig_x2 = (df_merged["p_b2"] < 0.05).sum()
    n_sig_x3 = (df_merged["p_b3"] < 0.05).sum()
    print(f"[*] Verifikasi Data: X1={n_sig_x1} sig, X2={n_sig_x2} sig, X3={n_sig_x3} sig.")

    if not (n_sig_x1 == 119 and n_sig_x2 == 6 and n_sig_x3 == 15):
        sys.exit("[X] Peringatan: Jumlah signifikansi lokal tidak sesuai kriteria penelitian!")

    # --------------------------------------------------------------------------
    # PETA 1: Choropleth Koefisien X1 (Infrastruktur dan Ekosistem Digital)
    # Seluruh 119 positif dan signifikan -> Gradasi berurutan YlOrRd
    # --------------------------------------------------------------------------
    min_x1 = df_merged["b1_x1"].min()  # 0.4360
    max_x1 = df_merged["b1_x1"].max()  # 0.9598
    print(f"\n[1/4] Merender Choropleth Koefisien Lokal X1 (Rentang: {min_x1:.4f} s.d. {max_x1:.4f})...")
    out_x1 = OUTPUT_GAMBAR_DIR / "choropleth_koef_x1_revisi.png"
    render_choropleth(
        features=features,
        df_merged=df_merged,
        val_col="b1_x1",
        pval_col="p_b1",
        title_text="Peta Choropleth Sebaran Koefisien Lokal Pilar Infrastruktur Digital (X1)",
        cbar_label="Koefisien Lokal b1 (X1: Infrastruktur Digital)",
        out_path=out_x1,
        vmin=min_x1,
        vmax=max_x1,
        cmap_name="YlOrRd",
        mc_pval=0.3686,
        catatan_khusus="Seluruh 119 kab/kota (100%) memiliki hubungan positif dan signifikan dengan IPM secara lokal."
    )

    # --------------------------------------------------------------------------
    # PETA 2: Choropleth Koefisien X2 (Keterampilan Digital)
    # Wilayah tidak signifikan abu-abu, signifikan (6 kab/kota Jateng) warna merah
    # --------------------------------------------------------------------------
    print("\n[2/4] Merender Choropleth Koefisien Lokal X2 (6 signifikan di Jateng)...")
    out_x2 = OUTPUT_GAMBAR_DIR / "choropleth_koef_x2_revisi.png"
    render_choropleth(
        features=features,
        df_merged=df_merged,
        val_col="b2_x2",
        pval_col="p_b2",
        title_text="Peta Choropleth Sebaran Koefisien Lokal Pilar Keterampilan Digital (X2)",
        cbar_label="Koefisien Lokal b2 (Wilayah Signifikan)",
        out_path=out_x2,
        vmin=0.25,
        vmax=0.45,
        cmap_name="Reds",
        mc_pval=0.3167,
        catatan_khusus="Hanya 6 kab/kota (5,0%) di Jawa Tengah yang memiliki hubungan positif dan signifikan lokal; 113 kab/kota lainnya tidak signifikan (abu-abu)."
    )

    # --------------------------------------------------------------------------
    # PETA 3: Choropleth Koefisien X3 (Pemberdayaan Digital)
    # Wilayah tidak signifikan abu-abu, signifikan (15 kab/kota) warna merah
    # --------------------------------------------------------------------------
    print("\n[3/4] Merender Choropleth Koefisien Lokal X3 (15 signifikan di Jabar & Jatim barat)...")
    out_x3 = OUTPUT_GAMBAR_DIR / "choropleth_koef_x3_revisi.png"
    render_choropleth(
        features=features,
        df_merged=df_merged,
        val_col="b3_x3",
        pval_col="p_b3",
        title_text="Peta Choropleth Sebaran Koefisien Lokal Pilar Pemberdayaan Digital (X3)",
        cbar_label="Koefisien Lokal b3 (Wilayah Signifikan)",
        out_path=out_x3,
        vmin=0.30,
        vmax=0.58,
        cmap_name="Reds",
        mc_pval=0.6284,
        catatan_khusus="15 kab/kota (12,6%) di Jawa Barat dan sebagian Jawa Timur barat memiliki hubungan positif dan signifikan lokal; 104 kab/kota lainnya tidak signifikan (abu-abu)."
    )

    # --------------------------------------------------------------------------
    # PETA 4: Choropleth Local R^2 (Koefisien Determinasi Lokal)
    # Skema berurutan YlGnBu (0.35 s.d. 0.67), seluruh wilayah tampil
    # --------------------------------------------------------------------------
    print("\n[4/4] Merender Choropleth Local R² Model GWR...")
    out_r2 = OUTPUT_GAMBAR_DIR / "choropleth_local_r2.png"
    render_choropleth(
        features=features,
        df_merged=df_merged,
        val_col="local_r2",
        pval_col=None,  # Seluruh 119 wilayah tampil
        title_text="Peta Choropleth Sebaran Local R² Model GWR Gaussian Adaptive (k = 11)",
        cbar_label="Koefisien Determinasi Lokal (Local R²)",
        out_path=out_r2,
        vmin=0.35,
        vmax=0.67,
        cmap_name="YlGnBu",
        mc_pval=None,
        catatan_khusus=f"Rerata Local R² = {df_merged['local_r2'].mean():.4f} (Rentang: {df_merged['local_r2'].min():.4f} s.d. {df_merged['local_r2'].max():.4f}). Daya penjelas lokal tertinggi berada di Jawa Barat dan Jawa Tengah bagian utara."
    )

    print("\n" + "=" * 75)
    print("   [✓] SELURUH 4 PETA CHOROPLETH DEFINITIF SELESAI DIHASILKAN!")
    print(f"   Lokasi berkas: {OUTPUT_GAMBAR_DIR}")
    print("=" * 75)


if __name__ == "__main__":
    main()

"""
05_peta_ipm.py — Peta Persebaran IPM & Tiga Pilar IMDI Kabupaten/Kota se-Pulau Jawa
Menggunakan basemap Esri (ArcGIS) melalui contextily agar tidak terkena blokir 403 OSM.
Output:
  - output/gambar/gambar41_peta_ipm.png
  - output/gambar/gambar41b_peta_pilar_imdi.png
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import geopandas as gpd
from shapely.geometry import Point
import contextily as ctx

COLORS = {
    'Rendah':        '#d7191c',
    'Sedang':        '#fdae61',
    'Tinggi':        '#74add1',
    'Sangat Tinggi': '#1a6faf'
}
LABELS = ['Rendah', 'Sedang', 'Tinggi', 'Sangat Tinggi']


def tambah_basemap_aman(ax):
    """Menambahkan basemap Esri (tidak diblokir seperti OpenStreetMap)."""
    kandidat = [
        ("Esri.WorldTopoMap", ctx.providers.Esri.WorldTopoMap),
        ("Esri.WorldStreetMap", ctx.providers.Esri.WorldStreetMap),
        ("Esri.WorldGrayCanvas", ctx.providers.Esri.WorldGrayCanvas),
    ]
    for nama, src in kandidat:
        try:
            ctx.add_basemap(
                ax,
                source=src,
                zoom=7,
                alpha=0.85,
                reset_extent=False,
                attribution="Basemap: Esri World Topo Map",
                attribution_size=7,
            )
            return nama
        except Exception as exc:
            print(f"[!] Gagal memuat basemap {nama}: {exc}")
    print("[!] Semua basemap gagal dimuat; menampilkan peta tanpa latar tile.")
    return None


def plot_peta_kuantil(ax, gdf, kolom, judul, judul_legenda):
    """Memplot satu panel peta kuantil 4 kelas pada axis yang diberikan."""
    kategori = pd.qcut(gdf[kolom], q=4, labels=LABELS)
    q = gdf[kolom].quantile([0, 0.25, 0.5, 0.75, 1.0]).round(2).values

    for kat in LABELS:
        sub = gdf[kategori == kat]
        sub.plot(
            ax=ax,
            color=COLORS[kat],
            markersize=75,
            edgecolor='white',
            linewidth=0.6,
            alpha=0.92,
            zorder=4,
        )

    # Bingkai fokus Pulau Jawa dengan sedikit ruang laut di sekeliling
    xmin, ymin, xmax, ymax = gdf.total_bounds
    dx = (xmax - xmin) * 0.05
    dy = (ymax - ymin) * 0.28
    ax.set_xlim(xmin - dx, xmax + dx)
    ax.set_ylim(ymin - dy, ymax + dy)

    tambah_basemap_aman(ax)

    legend_labels = [
        f'{LABELS[0]} ({q[0]:.2f} – {q[1]:.2f})',
        f'{LABELS[1]} ({q[1]:.2f} – {q[2]:.2f})',
        f'{LABELS[2]} ({q[2]:.2f} – {q[3]:.2f})',
        f'{LABELS[3]} ({q[3]:.2f} – {q[4]:.2f})',
    ]
    patches = [mpatches.Patch(color=COLORS[k], label=l) for k, l in zip(LABELS, legend_labels)]
    ax.legend(
        handles=patches,
        title=judul_legenda,
        loc='upper right',
        framealpha=0.95,
        fontsize=8.5,
        title_fontsize=9,
    )
    ax.set_axis_off()
    ax.set_title(judul, fontsize=11.5, fontweight='bold', pad=8)


def main():
    df = pd.read_csv('data/data_jawa.csv')
    gdf = gpd.GeoDataFrame(
        df,
        geometry=[Point(lon, lat) for lon, lat in zip(df['bujur'], df['lintang'])],
        crs='EPSG:4326',
    ).to_crs('EPSG:3857')

    os.makedirs('output/gambar', exist_ok=True)

    # 1. Gambar 4.1 — Peta Persebaran IPM
    fig, ax = plt.subplots(figsize=(14, 4.6))
    plot_peta_kuantil(
        ax,
        gdf,
        kolom='ipm',
        judul='Gambar 4.1 Peta Persebaran IPM Kabupaten/Kota di Pulau Jawa (Klasifikasi Kuantil, n = 119)',
        judul_legenda='Kelas IPM (Kuantil)',
    )
    plt.tight_layout()
    out_ipm = 'output/gambar/gambar41_peta_ipm.png'
    plt.savefig(out_ipm, dpi=200, bbox_inches='tight')
    plt.close(fig)
    print(f'[OK] Tersimpan: {out_ipm}')

    # 2. Gambar 4.1b — Peta Persebaran Tiga Pilar IMDI
    pilar_list = [
        ('x1_infrastruktur', 'X1: Infrastruktur dan Ekosistem Digital', 'Kelas X1 (Kuantil)'),
        ('x2_keterampilan', 'X2: Keterampilan Digital', 'Kelas X2 (Kuantil)'),
        ('x3_pemberdayaan', 'X3: Pemberdayaan Digital', 'Kelas X3 (Kuantil)'),
    ]
    fig, axes = plt.subplots(3, 1, figsize=(13, 12.2))
    for ax, (kol, judul_sub, leg) in zip(axes, pilar_list):
        plot_peta_kuantil(ax, gdf, kolom=kol, judul=judul_sub, judul_legenda=leg)

    fig.suptitle(
        'Peta Persebaran Tiga Pilar IMDI 2024 Kabupaten/Kota di Pulau Jawa (n = 119)',
        fontsize=13,
        fontweight='bold',
        y=0.995,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.985])
    out_imdi = 'output/gambar/gambar41b_peta_pilar_imdi.png'
    plt.savefig(out_imdi, dpi=200, bbox_inches='tight')
    plt.close(fig)
    print(f'[OK] Tersimpan: {out_imdi}')


if __name__ == '__main__':
    main()

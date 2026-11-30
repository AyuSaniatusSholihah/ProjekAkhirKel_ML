"""
Konfigurasi Analisis OLS vs GWR - Pulau Jawa 2024 (n=119)
Penelitian: Analisis Heterogenitas Spasial Hubungan Pilar Digitalisasi (IMDI 2024)
            terhadap Indeks Pembangunan Manusia (IPM 2024) di Pulau Jawa
Tim: Naya, Nia, April, Nisa
"""

from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_TABEL_DIR = OUTPUT_DIR / "tabel"
OUTPUT_GAMBAR_DIR = OUTPUT_DIR / "gambar"
OUTPUT_EDA_DIR = OUTPUT_DIR / "eda"
OUTPUT_OLS_DIR = OUTPUT_DIR / "ols"
OUTPUT_REVISI_DIR = OUTPUT_DIR / "gwr_revisi"

# Pastikan direktori output utama tersedia
for d in [OUTPUT_TABEL_DIR, OUTPUT_GAMBAR_DIR, OUTPUT_EDA_DIR, OUTPUT_OLS_DIR, OUTPUT_REVISI_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Berkas Data
PATH_DATA_CSV = DATA_DIR / "data_jawa.csv"
PATH_DATA_XLSX = DATA_DIR / "data_jawa.xlsx"
PATH_GEOJSON = DATA_DIR / "jawa_kabkota.geojson"

# Definisi Kolom Dataset CSV
KOL_PROVINSI = "provinsi"
KOL_NAMA = "kabupaten_kota"
KOL_Y = "ipm"
KOL_X = ["x1_infrastruktur", "x2_keterampilan", "x3_pemberdayaan"]
KOL_LAT = "lintang"
KOL_LON = "bujur"

# Format CSV
CSV_SEP = ","
CSV_DESIMAL = "."

# Parameter Statistik & Pemodelan
ALPHA = 0.05
CRS_PROYEKSI = "EPSG:32749"  # UTM Zone 49S (satuan meter/km)
BOBOT = "knn"
K_TETANGGA = 8  # Matriks spasial OLS Moran's I
PUSATKAN_X = True
N_MONTE_CARLO = 999  # Jumlah permutasi untuk uji hipotesis non-stasioneritas Monte Carlo
SEED = 42

# Batas Pencarian Bandwidth GWR Adaptif (Pulau Jawa n=119)
GWR_MIN_NN = 10
GWR_MAX_NN = 118  # Maksimal n-1 tetangga
FIXED_BW_MAX_KM = 956.77  # Batas bentang geografis maksimum Pulau Jawa (km)

# Kriteria Pemilihan & Evaluasi
KRITERIA_SELEKSI_BW = "CV"  # Kriteria pencarian bandwidth
KRITERIA_EVALUASI_MODEL = "AICc"  # Kriteria komparasi akhir model (Parsimoni)
FORMULA_AICC = "Fotheringham_2002"  # Formula baku AICc GWR

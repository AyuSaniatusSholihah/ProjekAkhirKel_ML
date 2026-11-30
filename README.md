# Analisis Heterogenitas Spasial Hubungan Pilar Digitalisasi (IMDI 2024) terhadap Indeks Pembangunan Manusia (IPM 2024) di Pulau Jawa Menggunakan GWR

Repositori resmi penelitian komparatif ekonometrika spasial: **Ordinary Least Squares (OLS)** vs **Geographically Weighted Regression (GWR)** untuk 119 Kabupaten/Kota di Pulau Jawa.

---

## 1. Ringkasan Penelitian
- **Wilayah Kajian:** 119 Kabupaten/Kota di 6 Provinsi Pulau Jawa (Banten, DKI Jakarta, Jawa Barat, Jawa Tengah, DI Yogyakarta, Jawa Timur).
- **Variabel Dependen ($Y$):** Indeks Pembangunan Manusia (IPM) Tahun 2024 (BPS).
- **Variabel Independen ($X$):** Indeks Masyarakat Digital Indonesia (IMDI) 2024 (Kemenkominfo):
  - $X_1$: Pilar Infrastruktur dan Ekosistem Digital
  - $X_2$: Pilar Keterampilan Digital
  - $X_3$: Pilar Pemberdayaan Digital
- **Model GWR Terpilih:** **Gaussian Adaptive Bandwidth $k = 11$ tetangga** (Leave-One-Out $\text{CV} = 13{,}7310$, global minimum dari grid search $k=10\dots118$).
- **Temuan Heterogenitas Spasial:** Uji Monte Carlo ($B = 1.000$ permutasi, $\text{seed} = 42$) menunjukkan bahwa hanya Intercept ($b_0$) yang terbukti heterogen secara spasial ($p = 0{,}0310 < 0{,}05$), sedangkan hubungan koefisien $X_1$ ($p = 0{,}3686$), $X_2$ ($p = 0{,}3167$), dan $X_3$ ($p = 0{,}6284$) **gagal menolak $H_0$** (tidak ditemukan bukti variasi spasial yang signifikan secara struktural).

---

## 2. Struktur Direktori Proyek

```text
ProjekAkhirKel_ML/
├── data/
│   ├── data_jawa.csv                         # Dataset final 119 kab/kota Pulau Jawa (WGS84)
│   ├── Dataset_Jawa_2024_IPM.csv             # Dataset mentah komposit IMDI & IPM
│   └── spasial/
│       ├── batas_kabkota_pulau_jawa.geojson         # Batas poligon resmi BIG (140 MB)
│       ├── batas_kabkota_pulau_jawa_compact.geojson # Poligon compact bebas Z/M (63 MB, siap GitHub)
│       └── mapping_kabkota_jawa.csv                 # Relasi identitas wilayah 119 kab/kota
│
├── src/                                      # Source Code Pipeline Utama
│   ├── config.py                             # Konfigurasi parameter & direktori
│   ├── utils.py                              # Proyeksi analitis UTM Zone 49S & pembobotan
│   ├── 01_eksplorasi.py                      # Tahap 1: EDA, deskriptif, korelasi
│   ├── 03_ols.py                             # Tahap 2: Pemodelan OLS baseline global
│   ├── 03b_visualisasi_ols.py                # Tahap 2: Diagnostik residual OLS
│   ├── 04_gwr_model.py                       # Tahap 3: Estimasi 6 model GWR & grid search CV
│   ├── 04b_evaluasi.py                       # Tahap 4: AICc, Moran's I & Monte Carlo (B=1000)
│   ├── 05_peta.py                            # Tahap 5: Visualisasi peta sebaran titik (Gbr 2-8)
│   ├── 05_peta_choropleth.py                 # Tahap 5: Visualisasi peta choropleth poligon BIG
│   └── uji_konsistensi.py                    # Script audit konsistensi numerik
│
├── scripts/                                  # Utilitas Pemrosesan & Verifikasi Data
│   ├── optimasi_geojson.py                   # Script optimasi presisi GeoJSON
│   ├── unduh_spasial.py                      # Script penarikan data BIG REST API
│   └── verifikasi_spasial.py                 # Script validasi relasi spasial 119 wilayah
│
├── output/
│   ├── eda/                                  # Grafik korelasi, histogram, & tabel deskriptif
│   ├── ols/                                  # Plot diagnostik asumsi residual OLS
│   ├── gwr_revisi/                           # Luaran terverifikasi kalibrasi model GWR
│   │   ├── tabel/                            # Koefisien lokal 6 model & Local R2
│   │   ├── audit_akhir_monte_carlo/          # Laporan uji Monte Carlo B=1000
│   │   ├── audit_lanjutan/                   # Laporan audit AICc & fixed bandwidth
│   │   └── pengujian_heterogenitas/          # Laporan pengujian heterogenitas spasial
│   ├── gambar/                               # Gambar publikasi DPI 300 (Peta titik & choropleth)
│   └── tabel/                                # Tabel OLS baseline & kurva CV 6 model
│
├── archive/                                  # Arsip audit & backup sebelum revisi
│   ├── scripts/                              # Versi awal script visualisasi
│   ├── src_backup/                           # Backup source code pra-sinkronisasi
│   └── tabel_backup/                         # Backup tabel pra-revisi bandwidth
│
├── requirements.txt                          # Daftar dependensi pustaka Python
├── run_all.py                                # Master runner otomatis pipeline analisis
├── PANDUAN.md                                # Panduan teknis komprehensif penelitian
└── JOBDESK.md                                # Kontrak serah terima tugas anggota tim
```

---

## 3. Panduan Menjalankan Analisis (Reproducibility)

### A. Persiapan Lingkungan
Gunakan **Python 3.10 s.d. 3.12 (64-bit)**:
```bash
# Buat virtual environment
python -m venv .venv

# Aktivasi environment (Windows PowerShell)
.venv\Scripts\Activate.ps1
# Aktivasi environment (Linux/macOS)
source .venv/bin/activate

# Instalasi dependensi
pip install -r requirements.txt
```

### B. Menjalankan Analisis Per Tahap
1. **Exploratory Data Analysis (EDA):**
   ```bash
   python src/01_eksplorasi.py
   ```
2. **Pemodelan OLS Baseline & Diagnostik Asumsi:**
   ```bash
   python src/03_ols.py
   python src/03b_visualisasi_ols.py
   ```
3. **Estimasi Model GWR & Seleksi Bandwidth:**
   ```bash
   python src/04_gwr_model.py
   ```
4. **Evaluasi Model Komparatif & Uji Monte Carlo:**
   ```bash
   python src/04b_evaluasi.py
   ```
5. **Visualisasi Peta Titik Koordinat (Gambar 2 s.d. 8):**
   ```bash
   python src/05_peta.py
   ```
6. **Visualisasi Peta Choropleth Poligon Batas Administrasi BIG:**
   ```bash
   python src/05_peta_choropleth.py
   ```

### C. Menjalankan Pipeline Otomatis Penuh
Untuk mereproduksi seluruh tahapan komputasi analitis dari tahap 1 hingga tahap 4 secara berurutan:
```bash
python run_all.py
```
*(Catatan: `run_all.py` didesain untuk mereproduksi hasil estimasi secara aman tanpa menimpa visualisasi final secara tidak sengaja).*
